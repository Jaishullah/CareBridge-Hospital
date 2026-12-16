from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4
import pytest
from django.db import connections, close_old_connections
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from emergency.models import (
    Appointment,
    Event,
    IdentityLink,
    Placement,
    Space,
    Unit,
    Visit,
)
from .test_inpatient import ip, api, approved, do
from .test_laboratory_workflow import lab

BASE = "/api/v1/emergency/"
pytestmark = pytest.mark.django_db


@pytest.fixture
def ed(ip):
    ip.unit = Unit.objects.create(
        name="Training ED", department=ip.s.department, demonstration_triage=True
    )
    ip.space = Space.objects.create(unit=ip.unit, label="Bay A")
    for user in (
        ip.s.physician,
        ip.nurse,
        ip.s.reception,
        ip.manager,
        ip.desk,
        ip.cleaner,
    ):
        Appointment.objects.create(
            user=user,
            unit=ip.unit,
            triage=user == ip.nurse,
            expires=timezone.now() + timedelta(hours=4),
        )
    return ip


def call(x, actor, action, current=None, key=None, **data):
    if current:
        data.update({k: current[k] for k in ("visit", "revision")})
    return api(actor).post(
        BASE + "actions/" + action + "/",
        dict(unit=x.unit.pk, request_key=str(key or uuid4()), **data),
        format="json",
    )


def ok(response):
    assert response.status_code == 200, response.content
    return response.json()


def arrive(x, **kwargs):
    return ok(
        call(
            x,
            x.s.reception,
            "arrive",
            mode="temporary",
            source="walk-in",
            doctor=x.s.physician.pk,
            nurse=x.nurse.pk,
            **kwargs,
        )
    )


def test_temporary_and_link(ed):
    key = uuid4()
    a = arrive(ed, key=key)
    assert arrive(ed, key=key) == a and Visit.objects.count() == 1
    assert (
        call(
            ed, ed.s.reception, "arrive", key=key, mode="temporary", source="other"
        ).status_code
        == 409
    )
    v = Visit.objects.get()
    assert (
        v.patient_id == v.encounter.patient_id
        and not v.patient.is_active
        and not v.patient.has_usable_password()
    )
    ok(
        call(
            ed,
            ed.desk,
            "link-identity",
            a,
            patient=ed.s.patient.pk,
            detail="Synthetic verified identifier",
        )
    )
    assert IdentityLink.objects.get().verified_patient == ed.s.patient
    assert Visit.objects.get().patient_id == v.patient_id


def test_priority_and_denials(ed):
    a = arrive(ed)
    for actor, code in [(ed.s.reception, 403), (ed.s.foreign_reception, 404)]:
        assert (
            call(ed, actor, "triage", a, rank=2, reason="Training").status_code == code
        )
    b = ok(call(ed, ed.nurse, "triage", a, rank=2, reason="Training"))
    ok(call(ed, ed.nurse, "triage", b, rank=1, reason="Reassessment"))
    assert list(
        Event.objects.filter(action="triage")
        .order_by("id")
        .values_list("fields__rank", flat=True)
    ) == [2, 1]
    assert call(ed, ed.nurse, "triage", a, rank=3, reason="Stale").status_code == 409
    ed.unit.demonstration_triage = False
    ed.unit.save()
    assert (
        call(
            ed, ed.nurse, "triage", b | {"revision": 3}, rank=2, reason="Training"
        ).status_code
        == 403
    )
    url = BASE + f"units/{ed.unit.pk}/visits/{a['visit']}/"
    assert api(ed.s.reception).get(url).status_code == 403
    assert api(ed.s.physician).get(url).status_code == 200


