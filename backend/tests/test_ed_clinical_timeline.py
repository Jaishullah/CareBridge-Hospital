from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone

from care.models import AuditEvent, Department, Hospital, HospitalLocation
from emergency.models import Event, SafeguardingRecord, Unit, Visit
from .test_emergency import BASE, api, arrive, call, ed, ip, ok


pytestmark = pytest.mark.django_db


def visit_url(ed, state, section):
    return BASE + f"units/{ed.unit.pk}/visits/{state['visit']}/{section}/"


def test_resuscitation_timeline_preserves_occurrence_time_ownership_and_history(ed):
    initial = arrive(ed)
    actor = ed.s.physician
    occurred = timezone.now()
    fields = dict(observed_at=occurred, detail="Synthetic episode start.")
    before_start = call(ed, actor, "resuscitation-event", initial, kind="observation", **fields)
    assert before_start.status_code == 409
    assert call(ed, ed.manager, "resuscitation-start", initial, **fields).status_code == 403
    assert call(ed, actor, "resuscitation-start", initial, **(fields | {
        "observed_at": occurred.replace(tzinfo=None).isoformat(),
    })).status_code == 400
    key = uuid4()
    started = ok(call(ed, actor, "resuscitation-start", initial, key=key, **fields))
    assert ok(call(ed, actor, "resuscitation-start", initial, key=key, **fields)) == started
    assert call(ed, actor, "resuscitation-start", started, **fields).status_code == 409
    observed = timezone.now()
    event = ok(call(ed, ed.nurse, "resuscitation-event", started,
                    observed_at=observed, kind="observation", detail="Synthetic second event."))
    assert call(ed, actor, "resuscitation-end", event, **fields).status_code == 400
    closed = ok(call(ed, actor, "resuscitation-end", event, observed_at=timezone.now(),
                     detail="Synthetic episode end."))
    assert call(ed, actor, "resuscitation-event", closed, kind="observation", **fields).status_code == 409
    addendum = ok(call(ed, actor, "resuscitation-addendum", closed,
                       original_event=event["event"], detail="Synthetic clarification."))
    url = visit_url(ed, closed, "resuscitation")
    result = ok(api(actor).get(url))
    assert not result["open"]
    assert [row["id"] for row in result["results"]] == [
        addendum["event"], closed["event"], event["event"], started["event"],
    ]
    original = Event.objects.get(pk=event["event"])
    assert original.effective_at == observed and original.actor_id == ed.nurse.pk
    assert original.fields["episode"] == started["event"]
    assert result["results"][0]["fields"]["original_event"] == original.pk
    assert api(ed.manager).get(url).status_code == 403
    assert AuditEvent.objects.filter(actor=actor, action="ed.resuscitation.read").exists()


def test_safeguarding_needs_explicit_access_and_never_enters_general_history(ed, settings):
    state = arrive(ed)
    owner = ed.s.physician
    url = visit_url(ed, state, "safeguarding")
    fields = dict(category="safeguarding", detail="Synthetic restricted detail.")
    assert api(owner).get(url).status_code == 403
    assert call(ed, owner, "record-safeguarding", state, **fields).status_code == 403
    settings.ED_SAFEGUARDING_USERS = {str(ed.s.campus.pk): [owner.pk, ed.manager.pk]}
    key = uuid4()
    original = ok(call(ed, owner, "record-safeguarding", state, key=key, **fields))
    assert ok(call(ed, owner, "record-safeguarding", state, key=key, **fields)) == original
    added = ok(call(ed, owner, "record-safeguarding", state,
                    category=fields["category"], detail="Synthetic addendum.",
                    original_record=original["safeguarding_record"]))
    records = ok(api(owner).get(url))["results"]
    assert [row["id"] for row in records] == [added["safeguarding_record"], original["safeguarding_record"]]
    assert records[0]["amends_id"] == records[1]["id"]
    assert SafeguardingRecord.objects.count() == 2
    assert api(ed.manager).get(url).status_code == 403
    assert api(ed.nurse).get(url).status_code == 403
    assert not Event.objects.filter(action="record-safeguarding").exists()
    regular = api(ed.nurse).get(BASE + f"units/{ed.unit.pk}/visits/{state['visit']}/")
    assert regular.status_code == 200 and b"Synthetic restricted detail" not in regular.content
    assert "safeguarding_available" not in regular.json()
    settings.ED_SAFEGUARDING_USERS = {}
    assert call(ed, owner, "record-safeguarding", state, key=key, **fields).status_code == 403
    assert AuditEvent.objects.filter(actor=owner, action="ed.safeguarding.read").exists()


def test_campus_comparison_requires_permission_and_suppresses_small_cohorts(ed, settings):
    first = arrive(ed)
    current = Visit.objects.get(pk=first["visit"])
    assert ed.s.second.hospital_id == ed.s.campus.hospital_id
    secondary = Unit.objects.create(
        department=Department.objects.create(name="Synthetic ED secondary", location=ed.s.second),
        name="Emergency",
    )
    foreign_hospital = Hospital.objects.create(name="Synthetic unrelated hospital")
    foreign_campus = HospitalLocation.objects.create(hospital=foreign_hospital, name="Synthetic unrelated campus")
    foreign = Unit.objects.create(
        department=Department.objects.create(name="Synthetic unrelated ED", location=foreign_campus),
        name="Emergency",
    )
    last_month = timezone.now().replace(day=1) - timedelta(days=1)
    Visit.objects.bulk_create([
        Visit(patient=current.patient, unit=unit, source="walk-in", arrived=last_month)
        for unit, count in [(ed.unit, 5), (secondary, 4), (foreign, 6)] for _ in range(count)
    ])
    url = BASE + f"units/{ed.unit.pk}/campus-comparison/"
    settings.ED_COMPARISON_CAMPUSES = {}
    assert api(ed.manager).get(url).status_code == 403
    settings.ED_COMPARISON_CAMPUSES = {
        str(ed.manager.pk): [ed.s.second.pk, foreign_campus.pk],
        str(ed.s.physician.pk): [ed.s.second.pk],
    }
    assert api(ed.s.physician).get(url).status_code == 403
    report = ok(api(ed.manager).get(url))
    rows = {row["campus"]: row for row in report["results"]}
    assert set(rows) == {ed.s.campus.name, ed.s.second.name}
    assert rows[ed.s.campus.name]["arrivals"] == 5
    assert rows[ed.s.second.name]["arrivals"] is None
    assert "patient" not in report
    assert AuditEvent.objects.filter(actor=ed.manager, action="ed.campus-comparison.read").exists()


