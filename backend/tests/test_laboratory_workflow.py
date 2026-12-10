"""Synthetic end-to-end laboratory workflows through the mounted DRF endpoints."""
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.db import close_old_connections, connections
from rest_framework.test import APIClient

from care.models import Appointment, User
from laboratory.catalog_models import LabCategory, LabQualityControl, LabTest

pytestmark = pytest.mark.django_db
API = "/api/v1/laboratory/"


def client(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


def get(user, route, **params):
    return client(user).get(API + route, params)


def post(user, route, data=None, *, key=None):
    return client(user).post(API + route, {**(data or {}), "request_key": str(key or uuid4())}, format="json")


def ok(response):
    assert response.status_code in (200, 201), (response.status_code, getattr(response, "data", None))
    return response.json()


def action(user, item_id, name, **fields):
    return post(user, f"items/{item_id}/{name}/", fields)


def current(lab, oid):
    return ok(get(lab.doctor, f"orders/{oid}/"))["items"][0]


@pytest.fixture
def lab(scenario):
    s = scenario

    def staff(username, role, campus=None):
        return User.objects.create_user(username=username, role=role, location=campus or s.campus)

    cat = LabCategory.objects.create(name="Simulation studies")
    test = LabTest.objects.create(
        category=cat, campus=s.campus, code="SYN01", name="Synthetic measurement",
        specimen_type="Training specimen", result_type="numeric", unit="demo units",
        requires_specimen=True, requires_qc=True, permits_critical=True,
    )
    visit = Appointment.objects.create(patient=s.patient, slot=s.first, status="Confirmed", phone="5550101")
    return SimpleNamespace(
        doctor=s.physician, patient=s.patient, other=s.other, campus=s.campus, second=s.second, visit=visit,
        collector=staff("collector", "lab_collector"), tech=staff("technician", "lab_tech"),
        reviewer=staff("reviewer", "lab_reviewer"), supervisor=staff("supervisor", "lab_supervisor"),
        elsewhere=staff("west-tech", "lab_tech", s.second), system=staff("system-test", "system_admin"),
        test=test,
    )


def order(lab):
    return ok(post(lab.doctor, "orders/", {"appointment": lab.visit.pk, "tests": [lab.test.pk]}))


def collect(lab, ordered):
    item = ordered["items"][0]["id"]
    ok(action(lab.collector, item, "collect", patient=lab.patient.pk))
    return current(lab, ordered["id"])["specimens"][-1]["accession"]


def submitted(lab, *, critical=False):
    ordered = order(lab)
    item = ordered["items"][0]["id"]
    acc = collect(lab, ordered)
    ok(action(lab.tech, item, "receive", accession=acc))
    fields = {"value": "13.125", "comment": "synthetic draft marker"}
    if critical:
        fields.update(flag="critical", basis="Human-applied simulation policy")
    ok(action(lab.tech, item, "enter", **fields))
    ok(action(lab.tech, item, "submit"))
    return ordered["id"], item


def control(lab, status):
    return LabQualityControl.objects.create(test=lab.test, campus=lab.campus, actor=lab.supervisor,
                                           status=status, note="Fictional training control")


def test_order_requires_treating_physician_and_replays_once(lab):
    payload = {"appointment": lab.visit.pk, "tests": [lab.test.pk]}
    assert post(lab.patient, "orders/", payload).status_code == 403
    someone = User.objects.create_user(username="unrelated-doctor", role="doctor", location=lab.campus)
    assert post(someone, "orders/", payload).status_code in (403, 404)
    key = uuid4()
    first = ok(post(lab.doctor, "orders/", payload, key=key))
    replay = ok(post(lab.doctor, "orders/", payload, key=key))
    assert replay["id"] == first["id"]
    assert len(replay["items"]) == 1
    assert post(lab.doctor, "orders/", {**payload, "notes": "different intent"}, key=key).status_code in (400, 409)
    assert ok(get(lab.doctor, "orders/"))["count"] == 1


def test_correction_review_release_amend_and_patient_isolation(lab):
    oid, item = submitted(lab)
    patient_data = json.dumps(ok(get(lab.patient, f"orders/{oid}/")))
    assert "synthetic draft marker" not in patient_data and "13.125" not in patient_data
    assert get(lab.other, f"orders/{oid}/").status_code == 404
    assert get(lab.elsewhere, f"orders/{oid}/").status_code in (403, 404)
    assert action(lab.tech, item, "approve").status_code == 403
    ok(action(lab.reviewer, item, "correction", reason="Verify synthetic entry"))
    ok(action(lab.tech, item, "enter", value="14.125", comment="confirmed synthetic entry"))
    ok(action(lab.tech, item, "submit"))
    control(lab, "pass")
    ok(action(lab.reviewer, item, "approve"))
    report = current(lab, oid)["reports"][-1]["id"]
    assert get(lab.patient, f"reports/{report}/").status_code in (403, 404)
    assert get(lab.system, f"reports/{report}/").status_code in (403, 404)
    ok(action(lab.reviewer, item, "release"))
    assert "14.125" in json.dumps(ok(get(lab.patient, f"reports/{report}/")))
    assert get(lab.other, f"reports/{report}/").status_code == 404
    assert action(lab.tech, item, "enter", value="15").status_code in (400, 409)
    ok(action(lab.reviewer, item, "amend", reason="Fictional correction"))
    ok(action(lab.tech, item, "enter", value="15.125"))
    ok(action(lab.tech, item, "submit"))
    ok(action(lab.reviewer, item, "approve"))
    ok(action(lab.reviewer, item, "release"))
    reports = current(lab, oid)["reports"]
    assert len(reports) == 2 and len({r["id"] for r in reports}) == 2
    original = json.dumps(ok(get(lab.patient, f"reports/{report}/")))
    assert "14.125" in original and "15.125" not in original
    revision = next(r["id"] for r in reports if r["id"] != report)
    assert "15.125" in json.dumps(ok(get(lab.patient, f"reports/{revision}/")))


def test_rejection_preserves_history_and_requires_new_accession(lab):
    ordered = order(lab)
    item = ordered["items"][0]["id"]
    assert action(lab.collector, item, "collect", patient=lab.other.pk).status_code in (400, 409)
    first = collect(lab, ordered)
    ok(action(lab.tech, item, "reject", accession=first, reason="damaged"))
    assert action(lab.tech, item, "enter", value="17.4").status_code in (400, 409)
    assert action(lab.tech, item, "receive", accession=first).status_code in (400, 409)
    collect(lab, ordered)
    history = current(lab, ordered["id"])["specimens"]
    assert len(history) == 2 and len({entry["accession"] for entry in history}) == 2
    assert next(entry["status"] for entry in history if entry["accession"] == first) == "rejected"


def test_failed_quality_control_blocks_release(lab):
    oid, item = submitted(lab)
    control(lab, "pass")
    ok(action(lab.reviewer, item, "approve"))
    control(lab, "fail")
    assert action(lab.reviewer, item, "release").status_code in (400, 409)
    report = current(lab, oid)["reports"][-1]["id"]
    assert get(lab.patient, f"reports/{report}/").status_code in (403, 404)
    control(lab, "pass")
    ok(action(lab.reviewer, item, "release"))


def test_critical_communication_attempt_and_acknowledgement_are_distinct(lab):
    oid, item = submitted(lab, critical=True)
    control(lab, "pass")
    ok(action(lab.reviewer, item, "approve"))
    ok(action(lab.reviewer, item, "release"))
    event = current(lab, oid)["critical_events"][0]["id"]
    route = f"critical-events/{event}/"
    key = uuid4()
    for _ in range(2):
        ok(post(lab.reviewer, route + "attempt/", {"note":"Synthetic communication attempt"}, key=key))
    assert current(lab, oid)["critical_events"][0]["acknowledged"] is False
    assert post(lab.tech, route + "acknowledge/").status_code in (403, 404)
    assert post(lab.other, route + "acknowledge/").status_code in (403, 404)
    key = uuid4()
    for _ in range(2):
        ok(post(lab.doctor, route + "acknowledge/", key=key))
    assert current(lab, oid)["critical_events"][0]["acknowledged"] is True


def parallel(actor_ids, call):
    gate = Barrier(len(actor_ids))

    def run(pk):
        close_old_connections()
        try:
            user = User.objects.get(pk=pk)
            gate.wait(timeout=10)
            response = call(user)
            return response.status_code, response.data
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=len(actor_ids)) as pool:
        return list(pool.map(run, actor_ids))