def test_handover_and_discharge(ed):
    a = arrive(ed)
    a = ok(call(ed, ed.nurse, "move", a, space=ed.space.pk))
    a = ok(
        call(
            ed,
            ed.nurse,
            "handover",
            a,
            recipient=ed.s.physician.pk,
            detail="Synthetic pending task",
        )
    )
    inbox = BASE + f"units/{ed.unit.pk}/inbox/"
    assert api(ed.s.physician).get(inbox).json()["count"] == 1
    a = ok(call(ed, ed.s.physician, "acknowledge", a, event=a["event"]))
    assert api(ed.s.physician).get(inbox).json()["count"] == 0
    assert (
        call(
            ed, ed.nurse, "decide", a, outcome="discharge", detail="Training"
        ).status_code
        == 403
    )
    a = ok(
        call(ed, ed.s.physician, "decide", a, outcome="discharge", detail="Training")
    )
    assert (
        call(ed, ed.nurse, "depart", a, detail="Attempt before review").status_code
        == 409
    )
    a = ok(
        call(
            ed,
            ed.s.physician,
            "discharge-summary",
            a,
            instructions="Training",
            follow_up="Training",
            outstanding="Synthetic item",
        )
    )
    assert (
        call(
            ed,
            ed.s.physician,
            "review-discharge",
            a,
            recipient=ed.s.physician.pk,
            detail="Follow up synthetic result",
        ).status_code
        == 409
    )
    from ehr.models import MedicationReview

    MedicationReview.objects.create(
        encounter=Visit.objects.get().encounter,
        author=ed.s.physician,
        outcome="reviewed",
        explanation="Synthetic",
        reported_entries=[],
        reviewed_orders=[],
    )
    a = ok(
        call(
            ed,
            ed.s.physician,
            "review-discharge",
            a,
            recipient=ed.s.physician.pk,
            detail="Follow up synthetic result",
        )
    )
    departed = ok(call(ed, ed.nurse, "depart", a, detail="Physical departure confirmed"))
    route = BASE + f"units/{ed.unit.pk}/followups/"
    record = ok(api(ed.s.physician).get(route))["results"][0]
    assert api(ed.nurse).get(route).status_code == 403

    from care.models import Doctor, User

    receiver = User.objects.create_user(username="discharge-result-reviewer", role="doctor", location=ed.s.campus)
    Doctor.objects.create(user=receiver, name="Synthetic reviewer", department=ed.s.department, location=ed.s.campus)
    Appointment.objects.create(user=receiver, unit=ed.unit, expires=timezone.now() + timedelta(hours=1))
    offer = ok(call(
        ed, ed.s.physician, "offer-result-follow-up", departed, recipient=receiver.pk,
        detail="Synthetic diagnostic follow-up after ordinary discharge.",
    ))
    accepted = ok(call(ed, receiver, "accept-result-follow-up", offer, event=offer["event"]))
    results = BASE + f"units/{ed.unit.pk}/result-followups/{departed['visit']}/"
    assert api(ed.s.physician).get(results).status_code == 404
    assert ok(api(receiver).get(results)) == {"laboratory": [], "radiology": []}

    ok(
        call(
            ed,
            ed.s.physician,
            "close-followup",
            review=record["id"],
            detail="Synthetic review completed",
        )
    )
    assert ok(api(ed.s.physician).get(route))["count"] == 0
    assert ok(api(receiver).get(results)) == {"laboratory": [], "radiology": []}
    ok(call(ed, receiver, "close-result-follow-up", accepted, detail="Synthetic results reviewed."))
    assert api(receiver).get(results).status_code == 404
    assert Placement.objects.filter(ended=None).count() == 0
    ed.space.refresh_from_db()
    assert ed.space.status == "turnover"
    ok(call(ed, ed.cleaner, "clean", space=ed.space.pk))
    ed.space.refresh_from_db()
    assert ed.space.status == "available"


