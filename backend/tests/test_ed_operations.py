from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from care.models import AuditEvent, Doctor, Notification, User
from ehr.models import ClinicalOrder, Entry, OrderEvent
from emergency.models import Appointment, CapacityDeclaration, Event, Placement, Space, SurgeDuty, Visit

from .test_emergency import BASE, api, arrive, call, ed, ip, ok
from .test_laboratory_workflow import lab


pytestmark = pytest.mark.django_db


def path(ed, resource):
    return BASE + f"units/{ed.unit.pk}/{resource}/"


def test_departure_correction_retains_the_original_event_and_occupancy(ed):
    state = arrive(ed)
    visit = Visit.objects.get(pk=state["visit"])
    state = ok(call(ed, ed.nurse, "move", state, space=ed.space.pk))
    departed = ok(call(
        ed, ed.nurse, "record-exceptional-departure", state,
        kind="patient-directed", departed_at=timezone.now(), detail="Synthetic original departure.",
    ))
    original = Event.objects.get(pk=departed["event"])
    ended = Placement.objects.get(visit=visit).ended
    visit.nursing_assignment.refresh_from_db()
    revoked = visit.nursing_assignment.revoked
    witness = User.objects.create_user(username="unassigned-doctor", role="doctor", location=ed.s.campus)
    Appointment.objects.create(user=witness, unit=ed.unit, expires=timezone.now() + timedelta(hours=1))
    new_time = original.effective_at - (original.effective_at - visit.arrived) / 2
    fields = dict(original_event=original.pk, departed_at=new_time, kind="before-evaluation", detail="Synthetic chart correction.")
    assert call(ed, witness, "correct-departure", departed, **fields).status_code == 403
    assert call(ed, ed.nurse, "correct-departure", departed, **fields).status_code == 403
    assert call(ed, ed.manager, "correct-departure", departed, **(fields | {"departed_at": timezone.now()})).status_code == 400
    key = uuid4()
    fixed = ok(call(ed, ed.manager, "correct-departure", departed, key=key, **fields))
    assert ok(call(ed, ed.manager, "correct-departure", departed, key=key, **fields)) == fixed
    assert call(ed, ed.manager, "correct-departure", departed, **fields).status_code == 409
    assert call(ed, ed.manager, "correct-departure", fixed, **fields).status_code == 409
    visit.refresh_from_db()
    original.refresh_from_db()
    assert visit.departed == new_time and original.fields["kind"] == "patient-directed"
    assert Placement.objects.get(visit=visit).ended == ended
    assert visit.nursing_assignment.revoked == revoked
    record = ok(api(ed.manager).get(path(ed, "departures")))["results"][0]
    assert record["id"] == original.pk and record["correction_event"] == fixed["event"]
    assert record["departure_kind"] == "before-evaluation"
    assert parse_datetime(record["effective_at"]) == original.effective_at
    assert ok(api(witness).get(path(ed, "departures")))["count"] == 0
    assert api(ed.s.reception).get(path(ed, "departures")).status_code == 403
    assert ok(api(ed.manager).get(path(ed, "report")))["activity"]["exceptional_departures"] == [
        {"fields__kind": "before-evaluation", "count": 1},
    ]


def test_referral_escalates_after_the_documented_deadline_without_changing_ownership(ed):
    state = arrive(ed)
    visit = Visit.objects.get(pk=state["visit"])
    first = User.objects.create_user(username="original-consultant", role="doctor", location=ed.s.campus)
    receiver = User.objects.create_user(username="escalation-doctor", role="doctor", location=ed.s.campus)
    first_profile = Doctor.objects.create(user=first, name=first.username, location=ed.s.campus, department=ed.s.department)
    Doctor.objects.create(user=receiver, name=receiver.username, location=ed.s.campus, department=ed.s.department)
    Appointment.objects.create(user=receiver, unit=ed.unit, expires=timezone.now() + timedelta(hours=1))
    order = ClinicalOrder.objects.create(
        encounter=visit.encounter, author=ed.s.physician, kind="referral", request_key=uuid4(),
        request="Synthetic consultation", priority="routine", destination="Synthetic consultation service",
        recipient=first_profile, status="requested",
    )
    sent = OrderEvent.objects.create(order=order, actor=ed.s.physician, status="requested")
    OrderEvent.objects.filter(pk=sent.pk).update(created=timezone.now() - timedelta(hours=1))
    actor = ed.s.physician
    fields = dict(consultation=str(order.pk), detail="Synthetic deadline.")
    escalate = dict(consultation=str(order.pk), recipient=receiver.pk, detail="Overdue synthetic referral.")
    assert call(ed, actor, "escalate-consultation", state, **escalate).status_code == 409
    state = ok(call(ed, actor, "consultation-deadline", state, response_due_at=timezone.now()+timedelta(minutes=30), **fields))
    assert call(ed, actor, "escalate-consultation", state, **escalate).status_code == 409
    state = ok(call(ed, actor, "consultation-deadline", state, response_due_at=timezone.now()-timedelta(minutes=10), **fields))
    detail = ok(api(actor).get(path(ed, f"visits/{visit.pk}")))
    assert detail["consultations"][0]["overdue"] is True
    assert call(ed, ed.nurse, "escalate-consultation", state, **escalate).status_code == 403
    state = ok(call(ed, actor, "escalate-consultation", state, **escalate))
    assert call(ed, actor, "escalate-consultation", state, **escalate).status_code == 409
    assert Notification.objects.filter(user=receiver, message__contains="overdue ED consultation").exists()
    order.refresh_from_db()
    assert order.status == "requested" and order.recipient_id == first_profile.pk
    assert ok(api(receiver).get(path(ed, "inbox")))["results"][0]["id"] == state["event"]
    ok(call(ed, receiver, "acknowledge", state, event=state["event"]))
    assert ok(api(receiver).get(path(ed, "inbox")))["count"] == 0
    assert api(receiver).get(path(ed, f"visits/{visit.pk}")).status_code == 403


