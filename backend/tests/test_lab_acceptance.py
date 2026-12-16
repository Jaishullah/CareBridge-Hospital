"""Synthetic requirements acceptance cases for the integrated Laboratory 1.1 module."""
from datetime import timedelta

import pytest

from .fhir_schema import assert_r4_schema
from django.utils import timezone
from laboratory.models import LabOrderItem, LabEvent
from .test_laboratory_workflow import lab, action, client, collect, get, ok, order, post

pytestmark = pytest.mark.django_db


def test_cross_campus_custody_and_search(lab):
    lab.test.campus = lab.second
    lab.test.save()
    ordered = order(lab)
    item = ordered["items"][0]["id"]
    accession = collect(lab, ordered)
    assert action(lab.elsewhere,item,"receive",accession=accession).status_code == 409
    assert action(lab.collector,item,"transfer",accession=accession,destination=lab.campus.pk).status_code == 400
    ok(action(lab.collector,item,"transfer",accession=accession,destination=lab.second.pk))
    assert action(lab.tech,item,"receive",accession=accession).status_code == 404
    ok(action(lab.elsewhere,item,"receive",accession=accession))
    route = f"items/{item}/custody/"
    rows = ok(get(lab.collector,route))["results"]
    assert [r["kind"] for r in rows] == ["receive","transfer","collect"]
    assert all(r["data"]["accession"] == accession for r in rows)
    assert rows[0]["data"]["campus"] == lab.second.pk
    assert rows[1]["data"]["origin"] == lab.campus.pk
    assert get(lab.patient,route).status_code == 403
    assert ok(get(lab.elsewhere,"worklist/",accession=accession))["count"] == 1
    assert ok(get(lab.tech,"worklist/",accession=accession))["count"] == 0


def test_quality_incident_review_and_campus_isolation(lab):
    row = ok(post(lab.tech,"quality-incidents/",{"description":"Synthetic label discrepancy"}))
    route = f"quality-incidents/{row['id']}/review/"
    assert ok(get(lab.elsewhere,"quality-incidents/"))["count"] == 0
    assert get(lab.patient,"quality-incidents/").status_code == 403
    details = {"corrective_action":"Verified synthetic replacement label"}
    assert post(lab.tech,route,details).status_code == 403
    assert post(lab.supervisor,route,{}).status_code == 400
    updated = ok(post(lab.supervisor,route,details))
    assert updated["status"] == "reviewed" and updated["reviewed_by"] == lab.supervisor.pk
    assert updated["recorded_by"] == lab.tech.pk and updated["corrective_action"] == details["corrective_action"]
    assert post(lab.supervisor,route,details).status_code == 409


def test_equipment_history_is_scoped_and_preserves_previous_state(lab):
    record = ok(post(lab.supervisor,"equipment/",{"campus":lab.campus.pk,"name":"Training device","code":"TRAIN-1"}))
    path = f"/api/v1/laboratory/equipment/{record['id']}/"
    ok(client(lab.supervisor).patch(path,{"maintenance_note":"Synthetic inspection","calibration_status":"overdue"},format="json"))
    route = f"equipment/{record['id']}/history/"
    rows = ok(get(lab.tech,route))["results"]
    assert [r["calibration_status"] for r in rows] == ["overdue","unknown"]
    assert rows[0]["actor"] == lab.supervisor.pk
    assert get(lab.elsewhere,route).status_code == 404
    assert get(lab.patient,route).status_code == 403


def test_overdue_filter_uses_ordered_turnaround_and_excludes_finished(lab):
    ordered = order(lab)
    item = LabOrderItem.objects.get(order_id=ordered['id'])
    due = item.due_at
    assert due == item.order.created + timedelta(minutes=lab.test.turnaround_minutes)
    lab.test.turnaround_minutes += 1
    lab.test.save()
    item.refresh_from_db()
    assert item.due_at == due
    assert ok(get(lab.tech,"worklist/",queue="overdue"))["count"] == 0
    item.due_at = timezone.now() - timedelta(minutes=1)
    item.save()
    assert ok(get(lab.tech,"worklist/",queue="overdue"))["count"] == 1
    assert ok(get(lab.elsewhere,"worklist/",queue="overdue"))["count"] == 0
    item.status = "released"
    item.save()
    assert ok(get(lab.tech,"worklist/",queue="overdue"))["count"] == 0