@pytest.mark.django_db(transaction=True)
def test_integrated_boarding(ed):
    a = ok(
        call(
            ed,
            ed.s.reception,
            "arrive",
            mode="identified",
            patient=ed.s.patient.pk,
            source="referral",
            doctor=ed.s.physician.pk,
            nurse=ed.nurse.pk,
        )
    )
    v = Visit.objects.get()
    assert (
        api(ed.s.physician).get(f"/api/v1/ehr/encounters/{v.encounter_id}/").status_code
        == 200
    )
    a = ok(call(ed, ed.nurse, "move", a, space=ed.space.pk))
    a = ok(
        call(ed, ed.s.physician, "decide", a, outcome="admission", detail="Synthetic")
    )
    assert call(ed, ed.nurse, "depart", a, detail="Training").status_code == 409
    assert Placement.objects.filter(ended=None).count() == 1
    r = approved(ed, v.encounter)
    do(ed.bed, "reserve", request=r, bed=ed.a, minutes=30)
    from .test_inpatient import post as ip_post

    assert (
        ip_post(
            ed.desk, "admit", request=r, bed=ed.a, verified_patient=v.patient_id
        ).status_code
        == 409
    )
    a = ok(
        call(
            ed,
            ed.nurse,
            "ward-handover",
            a,
            admission_request=r,
            detail="Training handover",
        )
    )
    Appointment.objects.filter(user=ed.manager, unit=ed.unit).delete()
    assert api(ed.manager).get(BASE + f"units/{ed.unit.pk}/board/").status_code == 404
    assert ok(api(ed.manager).get(BASE + f"units/{ed.unit.pk}/inbox/"))["count"] == 1
    a = ok(call(ed, ed.manager, "acknowledge", a, event=a["event"]))
    decision = v.events.get(action="decide")
    command_key = uuid4()
    barrier = Barrier(2)

    def attempt(index):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            if index == 0:
                return ip_post(
                    ed.desk,
                    "admit",
                    key=command_key,
                    request=r,
                    bed=ed.a,
                    verified_patient=v.patient_id,
                ).status_code
            return call(
                ed,
                ed.s.physician,
                "correct-decision",
                a,
                outcome="discharge",
                original_event=decision.pk,
                detail="Synthetic concurrent edit",
            ).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        admitted, corrected = pool.map(attempt, (0, 1))
    assert admitted in (200, 201) and corrected == 409
    assert v.events.get(action="depart").request_key == command_key
    v.refresh_from_db()
    assert v.departed and not Placement.objects.filter(ended=None).exists()
    assert (
        api(ed.s.physician).get(f"/api/v1/ehr/encounters/{v.encounter_id}/").status_code
        == 200
    )


@pytest.mark.django_db(transaction=True)
def test_two_teams_one_space(ed):
    first, second = arrive(ed), arrive(ed)
    gate = Barrier(2)

    def contender(pair):
        close_old_connections()
        try:
            actor, visit = pair
            gate.wait(timeout=5)
            return call(ed, actor, "move", visit, space=ed.space.pk).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        assert sorted(
            pool.map(contender, [(ed.nurse, first), (ed.s.physician, second)])
        ) == [200, 409]
    assert Placement.objects.filter(ended=None).count() == 1


def test_clinical_records_and_revocation(ed):
    a = arrive(ed)
    v = Visit.objects.get()
    ok(
        call(
            ed,
            ed.s.physician,
            "procedure",
            a,
            detail="Fictional procedure documentation",
        )
    )
    v.encounter.refresh_from_db()

    def nursing(kind, fields):
        v.encounter.refresh_from_db()
        return api(ed.nurse).post(
            f"/api/v1/ehr/nursing/{v.nursing_assignment_id}/record/",
            {"revision": v.encounter.revision, "kind": kind, "fields": fields},
            format="json",
        )

    assert (
        nursing(
            "nursing_note", {"subject": "Teaching", "detail": "Synthetic progress"}
        ).status_code
        == 201
    )
    assert (
        nursing("vital", {"measurement": "temperature", "value": "35.1"}).status_code
        == 201
    )
    assert set(v.encounter.entries.values_list("kind", flat=True)) == {
        "vital",
        "nursing_note",
        "note",
    }
    detail = BASE + f"units/{ed.unit.pk}/visits/{v.pk}/"
    assert len(api(ed.nurse).get(detail).json()["clinical_entries"]) == 2
    v.nursing_assignment.revoked = timezone.now()
    v.nursing_assignment.save()
    assert api(ed.nurse).get(detail).status_code == 403
    assert (
        nursing(
            "nursing_note", {"subject": "Training", "detail": "Expired"}
        ).status_code
        == 404
    )


def test_external_departure_and_independent_ack(ed):
    a = arrive(ed)
    a = ok(
        call(
            ed,
            ed.s.physician,
            "decide",
            a,
            outcome="external-transfer",
            detail="Synthetic destination",
        )
    )
    assert call(ed, ed.s.physician, "depart", a, detail="Confirmed").status_code == 409
    a = ok(
        call(
            ed,
            ed.s.physician,
            "accept-transfer",
            a,
            facility="Demo West",
            accepting_contact="Synthetic clinician",
            transport_reference="Demo van",
            detail="Training facility confirmed by phone",
        )
    )
    a = ok(
        call(
            ed, ed.nurse, "handover", a, recipient=ed.s.physician.pk, detail="Training"
        )
    )
    assert call(ed, ed.nurse, "acknowledge", a, event=a["event"]).status_code == 404
    a = ok(call(ed, ed.s.physician, "acknowledge", a, event=a["event"]))
    ok(call(ed, ed.nurse, "depart", a, detail="Transport departure recorded"))