def test_observation_trends_and_plan_preserve_the_ehr_source(ed):
    state = arrive(ed)
    visit = Visit.objects.get(pk=state["visit"])
    recorded = timezone.now()
    author = ed.s.physician
    first = Entry.objects.create(
        encounter=visit.encounter, author=author, kind="vital",
        fields={"measurement": "heart_rate", "value": "71", "observed_at": (recorded-timedelta(minutes=6)).isoformat()},
    )
    latest = Entry.objects.create(
        encounter=visit.encounter, author=author, kind="vital",
        fields={"measurement": "heart_rate", "value": "75", "observed_at": (recorded-timedelta(minutes=3)).isoformat()},
    )
    corrected = Entry.objects.create(
        encounter=visit.encounter, author=author, kind="vital", corrects=first,
        fields={"measurement": "heart_rate", "value": "70", "observed_at": first.fields["observed_at"]},
    )
    pressure = Entry.objects.create(
        encounter=visit.encounter, author=author, kind="blood_pressure", fields={"systolic": "120", "diastolic": "80"},
    )
    plan = dict(recipient=ed.nurse.pk, review_at=recorded+timedelta(minutes=15), detail="Review synthetic observations.")
    assert call(ed, author, "observation-plan", state, **plan).status_code == 409
    state = ok(call(ed, author, "observation-start", state, detail="Synthetic observation period."))
    assert call(ed, author, "observation-plan", state, **(plan | {"review_at": recorded+timedelta(days=1)})).status_code == 400
    state = ok(call(ed, author, "observation-plan", state, **plan))
    detail = path(ed, f"visits/{visit.pk}")
    document = ok(api(ed.nurse).get(detail))
    assert document["observation_plan"]["recipient"] == ed.nurse.pk
    trends = {series["measurement"]: series for series in document["observation_trends"]}
    assert [point["entry_id"] for point in trends["heart_rate"]["points"]] == [corrected.pk, latest.pk]
    assert trends["heart_rate"]["unit"] == "/min"
    assert trends["blood_pressure"]["points"][0]["entry_id"] == pressure.pk
    ok(call(ed, author, "observation-end", state, detail="Synthetic plan reviewed."))
    assert ok(api(ed.nurse).get(detail))["observation_plan"] is None
    assert api(ed.manager).get(detail).status_code == 403


def test_capacity_ends_new_temporary_placement_and_keeps_occupied_bays(ed):
    manager = ed.manager
    fields = dict(staffed_bays=2, area="Overflow", temporary_bays="Overflow 1\nOverflow 2",
                  expires=timezone.now()+timedelta(hours=1), reason="Synthetic capacity exercise.")
    assert call(ed, ed.nurse, "declare-capacity", **fields).status_code == 403
    assert call(ed, manager, "declare-capacity", **(fields | {"staffed_bays": 9})).status_code == 400
    key = uuid4()
    result = ok(call(ed, manager, "declare-capacity", key=key, **fields))
    assert ok(call(ed, manager, "declare-capacity", key=key, **fields)) == result
    assert call(ed, manager, "declare-capacity", **fields).status_code == 409
    capacity = CapacityDeclaration.objects.get(pk=result["capacity"])
    occupied, unoccupied = list(capacity.bays.order_by("label"))
    assert ok(api(manager).get(path(ed, "capacity")))["results"][0]["active"] is True
    assert api(ed.nurse).get(path(ed, "capacity")).status_code == 403
    state = arrive(ed)
    state = ok(call(ed, ed.nurse, "move", state, space=occupied.pk))
    ok(call(ed, manager, "finish-capacity", declaration=capacity.pk, reason="Synthetic exercise finished."))
    assert Placement.objects.get(visit_id=state["visit"]).ended is None
    assert call(ed, ed.nurse, "move", state, space=unoccupied.pk).status_code == 409
    assert ok(api(manager).get(path(ed, "capacity")))["results"][0]["active"] is False
    assert ok(api(manager).get(path(ed, "report")))["usable_bays"] == 1
    assert ok(api(ed.nurse).get(path(ed, "spaces"), {"assignable": "1"}))["count"] == 1
    assert AuditEvent.objects.filter(action="ed.finish-capacity", object_id=str(capacity.pk)).exists()


