from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone

from care.models import Appointment, Medicine, PharmacyEvent, PharmacyLot, User

ROOT = "/api/v1/pharmacy/"
pytestmark = pytest.mark.django_db


@pytest.fixture
def pharmacy(scenario, client_for):
    s = scenario
    rx_visit = Appointment.objects.create(slot=s.first, patient=s.patient, status="Confirmed")
    med = Medicine.objects.create(code="SIM", name="Training item", unit="pack")
    pharmacist = User.objects.create_user(username="east-pharm", role="pharmacist", location=s.campus)
    elsewhere = User.objects.create_user(username="west-pharm", role="pharmacist", location=s.second)
    staff = client_for(pharmacist)
    doctor = client_for(s.physician)
    payload = {"appointment": rx_visit.pk, "code": med.code, "directions": "Simulation instructions", "quantity": 8,
               "request_key": str(uuid4())}
    order = doctor.post(ROOT+"orders/", payload, format="json")
    assert order.status_code == 201, order.data
    return s, staff, doctor, client_for(elsewhere), payload, order.data["id"]


def receive(staff, batch, qty, days, key=None):
    return staff.post(ROOT+"stock/receive/", {"lot": batch, "quantity": qty, "code": "SIM",
                      "request_key": key or str(uuid4()), "expiry": timezone.localdate()+timedelta(days=days)}, format="json")


def test_workflow_retry_and_earliest_expiry(pharmacy, client_for):
    s, staff, doctor, _, payload, pk = pharmacy
    assert doctor.post(ROOT+"orders/", payload, format="json").data["id"] == pk
    key = str(uuid4())
    for _ in range(2):
        assert receive(staff, "FIRST", 3, 10, key).data["balance"] == 3
    assert receive(staff, "SECOND", 10, 90).status_code == 200
    process = ROOT+f"orders/{pk}/process/"
    assert staff.post(process, {"decision": "Dispense"}).status_code == 400
    assert staff.post(process, {"decision": "Verify"}).data["status"] == "Verified"
    assert staff.post(process, {"decision": "Dispense"}).data["status"] == "Dispensed"
    assert staff.post(process, {"decision": "Dispense"}).status_code == 400
    assert list(PharmacyLot.objects.order_by("expiry").values_list("balance", flat=True)) == [0, 5]
    assert list(PharmacyEvent.objects.filter(kind="Dispensed").order_by("id").values_list("delta", flat=True)) == [-3,-5]
    assert client_for(s.patient).get(ROOT+"orders/").data["results"][0]["status"] == "Dispensed"


def test_hold_expiry_shortage_and_rollback(pharmacy):
    _, staff, _, _, _, pk = pharmacy
    assert receive(staff, "INVALID", 1, -1).status_code == 400
    lot = receive(staff, "HELD", 10, 10).data["id"]
    assert staff.post(ROOT+f"stock/{lot}/hold/", {"held": True, "note":"Batch inspection"}).status_code == 200
    available = receive(staff, "SMALL", 3, 5).data["id"]
    expired = receive(staff, "OLD", 6, 2).data["id"]
    PharmacyLot.objects.filter(pk=expired).update(expiry=timezone.localdate()-timedelta(days=1))
    assert staff.get(ROOT+"stock/?filter=expired").data["count"] == 1
    process = ROOT+f"orders/{pk}/process/"
    staff.post(process, {"decision":"Verify"})
    assert staff.post(process, {"decision":"Dispense"}).status_code == 400
    assert PharmacyLot.objects.get(pk=available).balance == 3
    assert not PharmacyEvent.objects.filter(kind="Dispensed").exists()
    assert staff.post(ROOT+f"stock/{lot}/hold/", {"held":False,"note":"Inspection complete"}).status_code == 200
    assert staff.post(process, {"decision":"Dispense"}).status_code == 200


def test_campus_patient_and_prescriber_boundaries(pharmacy, client_for):
    s, staff, _, other_staff, payload, pk = pharmacy
    assert client_for(s.other).get(ROOT+"orders/").data["count"] == 0
    assert other_staff.get(ROOT+"orders/").data["count"] == 0
    process = ROOT+f"orders/{pk}/process/"
    assert other_staff.post(process, {"decision":"Verify"}).status_code == 404
    for user in [s.patient,s.reception,s.physician]:
        assert client_for(user).post(process, {"decision":"Verify"}).status_code == 403
        assert client_for(user).get(ROOT+"stock/").status_code == 403
    assert staff.post(ROOT+"orders/", payload, format="json").status_code == 403
    assert staff.post(process, {"decision":"Decline"}).status_code == 400
    assert staff.post(process, {"decision":"Decline","note":"Clarification required"}).data["status"] == "Declined"


@pytest.mark.django_db(transaction=True)
def test_competing_prescriptions_do_not_overdraw(pharmacy):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    from rest_framework.test import APIClient

    _, staff, doctor, _, payload, first = pharmacy
    second = doctor.post(ROOT+"orders/", {**payload,"request_key":str(uuid4())}, format="json").data["id"]
    receive(staff, "SHARED", 10, 30)
    for pk in [first, second]:
        staff.post(ROOT+f"orders/{pk}/process/", {"decision":"Verify"})
    gate = Barrier(2)
    def issue(pk):
        try:
            client = APIClient()
            client.force_authenticate(User.objects.get(username="east-pharm"))
            gate.wait(timeout=10)
            return client.post(ROOT+f"orders/{pk}/process/", {"decision":"Dispense"}).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(issue, [first, second])) == [200, 400]
    assert PharmacyLot.objects.get(lot="SHARED").balance == 2
    assert PharmacyEvent.objects.filter(kind="Dispensed").count() == 1