def test_departure_before_evaluation_keeps_distinct_provenance(ed):
    current = ok(
        call(ed, ed.s.reception, "arrive", mode="temporary", source="walk-in")
    )
    visit = Visit.objects.get(pk=current["visit"])
    action = "record-exceptional-departure"
    departed_at = timezone.now()
    payload = {
        "kind": "before-evaluation",
        "departed_at": departed_at,
        "detail": "Fictional departure observed by staff",
    }
    assert call(ed, ed.s.reception, action, current, **payload).status_code == 403
    assert call(ed, ed.s.foreign_reception, action, current, **payload).status_code == 404
    invalid = {**payload, "departed_at": visit.arrived - timedelta(seconds=1)}
    assert call(ed, ed.nurse, action, current, **invalid).status_code == 400
    key = uuid4()
    recorded = ok(call(ed, ed.nurse, action, current, key=key, **payload))
    assert ok(call(ed, ed.nurse, action, current, key=key, **payload)) == recorded
    assert call(ed, ed.nurse, action, current, **payload).status_code == 409
    visit.refresh_from_db()
    assert visit.departed == departed_at and not visit.disposition and not visit.decided
    event = visit.events.get(action=action)
    assert event.effective_at == departed_at <= event.recorded
    assert event.request_key == key and event.actor_role == "nurse"
    path = BASE + f"units/{ed.unit.pk}/"
    assert ok(api(ed.s.reception).get(path + "board/"))["count"] == 0
    assert ok(api(ed.manager).get(path + "report/"))["activity"]["exceptional_departures"] == [
        {"fields__kind": "before-evaluation", "count": 1}
    ]


def test_patient_directed_departure_preserves_admission_and_followup(ed):
    from inpatient.models import Request, Stay
    from .test_inpatient import post as ip_post

    visit_state = arrive(ed)
    visit = Visit.objects.get(pk=visit_state["visit"])
    visit_state = ok(call(ed, ed.nurse, "move", visit_state, space=ed.space.pk))
    visit_state = ok(
        call(ed, ed.s.physician, "decide", visit_state, outcome="admission", detail="Training")
    )
    request = approved(ed, visit.encounter)
    do(ed.bed, "reserve", request=request, bed=ed.a, minutes=30)
    visit_state = ok(
        call(ed, ed.nurse, "ward-handover", visit_state, admission_request=request, detail="Training")
    )
    visit_state = ok(call(ed, ed.manager, "acknowledge", visit_state, event=visit_state["event"]))
    recorded = ok(
        call(
            ed,
            ed.nurse,
            "record-exceptional-departure",
            visit_state,
            kind="patient-directed",
            departed_at=timezone.now(),
            detail="Fictional patient-directed departure",
        )
    )
    visit.refresh_from_db()
    assert visit.disposition == "admission" and visit.decided < visit.departed
    assert visit.nursing_assignment.revoked and visit.encounter.signed is None
    assert Request.objects.get(pk=request).status == "approved"
    assert not Placement.objects.filter(visit=visit, ended=None).exists()
    assert Event.objects.get(pk=recorded["event"]).fields["follow_up_owner"] == ed.s.physician.pk
    assert ip_post(ed.desk, "admit", request=request, bed=ed.a, verified_patient=visit.patient_id).status_code == 409
    assert not Stay.objects.filter(request_id=request).exists()
    path = BASE + f"units/{ed.unit.pk}/"
    assert ok(api(ed.s.physician).get(path + "exceptional-departures/"))["results"][0]["visit_id"] == str(visit.pk)
    assert api(ed.s.reception).get(path + "exceptional-departures/").status_code == 403
    detail = path + f"visits/{visit.pk}/"
    assert api(ed.s.physician).get(detail).status_code == 200
    assert api(ed.nurse).get(detail).status_code == 403
    assert api(ed.s.physician).get(f"/api/v1/ehr/encounters/{visit.encounter_id}/").status_code == 404


def test_ed_encounter_mapping(ed):
    from ehr.fhir import collection

    arrive(ed)
    visit = Visit.objects.get()
    resources = [e["resource"] for e in collection(visit.encounter)["entry"]]
    item = next(r for r in resources if r["resourceType"] == "Encounter")
    assert item["class"]["code"] == "EMER" and item["status"] == "in-progress"
    assert "end" not in item["period"]