def test_surge_duty_ends_scoped_access_and_preserves_standard_expiry(ed):
    actor = ed.manager
    nurse = ed.nurse
    original = Appointment.objects.get(user=nurse, unit=ed.unit)
    expiry = original.expires
    fields = dict(staff=nurse.pk, expires=expiry+timedelta(hours=1), reason="Synthetic shift coverage.")
    assert call(ed, ed.s.physician, "grant-surge-duty", **fields).status_code == 403
    assert call(ed, actor, "grant-surge-duty", **(fields | {"expires": expiry})).status_code == 409
    granted = ok(call(ed, actor, "grant-surge-duty", **fields))
    assert call(ed, actor, "grant-surge-duty", **fields).status_code == 409
    original.refresh_from_db()
    assert original.expires == expiry and original.surge_expires == fields["expires"]
    assert ok(api(actor).get(path(ed, "surge-staffing")))["results"][0]["active"] is True
    assert api(nurse).get(path(ed, "surge-staffing")).status_code == 403
    Appointment.objects.filter(pk=original.pk).update(expires=timezone.now()-timedelta(seconds=1))
    assert ok(api(nurse).get(BASE + "workspace/"))["units"][0]["triage"] is False
    assert api(nurse).get(path(ed, "board")).status_code == 200
    ok(call(ed, actor, "finish-surge-duty", duty=granted["surge_duty"], reason="Synthetic shift ended."))
    assert api(nurse).get(path(ed, "board")).status_code == 404
    assert SurgeDuty.objects.get(pk=granted["surge_duty"]).finished_by == actor
    original.refresh_from_db()
    assert original.surge_expires is None and original.expires < timezone.now()


def test_unit_report_counts_carryover_and_withholds_patient_details(ed, lab):
    from laboratory.models import LabOrder, LabOrderItem
    from radiology.models import ImagingOrder, Procedure

    local = timezone.localdate()
    midnight = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = local - timedelta(days=1)
    existing = Visit.objects.get(pk=arrive(ed)["visit"])
    Visit.objects.filter(pk=existing.pk).update(arrived=midnight-timedelta(days=2))
    active = Visit.objects.get(pk=arrive(ed)["visit"])
    Visit.objects.filter(pk=active.pk).update(arrived=midnight+timedelta(seconds=1))
    order = LabOrder.objects.create(encounter=active.encounter, patient=active.patient, doctor=active.encounter.doctor.user,
                                    origin=ed.s.campus, campus=ed.s.campus)
    LabOrderItem.objects.create(order=order, test=lab.test, code="SYNTH", name="Synthetic item", result_type="text", status="ordered")
    procedure = Procedure.objects.create(campus=ed.s.campus, code="SYNTH", name="Synthetic imaging", modality="CR")
    ImagingOrder.objects.create(encounter=active.encounter, procedure=procedure, requester=ed.s.physician,
                                indication="Synthetic report fixture", priority="routine")
    uri = path(ed, "report")
    report = ok(api(ed.manager).get(uri, {"start": yesterday, "end": local}))
    assert report["activity"]["occupancy_by_day"] == [
        {"day": str(yesterday), "present_at_day_end": 1}, {"day": str(local), "present_at_day_end": 2},
    ]
    assert report["workload"]["nurses"] == report["workload"]["physicians"] == 1
    assert report["workload"]["pending_laboratory_items"] == report["workload"]["pending_radiology_orders"] == 1
    assert "Synthetic report fixture" not in str(report)
    assert api(ed.nurse).get(uri).status_code == 403
    Visit.objects.filter(pk=existing.pk).update(departed=midnight)
    report = ok(api(ed.manager).get(uri, {"start": local, "end": local}))
    assert report["activity"]["occupancy_by_day"][0]["present_at_day_end"] == 1