@pytest.mark.django_db(transaction=True)
def test_competing_order_replays_commit_once(lab):
    key = uuid4()
    payload = {"appointment": lab.visit.pk, "tests":[lab.test.pk]}
    results = parallel([lab.doctor.pk]*2, lambda doctor: post(doctor, "orders/", payload, key=key))
    assert all(status in (200, 201) for status, _ in results), results
    assert len({body["id"] for _, body in results}) == 1
    assert ok(get(lab.doctor, "orders/"))["count"] == 1


@pytest.mark.django_db(transaction=True)
def test_competing_approvals_create_single_signed_report(lab):
    oid, item = submitted(lab)
    control(lab, "pass")
    second = User.objects.create_user(username="second-reviewer",role="lab_reviewer",location=lab.campus)
    results = parallel([lab.reviewer.pk, second.pk], lambda actor: action(actor, item, "approve"))
    codes = sorted(status for status, _ in results)
    assert codes[0] in (200,201) and codes[1] in (400,409), results
    assert len(current(lab, oid)["reports"]) == 1


def test_released_version_mapping_and_pdf_access(lab):
    from laboratory.interoperability import report_resources
    from laboratory.models import LabReport

    _, item = submitted(lab)
    control(lab, "pass")
    ok(action(lab.reviewer, item, "approve"))
    report = LabReport.objects.get(item_id=item)
    path = f"reports/{report.reference}/download/"
    with pytest.raises(ValueError):
        report_resources(report)
    assert get(lab.patient, path).status_code == 404
    ok(action(lab.reviewer, item, "release"))
    report.refresh_from_db()
    diagnostic, observation = report_resources(report)
    assert diagnostic["status"] == observation["status"] == "final"
    assert diagnostic["subject"] == observation["subject"] == {"reference": f"Patient/{lab.patient.pk}"}
    assert diagnostic["result"][0]["reference"] == "Observation/" + observation["id"]
    assert diagnostic["specimen"][0] == observation["specimen"]
    assert observation["valueString"] == "13.125 demo units"
    assert get(lab.other, path).status_code == 404
    response = get(lab.patient, path)
    assert response.content.startswith(b"%PDF-") and "no-store" in response["Cache-Control"]