def test_ems_and_aggregate(ed):
    a = ok(
        call(
            ed,
            ed.s.physician,
            "arrive",
            mode="temporary",
            source="ambulance",
            doctor=ed.s.physician.pk,
        )
    )
    a = ok(
        call(
            ed,
            ed.s.physician,
            "prehospital",
            a,
            source_reference="SYN-EMS",
            reported_by="Fictional crew",
            observed_at=timezone.now() - timedelta(minutes=8),
            detail="Source report for training",
        )
    )
    a = ok(call(ed, ed.nurse, "triage", a, rank=2, reason="Training priority"))
    url = BASE + f"units/{ed.unit.pk}/report/"
    data = ok(api(ed.manager).get(url))["activity"]
    assert (
        data["visits"] == 1
        and data["assessments"] == 1
        and data["mean_minutes"]["length_of_stay"] is None
    )
    assert (
        api(ed.manager)
        .get(url, {"start": "2020-01-01", "end": "2026-12-06"})
        .status_code
        == 400
    )
    assert api(ed.s.reception).get(url).status_code == 403


def test_ed_order_through_release_and_amendment(ed, lab):
    from laboratory.models import LabOrder
    from .test_laboratory_workflow import action, current, control

    a = ok(
        call(
            ed,
            ed.s.physician,
            "arrive",
            mode="identified",
            patient=lab.patient.pk,
            source="walk-in",
            doctor=lab.doctor.pk,
            nurse=ed.nurse.pk,
        )
    )
    key = uuid4()
    for _ in range(2):
        ok(call(ed, lab.doctor, "laboratory-order", a, key=key, test=lab.test.pk))
    order = LabOrder.objects.get()
    assert order.encounter_id == Visit.objects.get().encounter_id
    item = order.items.get()
    detail = BASE + f"units/{ed.unit.pk}/visits/{a['visit']}/"
    board = BASE + f"units/{ed.unit.pk}/board/"

    def pending(actor):
        return ok(api(actor).get(board))["results"][0]["pending_laboratory"]

    from care.models import User

    unassigned_doctor = User.objects.create_user(
        username="ed-training-unassigned", role="doctor", location=ed.s.campus
    )
    Appointment.objects.create(
        user=unassigned_doctor, unit=ed.unit, expires=timezone.now() + timedelta(hours=1)
    )
    assert pending(lab.doctor) is True
    assert pending(ed.s.reception) is None
    assert pending(unassigned_doctor) is None

    def result():
        return ok(api(lab.doctor).get(detail))["laboratory"][0]

    ok(action(lab.collector, item.pk, "collect", patient=lab.patient.pk))
    ok(
        action(
            lab.tech, item.pk, "receive", accession=str(item.specimens.get().accession)
        )
    )
    ok(
        action(
            lab.tech,
            item.pk,
            "enter",
            value="7.25",
            flag="critical",
            basis="Manual synthetic flag",
        )
    )
    ok(action(lab.tech, item.pk, "submit"))
    control(lab, "pass")
    ok(action(lab.reviewer, item.pk, "approve"))
    assert result()["released_value"] is None
    assert result()["critical_pending"]
    ok(action(lab.reviewer, item.pk, "release"))
    assert result()["released_value"] == "7.25" and result()["specimens"] == [
        "received"
    ]
    assert not ok(api(ed.nurse).get(detail))["laboratory"]
    assert pending(lab.doctor) is False
    ok(action(lab.reviewer, item.pk, "amend", reason="Training correction"))
    assert result()["released_value"] is None
    assert pending(lab.doctor) is True