def test_named_campus_transfer_records_receipt_and_preserves_source_followup(ed, settings):
    from care.models import Doctor, User
    from emergency.models import Appointment, CampusTransfer, Placement

    patient = ed.s.patient
    patient.location = ed.s.campus
    patient.first_name = "Fictional"
    patient.last_name = "Transfer"
    patient.save(update_fields=["location", "first_name", "last_name"])
    physician = ed.s.physician
    state = ok(call(ed, ed.s.reception, "arrive", mode="identified", patient=patient.pk,
                    source="walk-in", doctor=physician.pk, nurse=ed.nurse.pk))
    state = ok(call(ed, ed.nurse, "move", state, space=ed.space.pk))
    state = ok(call(ed, physician, "decide", state, outcome="external-transfer", detail="Synthetic transfer decision."))
    other = Department.objects.create(name="Synthetic receiving ED department", location=ed.s.second)
    unit = Unit.objects.create(department=other, name="Receiving ED")
    receiver = User.objects.create_user(username="receiving-doctor", role="doctor", location=ed.s.second)
    Doctor.objects.create(user=receiver, name="Synthetic receiving doctor", location=ed.s.second, department=other)
    duty = Appointment.objects.create(user=receiver, unit=unit, expires=timezone.now() + timedelta(hours=2))
    fields = dict(receiving_duty=duty.pk, detail="Synthetic handover with documented outstanding work.")
    assert call(ed, physician, "offer-campus-transfer", state, **fields).status_code == 404
    routes = {str(ed.unit.pk): [unit.pk]}
    settings.ED_CAMPUS_TRANSFER_ROUTES = routes
    options = ok(api(physician).get(BASE + f"units/{ed.unit.pk}/campus-transfer-options/"))
    assert [row["id"] for row in options["results"]] == [duty.pk]
    offered = ok(call(ed, physician, "offer-campus-transfer", state, **fields))
    assert call(ed, physician, "depart", state, detail="Synthetic attempt.").status_code == 409
    transfer = offered["transfer"]
    incoming = BASE + f"units/{unit.pk}/campus-transfers/"
    assert ok(api(receiver).get(incoming))["results"][0]["summary"] == fields["detail"]
    assert api(ed.s.foreign_reception).get(incoming).status_code == 404

    def receive_command(action, key=None, **data):
        return api(receiver).post(BASE + f"actions/{action}/", dict(
            unit=unit.pk, transfer=transfer, request_key=str(key or uuid4()), **data,
        ), format="json")

    assert receive_command("receive-campus-transfer", patient_reference=f"CB-{patient.pk:08d}",
                           patient_name=patient.get_full_name(), source_departed_at=timezone.now()).status_code == 409
    settings.ED_CAMPUS_TRANSFER_ROUTES = {}
    assert receive_command("accept-campus-transfer").status_code == 403
    settings.ED_CAMPUS_TRANSFER_ROUTES = routes
    assert receive_command("accept-campus-transfer").status_code == 200
    source = Visit.objects.get(pk=state["visit"])
    assert source.departed is None and Placement.objects.filter(visit=source, ended=None).exists()
    departed = timezone.now()
    identity = dict(patient_reference=f"CB-{patient.pk:08d}", patient_name=patient.get_full_name(),
                    source_departed_at=departed)
    assert receive_command("receive-campus-transfer", **(identity | {"patient_name": "Unrelated name"})).status_code == 400
    key = uuid4()
    received = ok(receive_command("receive-campus-transfer", key=key, **identity))
    assert ok(receive_command("receive-campus-transfer", key=key, **identity)) == received
    source.refresh_from_db()
    destination = Visit.objects.get(pk=received["visit"])
    saved = CampusTransfer.objects.get(pk=transfer)
    assert source.departed == departed and source.departed <= destination.arrived
    assert saved.received_visit == destination and saved.state == "received"
    assert source.encounter.campus == ed.s.campus and destination.encounter.campus == ed.s.second
    assert destination.patient == source.patient and destination.encounter.doctor.user_id == receiver.pk
    assert Placement.objects.filter(visit=source, ended__isnull=False).exists()
    source.nursing_assignment.refresh_from_db()
    assert source.nursing_assignment.revoked is not None
    assert ok(api(physician).get(BASE + f"units/{ed.unit.pk}/result-followups/"))["results"][0]["id"] == str(source.pk)
    result = ok(api(receiver).get(BASE + f"units/{unit.pk}/visits/{destination.pk}/"))
    assert result["received_campus_handover"] == fields["detail"]
    assert api(receiver).get(BASE + f"units/{ed.unit.pk}/visits/{source.pk}/").status_code == 404
