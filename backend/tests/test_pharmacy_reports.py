from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.utils import timezone

from care.models import Appointment, Medicine, PharmacyEvent, PharmacyLot, Prescription, User
from pharmacy_ops.models import Purchase, Store, Supplier, Transfer

pytestmark = pytest.mark.django_db
API = "/api/v1/pharmacy/"


@pytest.fixture
def report_data(scenario, client_for):
    s = scenario
    tech = User.objects.create_user(username="rep-tech", role="pharmacy_tech", location=s.campus)
    central_admin = User.objects.create_superuser(username="rep-global")
    item = Medicine.objects.create(code="R001", name="Report training item", unit="pack", reorder_level=5)
    other = Medicine.objects.create(code="R002", name="Second training item", unit="tablet", reorder_level=3)
    today = timezone.localdate()

    def lot(batch, medicine, campus, balance, days, **flags):
        return PharmacyLot.objects.create(location=campus, medicine=medicine, lot=batch, balance=balance,
                                         expiry=today + timedelta(days=days), **flags)

    usable = lot("U1", item, s.campus, 2, 0)
    lot("U2", item, s.campus, 3, 90)
    lot("H", item, s.campus, 9, 91, held=True)
    lot("E", item, s.campus, 11, -1)
    lot("R", item, s.campus, 10, 91, recalled=True)
    lot("Z", item, s.campus, 0, -1)
    lot("B", other, s.campus, 4, 91)
    outside = lot("W", item, s.second, 60, 91)
    for kind, amount in [("Opening", 5), ("Dispensed", -4), ("Reversed", 1)]:
        PharmacyEvent.objects.create(lot=usable, actor=tech, kind=kind, delta=amount)
    PharmacyEvent.objects.create(lot=outside, kind="Opening", delta=60)
    supplier = Supplier.objects.create(campus=s.campus, name="Training supplier")
    Purchase.objects.create(campus=s.campus, medicine=item, supplier=supplier, status="Ordered",
                            quantity=24, requester=tech, request_key=uuid4())
    destination = Store.objects.create(campus=s.second, kind="inpatient", name="West inpatient")
    Transfer.objects.create(lot=usable, destination=destination, quantity=1, requester=tech, request_key=uuid4())
    visit = Appointment.objects.create(slot=s.first, patient=s.patient, status="Confirmed")
    for status in ["Pending", "Verified", "Partial", "Dispensed", "Declined"]:
        Prescription.objects.create(appointment=visit, location=s.campus, medicine=item, quantity=8,
                                    prescriber=s.physician, directions="Private demo directions", status=status)
    return SimpleNamespace(tech=client_for(tech), system=client_for(central_admin), s=s)


def test_dashboard_quantities_and_restrictions(report_data):
    data = report_data
    result = data.tech.get(API+"dashboard/")
    assert result.status_code == 200, result.data
    totals = result.data
    assert {k: totals[k] for k in [
        "open_prescriptions", "awaiting_verification", "dispensing_queue", "available_lines", "low_stock_lines",
        "near_expiry_lots", "expired_lots", "held_lots", "recalled_lots", "pending_transfers",
    ]} == dict(open_prescriptions=3, awaiting_verification=1, dispensing_queue=2, available_lines=2,
               low_stock_lines=1, near_expiry_lots=2, expired_lots=1, held_lots=1, recalled_lots=1, pending_transfers=1)
    assert [m["delta"] for m in totals["recent_movements"]] == [1, -4, 5]
    west = data.system.get(API+"dashboard/", {"campus":data.s.second.pk}).data
    assert west["pending_transfers"] == 1 and west["open_prescriptions"] == 0


def test_report_types_arithmetic_and_pagination(report_data):
    data = report_data
    def rows(kind, **params):
        res = data.tech.get(API+f"reports/{kind}/", params)
        assert res.status_code == 200, res.data
        return res.data["results"]

    assert [(r["quantity"], r["unit"]) for r in rows("inventory")] == [(5, "pack"), (4, "tablet")]
    assert [r["quantity"] for r in rows("low-stock")] == [5]
    assert [r["status"] for r in rows("expiry")] == ["Expired", "Expiring", "Expiring"]
    assert [r["quantity"] for r in rows("movements")] == [1, -4, 5]
    assert [r["quantity"] for r in rows("dispensing")] == [1, -4]
    procurement = rows("procurement")
    assert len(procurement) == 1 and (procurement[0]["quantity"], procurement[0]["status"]) == (24,"Ordered")
    assert {(r["item"],r["quantity"]) for r in rows("activity")} == {("Opening",1),("Reversed",1),("Dispensed",1)}
    page = data.tech.get(API+"reports/movements/", {"page_size":1}).data
    assert len(page["results"]) == 1 and page["count"] == 3 and page["next"]
    assert data.system.get(API+"reports/inventory/").data["count"] == 3


def test_operational_reports_require_authorized_campus(report_data, client_for):
    d = report_data
    missing = User.objects.create_user(username="no-campus", role="pharmacy_manager")
    for endpoint in ["dashboard/","reports/inventory/","reports/procurement/","reports/dispensing/"]:
        for user in [None, d.s.patient, d.s.physician, d.s.reception, missing]:
            assert client_for(user).get(API+endpoint).status_code == 403
        assert d.tech.get(API+endpoint, {"campus":d.s.second.pk}).status_code == 403
    assert d.system.get(API+"reports/inventory/", {"campus":"wrong"}).status_code == 400
    assert d.system.get(API+"reports/inventory/", {"campus":99999999}).status_code == 404
    assert d.tech.get(API+"reports/unknown/").status_code == 404
    visible = d.tech.get(API+"reports/dispensing/").json()
    assert "Private demo directions" not in str(visible) and d.s.patient.username not in str(visible)