def test_observation_task_and_corrected_decision(ed):
    a = arrive(ed)
    a = ok(call(ed, ed.s.physician, "observation-start", a, detail="Training interval"))
    a = ok(
        call(
            ed,
            ed.s.physician,
            "observation-task",
            a,
            recipient=ed.nurse.pk,
            detail="Synthetic documentation",
        )
    )
    board = BASE + f"units/{ed.unit.pk}/board/"

    def assigned_task(actor):
        return ok(api(actor).get(board))["results"][0]["assigned_observation_task"]

    assert assigned_task(ed.nurse) is True
    assert assigned_task(ed.s.physician) is False
    assert assigned_task(ed.s.reception) is None
    a = ok(call(ed, ed.nurse, "complete-task", a, event=a["event"]))
    assert assigned_task(ed.nurse) is False
    a = ok(call(ed, ed.nurse, "observation-end", a, detail="Training complete"))
    first = ok(
        call(
            ed,
            ed.s.physician,
            "decide",
            a,
            outcome="external-transfer",
            detail="First decision",
        )
    )
    a = ok(
        call(
            ed,
            ed.s.physician,
            "correct-decision",
            first,
            original_event=first["event"],
            outcome="discharge",
            detail="Recorded correction",
        )
    )
    ok(
        call(
            ed,
            ed.s.physician,
            "discharge-summary",
            a,
            instructions="Fictional instructions",
            follow_up="Training contact",
            outstanding="Synthetic review",
        )
    )
    assert (
        Visit.objects.get()
        .encounter.entries.filter(fields__note_type="discharge")
        .count()
        == 1
    )
    assert Event.objects.get(pk=first["event"]).fields["outcome"] == "external-transfer"


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("case", ["same-arrival", "competing-assessment"])
def test_concurrent_ed_retries_and_reassessment(ed, case):
    gate = Barrier(2)
    key = uuid4()
    current = arrive(ed) if case == "competing-assessment" else None
    Appointment.objects.filter(user=ed.s.physician, unit=ed.unit).update(triage=True)

    def contender(i):
        close_old_connections()
        try:
            gate.wait(timeout=5)
            if case == "same-arrival":
                response = call(
                    ed,
                    ed.s.reception,
                    "arrive",
                    key=key,
                    source="ambulance",
                    mode="temporary",
                )
            else:
                response = call(
                    ed,
                    [ed.nurse, ed.s.physician][i],
                    "triage",
                    current,
                    rank=i + 1,
                    reason="Training",
                )
            return response.status_code, response.json()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        replies = list(pool.map(contender, range(2)))
    if case == "same-arrival":
        assert (
            replies[0] == replies[1]
            and replies[0][0] == 200
            and Visit.objects.count() == 1
        )
    else:
        assert (
            sorted(x[0] for x in replies) == [200, 409]
            and Event.objects.filter(action="triage").count() == 1
        )


def test_imaging_request_scoped_to_ed_duty(ed):
    from .test_radiology import do as ris_do, post as ris_post

    arrive(ed)
    v = Visit.objects.get()
    proc = ris_do(
        ed.admin,
        "procedure",
        code="ED-TRAIN",
        name="Training study",
        modality="DX",
        contrast=False,
    )["id"]
    values = {
        "encounter": str(v.encounter_id),
        "procedure": proc,
        "indication": "Training",
        "priority": "routine",
        "clinical_question": "Synthetic question",
    }
    ris_do(ed.s.physician, "request-with-question", **values)
    board = BASE + f"units/{ed.unit.pk}/board/"
    assert ok(api(ed.s.physician).get(board))["results"][0]["pending_radiology"] is True
    assert ok(api(ed.s.reception).get(board))["results"][0]["pending_radiology"] is None
    Appointment.objects.filter(unit=ed.unit, user=ed.s.physician).update(
        expires=timezone.now()
    )
    assert (
        ris_post(ed.s.physician, "request-with-question", **values).status_code == 404
    )