def test_scan_partial_issue_retry_and_traceable_reversal(pharmacy, client_for):
    s, staff, _, _, _, pk = pharmacy
    manager = client_for(User.objects.create_user(username="manager", role="pharmacy_manager", location=s.campus))
    med = Medicine.objects.get(code="SIM")
    med.barcode = "TEST-PACK-1"
    med.save(update_fields=["barcode"])
    lot = receive(staff, "SCANNED", 8, 120).data["id"]
    process = ROOT+f"orders/{pk}/process/"
    assert staff.post(process, {"decision":"Verify"}).status_code == 200
    data = {"decision":"Dispense","quantity":3,"lot":lot,"barcode":med.barcode,"request_key":str(uuid4())}
    assert staff.post(process,{**data,"barcode":"OTHER"}).status_code == 400
    for _ in range(2):
        result = staff.post(process, data)
        assert result.status_code == 200, result.data
        assert result.data["status"] == "Partial"
        assert result.data["remaining_quantity"] == 5
    assert staff.post(process,{**data,"quantity":4}).status_code == 400
    issue = PharmacyEvent.objects.get(lot_id=lot,kind="Dispensed")
    reverse = ROOT+f"ledger/{issue.pk}/reverse/"
    reason = {"note":"Synthetic issue correction","request_key":str(uuid4())}
    assert staff.post(reverse,reason).status_code == 403
    for _ in range(2):
        result = manager.post(reverse,reason)
        assert result.status_code == 200, result.data
    assert manager.post(reverse,{**reason,"request_key":str(uuid4())}).status_code == 400
    restored = PharmacyLot.objects.get(pk=lot)
    assert restored.balance == 8 and restored.held
    assert staff.post(process,{"decision":"Dispense"}).status_code == 400
    history = staff.get(ROOT+f"orders/{pk}/history/").data["results"]
    assert [h["kind"] for h in history] == ["Reversed","Dispensed","Verified","Created"]


def test_reconciliation_and_batch_recall_hold_across_pharmacy_roles(pharmacy, client_for):
    s, staff, _, _, _, pk = pharmacy
    manager = client_for(User.objects.create_user(username="stock-manager",role="pharmacy_manager",location=s.campus))
    tech = client_for(User.objects.create_user(username="stock-tech",role="pharmacy_tech",location=s.campus))
    lot = receive(tech,"T1",17,30).data["id"]
    url = ROOT+f"stock/{lot}/reconcile/"
    update = {"counted":15,"expected_balance":17,"note":"Cycle count","request_key":str(uuid4())}
    assert tech.post(url,update).status_code == 403
    for _ in range(2):
        assert manager.post(url,update).data["balance"] == 15
    assert manager.post(url,{**update,"request_key":str(uuid4())}).status_code == 400
    assert manager.post(ROOT+f"stock/{lot}/recall/",{"note":"Synthetic recall"}).data["recalled"]
    assert receive(tech,"T1",5,30).status_code == 400
    assert staff.post(ROOT+f"stock/{lot}/hold/",{"held":False,"note":"Check"}).status_code == 400
    assert tech.get(ROOT+"orders/").status_code == 403
    process = ROOT+f"orders/{pk}/process/"
    staff.post(process,{"decision":"Verify"})
    assert staff.post(process,{"decision":"Dispense"}).status_code == 400


def test_partial_scan_replay_and_quarantined_reversal(pharmacy, client_for):
    scenario, pharmacist, _, _, _, pk = pharmacy
    manager = client_for(User.objects.create_user(username="pharmacy-lead", role="pharmacy_manager", location=scenario.campus))
    Medicine.objects.filter(code="SIM").update(barcode="SIM-CODE")
    lot_id = receive(pharmacist, "TRACE", 10, 50).data["id"]
    endpoint = ROOT + f"orders/{pk}/process/"
    assert pharmacist.post(endpoint, {"decision":"Verify"}).status_code == 200
    data = {"decision":"Dispense", "quantity":3, "request_key":str(uuid4()), "barcode":"wrong"}
    assert pharmacist.post(endpoint, data).status_code == 400
    data["barcode"] = "SIM-CODE"
    for _ in range(2):
        assert pharmacist.post(endpoint, data).data["status"] == "Partial"
    movement = PharmacyEvent.objects.get(prescription_id=pk, kind="Dispensed")
    assert PharmacyLot.objects.get(pk=lot_id).balance == 7
    url = ROOT + f"ledger/{movement.pk}/reverse/"
    correction = {"note":"Training correction", "request_key":str(uuid4())}
    assert pharmacist.post(url, correction).status_code == 403
    for _ in range(2):
        assert manager.post(url, correction).status_code == 200
    batch = PharmacyLot.objects.get(pk=lot_id)
    assert batch.balance == 10 and batch.held
    assert pharmacist.post(endpoint, {"decision":"Dispense"}).status_code == 400
    assert manager.post(ROOT+f"stock/{lot_id}/recall/", {"note":"Training recall"}).status_code == 200
    assert pharmacist.post(ROOT+f"stock/{lot_id}/hold/", {"held":False, "note":"Training release"}).status_code == 400
    actions = pharmacist.get(ROOT+f"orders/{pk}/history/").data["results"]
    assert {a["kind"] for a in actions} == {"Created","Verified","Dispensed","Reversed"}