def test_configured_qc_expiry_and_acknowledgement_deadline(lab):
    from laboratory.models import LabCriticalEvent, LabQualityControl
    from .test_laboratory_workflow import submitted, control

    lab.test.qc_valid_minutes = 15
    lab.test.critical_ack_minutes = 20
    lab.test.save()
    _, item = submitted(lab, critical=True)
    control(lab,"pass")
    LabQualityControl.objects.update(created=timezone.now()-timedelta(minutes=16))
    assert ok(get(lab.supervisor,"analytics/"))["qc_holds"] == 1
    assert action(lab.reviewer,item,"approve").status_code == 409
    control(lab,"pass")
    assert ok(get(lab.supervisor,"analytics/"))["qc_holds"] == 0
    ok(action(lab.reviewer,item,"approve"))
    alarm = LabCriticalEvent.objects.get(item_id=item)
    assert alarm.acknowledgement_due > timezone.now()
    assert ok(get(lab.doctor,"worklist/",queue="late-critical"))["count"] == 0
    alarm.acknowledgement_due = timezone.now() - timedelta(seconds=1)
    alarm.save()
    assert ok(get(lab.doctor,"worklist/",queue="late-critical"))["count"] == 1
    ok(post(lab.doctor,f"critical-events/{alarm.pk}/acknowledge/"))
    assert ok(get(lab.doctor,"worklist/",queue="late-critical"))["count"] == 0
    LabQualityControl.objects.update(created=timezone.now()-timedelta(minutes=16))
    assert action(lab.reviewer,item,"release").status_code == 409


def test_local_exchange_collection_resolves_released_references(lab):
    from laboratory.interoperability import training_collection
    from laboratory.models import LabReport
    from .test_laboratory_workflow import submitted, control

    _, item = submitted(lab)
    control(lab,"pass")
    ok(action(lab.reviewer,item,"approve"))
    report = LabReport.objects.get(item_id=item)
    with pytest.raises(ValueError):
        training_collection(report)
    ok(action(lab.reviewer,item,"release"))
    report.refresh_from_db()
    bundle = training_collection(report)
    assert_r4_schema(bundle)
    ids = {entry["fullUrl"].split("/fhir/")[1] for entry in bundle["entry"]}
    assert len(ids) == len(bundle["entry"])

    def check(value):
        if isinstance(value,dict):
            for field, child in value.items():
                if field=="reference":
                    assert child in ids
                else:
                    check(child)
        elif isinstance(value,list):
            for child in value:
                check(child)
    check(bundle)
    assert {r.split("/")[0] for r in ids} == {"Patient","Organization","Practitioner","ServiceRequest",
                                               "Specimen","Observation","DiagnosticReport"}


def test_unavailable_numeric_result_cannot_carry_an_invented_value(lab):
    from laboratory.models import LabResult, LabReport
    from laboratory.interoperability import report_resources
    from .test_laboratory_workflow import control
    ordered = order(lab)
    item = ordered["items"][0]["id"]
    accession = collect(lab,ordered)
    ok(action(lab.tech,item,"receive",accession=accession))
    assert action(lab.tech,item,"enter",flag="unavailable").status_code == 400
    assert action(lab.tech,item,"enter",flag="unavailable",value="0",basis="Training").status_code == 400
    ok(action(lab.tech,item,"enter",flag="unavailable",basis="Synthetic missing measurement"))
    assert LabResult.objects.get(item_id=item).value == ""
    ok(action(lab.tech,item,"submit"))
    control(lab,"pass")
    ok(action(lab.reviewer,item,"approve"))
    ok(action(lab.reviewer,item,"release"))
    _, observation=report_resources(LabReport.objects.get(item_id=item))
    assert observation["dataAbsentReason"]["text"] == "Synthetic missing measurement"
    assert "valueString" not in observation