def test_board_filters_by_assigned_nurse_area_and_current_space(ed):
    assigned = arrive(ed)["visit"]
    waiting = ok(
        call(ed, ed.s.reception, "arrive", mode="temporary", source="walk-in")
    )["visit"]
    visit = Visit.objects.get(pk=assigned)
    visit.reassess_at = timezone.now() - timedelta(minutes=1)
    visit.save(update_fields=["reassess_at"])
    from django.core.management import call_command
    from io import StringIO

    options = {
        "department": ed.unit.department_id,
        "unit": ed.unit.name,
        "staff": [ed.s.reception.username],
        "spaces": [ed.space.label],
        "stdout": StringIO(),
    }
    call_command("configure_ed_training", area="Assessment", **options)
    call_command("configure_ed_training", **options)
    ed.space.refresh_from_db()
    assert ed.space.area == "Assessment"
    former_space = Space.objects.create(unit=ed.unit, label="Former bay", area="Waiting")
    Space.objects.create(unit=ed.unit, label="Second bay", area="Assessment")
    foreign_unit = Unit.objects.create(department=ed.s.department, name="Separate unit")
    Space.objects.create(unit=foreign_unit, label="Other bay", area="Restricted area")
    Placement.objects.create(visit=visit, space=former_space, ended=timezone.now())
    Placement.objects.create(visit=visit, space=ed.space)
    path = BASE + f"units/{ed.unit.pk}/board/"
    client = api(ed.s.reception)

    def ids(**filters):
        return [row["id"] for row in ok(client.get(path, filters))["results"]]

    assert set(ids()) == {assigned, waiting}
    assert ids(nurse=ed.nurse.pk) == [assigned]
    assert ids(nurse=ed.nurse.pk, clinician=ed.s.physician.pk, space=ed.space.pk) == [
        assigned
    ]
    overdue = ok(client.get(path, {"overdue": "1"}))
    assert [row["id"] for row in overdue["results"]] == [assigned]
    assert parse_datetime(overdue["as_of"]) >= visit.reassess_at
    assert ids(nurse=ed.nurse.pk, area="Assessment", space=ed.space.pk) == [assigned]
    assert ids(area="Waiting") == []
    assert ids(nurse=ed.nurse.pk, space=former_space.pk) == []
    assert ids(nurse=ed.s.physician.pk) == []
    assert ids(area="Restricted area") == []
    areas_path = BASE + f"units/{ed.unit.pk}/areas/"
    assert ok(client.get(areas_path))["results"] == [
        {"id": "Assessment", "label": "Assessment"},
        {"id": "Waiting", "label": "Waiting"},
    ]
    assert api(ed.cleaner).get(areas_path).status_code == 403
    assert client.get(path, {"area": "x" * 81}).status_code == 400
    assert client.get(path, {"nurse": "invalid"}).status_code == 400
    assert (
        api(ed.s.foreign_reception).get(path, {"nurse": ed.nurse.pk}).status_code == 404
    )
    assert api(ed.cleaner).get(path, {"nurse": ed.nurse.pk}).status_code == 403


def test_ed_board_tracks_real_consultation_response(ed):
    from care.models import Doctor, User

    arrive(ed)
    visit = Visit.objects.get()
    recipient = User.objects.create_user(
        username="ed-training-consultant", role="doctor", location=ed.s.campus
    )
    profile = Doctor.objects.create(
        name="Training consultant",
        department=ed.s.department,
        location=ed.s.campus,
        user=recipient,
    )
    clinician = api(ed.s.physician)
    base = f"/api/v1/ehr/encounters/{visit.encounter_id}/orders/"
    draft = clinician.post(
        base,
        {
            "revision": 0,
            "request_key": str(uuid4()),
            "kind": "referral",
            "priority": "routine",
            "destination": "Synthetic consultation service",
            "request": "Review a synthetic encounter",
        },
        format="json",
    )
    assert draft.status_code == 201, draft.content
    path = BASE + f"units/{ed.unit.pk}/board/"

    def pending():
        return ok(clinician.get(path))["results"][0]["pending_consultation"]

    def metrics():
        path = BASE + f"units/{ed.unit.pk}/report/"
        return ok(api(ed.manager).get(path))["activity"]["consultations"]

    assert pending() is False
    assert metrics()["requests"] == 0
    order = draft.json()
    sent = clinician.post(
        base + f"{order['id']}/transition/",
        {
            "revision": order["revision"],
            "status": "requested",
            "reason": "Synthetic consultation",
            "recipient": profile.pk,
        },
        format="json",
    )
    assert sent.status_code == 201, sent.content
    assert pending() is True
    assert metrics() == {"requests": 1, "responses": 0, "mean_first_response_minutes": None}
    respond = f"/api/v1/ehr/referrals/{order['id']}/respond/"
    receiver = api(recipient)
    ok(receiver.post(respond, {"status": "accepted", "reason": "Synthetic"}, format="json"))
    assert pending() is True
    response_metrics = metrics()
    assert response_metrics["responses"] == 1
    assert response_metrics["mean_first_response_minutes"] >= 0
    ok(receiver.post(respond, {"status": "completed", "reason": "Synthetic"}, format="json"))
    assert pending() is False
    assert metrics() == response_metrics