def test_escalation_is_scoped_idempotent_and_does_not_acknowledge(lab):
    from care.models import Notification
    from laboratory.models import LabCriticalEvent, LabEvent

    _, item = submitted(lab, critical=True)
    control(lab, "pass")
    ok(action(lab.reviewer, item, "approve"))
    alarm = LabCriticalEvent.objects.get(item_id=item)
    route = f"critical-events/{alarm.pk}/escalate/"
    data = {"note": "Synthetic follow-up requested"}
    assert post(lab.elsewhere, route, data).status_code in (403, 404)
    key = uuid4()
    for _ in range(2):
        ok(post(lab.reviewer, route, data, key=key))
    assert Notification.objects.filter(user=lab.supervisor).count() == 1
    assert LabEvent.objects.filter(item_id=item,kind="critical_escalate").count() == 1
    alarm.refresh_from_db()
    assert alarm.acknowledged_at is None
    ok(post(lab.doctor,f"critical-events/{alarm.pk}/acknowledge/"))
    assert post(lab.reviewer,route,data).status_code == 409
    history = ok(get(lab.doctor, f"critical-events/{alarm.pk}/history/"))["results"]
    assert [r["kind"] for r in history] == ["critical_acknowledge", "critical_escalate",
                                             "critical_escalation_recipients", "critical_opened"]
    assert get(lab.patient, f"critical-events/{alarm.pk}/history/").status_code == 403