def test_identity_review_reverse_and_relink(ed):
    a = arrive(ed)
    path = BASE + f"units/{ed.unit.pk}/board/"
    key = uuid4()
    a = ok(
        call(
            ed,
            ed.desk,
            "link-identity",
            a,
            key=key,
            patient=ed.s.patient.pk,
            detail="Synthetic check",
        )
    )
    assert ok(api(ed.desk).get(path))["results"][0]["verified_link"]
    event = Event.objects.get(pk=a["event"])
    assert (
        event.actor_role == "admissions"
        and event.request_key == key
        and event.effective_at
    )
    a = ok(call(ed, ed.desk, "review-link", a, detail="Duplicate identifier review"))
    assert ok(api(ed.manager).get(path))["results"][0]["identity_review"] == a["event"]
    assert call(ed, ed.desk, "reverse-link", a, event=a["event"]).status_code == 403
    a = ok(call(ed, ed.manager, "reverse-link", a, event=a["event"]))
    assert not ok(api(ed.desk).get(path))["results"][0]["verified_link"]
    ok(
        call(
            ed,
            ed.desk,
            "link-identity",
            a,
            patient=ed.s.patient.pk,
            detail="Synthetic re-verification",
        )
    )
    assert (
        IdentityLink.objects.count() == 2
        and IdentityLink.objects.filter(revoked_at=None).count() == 1
    )


def test_coverage_requires_recipient_and_revokes_outgoing_ed_access(ed):
    from care.models import User, Doctor

    incoming = User.objects.create_user(
        username="training-cover", location=ed.s.campus, role="doctor"
    )
    Doctor.objects.create(
        user=incoming,
        location=ed.s.campus,
        department=ed.s.department,
        name="Training cover",
    )
    Appointment.objects.create(
        user=incoming, unit=ed.unit, expires=timezone.now() + timedelta(hours=3)
    )
    a = arrive(ed)
    a = ok(
        call(
            ed,
            ed.s.physician,
            "offer-coverage",
            a,
            recipient=incoming.pk,
            detail="Shift ending",
        )
    )
    path = BASE + f"units/{ed.unit.pk}/visits/{a['visit']}/"
    assert api(incoming).get(path).status_code == 403
    assert (
        call(ed, ed.s.physician, "accept-coverage", a, event=a["event"]).status_code
        == 409
    )
    ok(call(ed, incoming, "accept-coverage", a, event=a["event"]))
    assert (
        api(incoming).get(path).status_code == 200
        and api(ed.s.physician).get(path).status_code == 403
    )


def test_space_inspection_and_history_pagination(ed):
    from ehr.models import Entry

    a = arrive(ed)
    v = Visit.objects.get()
    Entry.objects.bulk_create(
        [
            Entry(
                encounter=v.encounter,
                kind="vital",
                author=ed.nurse,
                fields={"value": i},
            )
            for i in range(36)
        ]
    )
    chart = ok(
        api(ed.nurse).get(
            BASE + f"units/{ed.unit.pk}/visits/{v.pk}/", {"history_page": 2}
        )
    )
    assert chart["history_pages"] == 2 and len(chart["clinical_entries"]) == 6
    ed.space.status = "turnover"
    ed.space.save()
    for actor, step, data in [
        (ed.manager, "assign-cleaning", {"cleaner": ed.cleaner.pk}),
        (ed.cleaner, "start-cleaning", {}),
        (ed.cleaner, "finish-cleaning", {}),
        (ed.manager, "inspect", {}),
        (ed.manager, "maintenance", {}),
        (ed.manager, "restore", {}),
    ]:
        ok(
            call(
                ed,
                actor,
                "space-workflow",
                space=ed.space.pk,
                step=step,
                reason="Training",
                **data,
            )
        )
    ed.space.refresh_from_db()
    assert ed.space.status == "turnover"


@pytest.mark.django_db(transaction=True)
def test_identity_link_races_with_procedure_documentation(ed):
    current = arrive(ed)
    patient_id = Visit.objects.get().patient_id
    barrier = Barrier(2)
    actions = [
        (
            ed.desk,
            "link-identity",
            {"patient": ed.s.patient.pk, "detail": "Fictional identity evidence"},
        ),
        (ed.s.physician, "procedure", {"detail": "Synthetic procedure note"}),
    ]

    def run(item):
        close_old_connections()
        try:
            actor, action, data = item
            barrier.wait(timeout=5)
            return call(ed, actor, action, current, **data).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        codes = list(pool.map(run, actions))
    assert sorted(codes) == [200, 409]
    loser = actions[codes.index(409)]
    visit = Visit.objects.get()
    ok(
        call(
            ed,
            loser[0],
            loser[1],
            {"visit": str(visit.pk), "revision": visit.revision},
            **loser[2],
        )
    )
    assert IdentityLink.objects.get().verified_patient_id == ed.s.patient.pk
    assert visit.encounter.entries.get(kind="note").encounter.patient_id == patient_id
