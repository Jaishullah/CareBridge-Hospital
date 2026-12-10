import uuid
from dataclasses import replace
from datetime import timedelta
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from care.models import Appointment, Medicine, Prescription, User
from ehr.models import ClinicalOrder, Entry, Encounter, MedicationReview, NursingAssignment
from ehr.laboratory import ReportHeader

pytestmark = pytest.mark.django_db


@pytest.fixture
def case(scenario, client_for):
    s = scenario
    s.first.start = timezone.now() - timedelta(hours=2)
    s.first.end = s.first.start + timedelta(minutes=30)
    s.first.save()
    appt = Appointment.objects.create(patient=s.patient, slot=s.first, status="Confirmed", phone="000")
    url = f"/api/v1/ehr/appointments/{appt.pk}/"
    doctor = client_for(s.physician)
    assert doctor.post(url + "start/", {}, format="json").status_code == 201
    return url, doctor, client_for(s.patient), appt


def send(client, url, **data):
    return client.post(url, data, format="json")


def test_order_retry_and_disclosure(case, scenario, client_for, monkeypatch):
    url, doc, patient, appt = case
    body = dict(
        revision=0,
        request_key=str(uuid.uuid4()),
        kind="laboratory",
        priority="routine",
        destination="Synthetic lab",
        request="Synthetic request",
    )
    order = send(doc, url + "orders/", **body)
    assert order.status_code == 201
    assert send(doc, url + "orders/", **body).status_code == 200
    assert send(doc, url + "orders/", **dict(body, destination="different")).status_code == 409
    assert send(patient, url + "orders/", **body).status_code == 403
    path = url + f"orders/{order.json()['id']}/transition/"
    assert send(doc, path, revision=1, status="requested", reason="Reviewed").status_code == 201
    obj = ClinicalOrder.objects.get()
    header = ReportHeader(obj.pk, obj.encounter_id, appt.patient_id, scenario.campus.pk, "final", True, 1)
    for headers, expected in [
        ([header], [{"version": 1, "status": "final"}]),
        ([replace(header, patient_id=scenario.other.pk)], []),
        ([header, replace(header, version=2, status="retracted")], []),
        ([replace(header, released=False)], []),
    ]:
        monkeypatch.setattr("ehr.laboratory.authorized_headers", lambda order, actor: headers)
        assert doc.get(url).json()["visit"]["orders"][0]["reports"] == expected
    assert patient.get(url).json()["visit"] is None
    assert client_for(scenario.other).get(url).status_code == 404
    assert (
        send(doc, path, revision=2, status="cancelled", reason="Synthetic cancellation").status_code == 201
    )
    assert send(doc, path, revision=3, status="requested", reason="Retry").status_code == 409
    assert list(obj.events.order_by("pk").values_list("status", flat=True)) == [
        "draft",
        "requested",
        "cancelled",
    ]


def test_medication_review_detects_changed_pharmacy(case, scenario):
    url, doc, patient, appt = case
    token = doc.get(url).json()["medication_snapshot"]
    item = Medicine.objects.create(code="ZZ", name="Synthetic item", unit="unit")
    rx = Prescription.objects.create(
        appointment=appt,
        medicine=item,
        location=scenario.campus,
        prescriber=scenario.physician,
        quantity=2,
        directions="Fixture",
    )
    body = dict(revision=0, outcome="discrepancy", explanation="Synthetic discrepancy", snapshot=token)
    assert send(doc, url + "medication-reviews/", **body).status_code == 409
    body["snapshot"] = doc.get(url).json()["medication_snapshot"]
    assert send(doc, url + "medication-reviews/", **body).status_code == 201
    assert MedicationReview.objects.get().reviewed_orders[0]["id"] == rx.pk
    rx.refresh_from_db()
    assert rx.quantity == 2 and rx.dispensed_quantity == 0


def test_document_access_and_revisions(case, scenario, client_for):
    url, doc, patient, _ = case
    base = dict(revision=0, title="Training", visibility="release with signed visit")
    bad = SimpleUploadedFile("demo.txt", b"\xff\x00", content_type="text/plain")
    assert doc.post(url + "documents/", dict(base, file=bad), format="multipart").status_code == 400
    good = SimpleUploadedFile("demo.txt", b"Synthetic note", content_type="text/plain")
    first = doc.post(url + "documents/", dict(base, file=good), format="multipart")
    assert first.status_code == 201, first.data
    key = first.json()["id"]
    download = url + f"documents/{key}/download/"
    assert patient.get(download).status_code == 404
    assert doc.get(download).content == b"Synthetic note"
    second = send(
        doc,
        url + "documents/",
        revision=1,
        previous=key,
        reason="Internal clarification",
        title="Staff detail",
        body="Synthetic detail",
        visibility="clinician",
    )
    assert second.status_code == 201
    assert (
        send(
            doc, url + "entries/", revision=2, kind="note", fields={"subject": "test", "detail": "fixture"}
        ).status_code
        == 200
    )
    assert send(doc, url + "sign/", revision=3).status_code == 200
    assert patient.get(download).content == b"Synthetic note"
    assert patient.get(url + f"documents/{second.json()['id']}/download/").status_code == 404
    assert client_for(scenario.other).get(download).status_code == 404
    assert len(patient.get(url).json()["visit"]["documents"]) == 1


@pytest.mark.parametrize("closure", ["revoke", "expire", "sign", "change_campus"])
def test_nursing_assignment_scope(case, scenario, client_for, closure):
    url, doc, _, _ = case
    nurse = User.objects.create_user("staff-nurse", role="nurse", location=scenario.campus)
    client = client_for(nurse)
    assigned = send(doc, url + "nursing/", nurse=nurse.pk, hours=1, revision=0)
    assert assigned.status_code == 201
    a = NursingAssignment.objects.get()
    path = f"/api/v1/ehr/nursing/{a.pk}/record/"
    assert client.get(url).status_code == 403
    assert len(client.get("/api/v1/ehr/nursing/").json()["results"]) == 1
    body = dict(
        revision=1, kind="nursing_note", fields={"subject": "Shift note", "detail": "Fictional observation"}
    )
    assert send(client, path, **body).status_code == 201
    assert Entry.objects.get().author == nurse
    assert send(client, path, **dict(body, revision=2, kind="diagnosis")).status_code == 400
    if closure == "revoke":
        assert send(doc, url + f"nursing/{a.pk}/revoke/", revision=2).status_code == 201
    elif closure == "expire":
        a.expires = timezone.now() - timedelta(seconds=1)
        a.save()
    elif closure == "sign":
        send(doc, url + "entries/", revision=2, kind="note", fields={"subject": "A", "detail": "B"})
        assert send(doc, url + "sign/", revision=3).status_code == 200
    else:
        nurse.location = scenario.second
        nurse.save()
    assert send(client, path, **dict(body, revision=2)).status_code == 404
    assert client.get("/api/v1/ehr/nursing/").json()["results"] == []


def test_paginated_timeline_hides_drafts(case, scenario):
    url, doc, patient, _ = case
    v = Encounter.objects.get()
    Entry.objects.bulk_create(
        [
            Entry(
                encounter=v,
                author=scenario.physician,
                kind="problem",
                fields={"condition": "Synthetic problem", "status": "active"},
            )
            for _ in range(24)
        ]
    )
    assert send(patient, url + "timeline/", q="Synthetic").json()["count"] == 0
    result = send(doc, url + "timeline/", kind="problem", q="Synthetic").json()
    assert result["count"] == 24 and len(result["results"]) == 20
    assert len(send(doc, url + "timeline/?page=2", kind="problem").json()["results"]) == 4


def test_unscheduled_visit_without_booking(scenario, client_for):
    patient = client_for(scenario.patient)
    doctor = client_for(scenario.physician)
    base = "/api/v1/ehr/intake/"
    payload = {
        "doctor": scenario.doctor.pk,
        "reason": "Synthetic follow-up",
        "request_key": str(uuid.uuid4()),
    }
    result = send(patient, base, **payload)
    assert result.status_code == 201
    assert send(patient, base, **payload).status_code == 200
    path = base + str(result.json()["id"]) + "/decision/"
    assert send(patient, path, decision="accept").status_code == 403
    accepted = send(doctor, path, decision="accept")
    assert accepted.status_code == 200
    url = "/api/v1/ehr/encounters/" + accepted.json()["encounter"] + "/"
    assert Appointment.objects.count() == 0
    assert patient.get(url).status_code == 404
    assert doctor.get(url).json()["appointment"] is None
    assert (
        send(
            doctor,
            url + "entries/",
            revision=0,
            kind="note",
            fields={"subject": "visit", "detail": "fixture"},
        ).status_code
        == 200
    )
    assert send(doctor, url + "sign/", revision=1).status_code == 200
    assert patient.get(url).json()["visit"]["signed"]
    assert client_for(scenario.other).get(url).status_code == 404
    assert send(patient, url + "consent/", revision=2, granted=True).status_code == 200
    assert send(patient, url + "export/").status_code == 200


def test_paired_observation_export_and_denied_read_audit(case, scenario, client_for):
    from care.models import AuditEvent

    url, doc, patient, _ = case
    time = (timezone.now() - timedelta(minutes=10)).isoformat()
    fields = {"systolic": "110", "diastolic": "70", "observed_at": time}
    assert send(doc, url + "entries/", kind="blood_pressure", revision=0, fields=fields).status_code == 200
    assert (
        send(
            doc,
            url + "entries/",
            kind="note",
            revision=1,
            fields={"subject": "Test", "detail": "Synthetic"},
        ).status_code
        == 200
    )
    assert send(doc, url + "sign/", revision=2).status_code == 200
    assert send(patient, url + "consent/", revision=3, granted=True).status_code == 200
    bundle = send(patient, url + "export/").json()
    obs = next(i["resource"] for i in bundle["entry"] if i["resource"]["resourceType"] == "Observation")
    assert [c["valueQuantity"]["value"] for c in obs["component"]] == [110, 70]
    from django.utils.dateparse import parse_datetime

    assert parse_datetime(obs["effectiveDateTime"]) == parse_datetime(time)
    assert client_for(scenario.other).get(url).status_code == 404
    assert AuditEvent.objects.filter(actor=scenario.other, action="ehr.access.denied").exists()


def test_recipient_receives_minimal_handover(case, scenario, client_for):
    from care.models import Doctor

    url, doctor, _, _ = case
    recipient = User.objects.create_user("receiver", role="doctor", location=scenario.campus)
    profile = Doctor.objects.create(
        user=recipient,
        name="Synthetic receiver",
        department=scenario.doctor.department,
        location=scenario.campus,
    )
    receiving = client_for(recipient)
    order = send(
        doctor,
        url + "orders/",
        revision=0,
        request_key=str(uuid.uuid4()),
        kind="referral",
        priority="routine",
        destination="Synthetic service",
        request="Synthetic handover",
    ).json()["id"]
    assert receiving.get("/api/v1/ehr/referrals/").json()["count"] == 0
    sent = send(
        doctor,
        url + f"orders/{order}/transition/",
        revision=1,
        status="requested",
        reason="Review",
        recipient=profile.pk,
    )
    assert sent.status_code == 201
    row = receiving.get("/api/v1/ehr/referrals/").json()["results"][0]
    assert row["id"] == order and "entries" not in row
    assert receiving.get(url).status_code == 404
    path = f"/api/v1/ehr/referrals/{order}/respond/"
    assert send(receiving, path, status="completed", reason="Early").status_code == 409
    assert send(receiving, path, status="accepted", reason="Synthetic acknowledgement").status_code == 200
    assert send(receiving, path, status="completed", reason="Synthetic follow-up").status_code == 200
    assert doctor.get(url).json()["visit"]["orders"][0]["status"] == "completed"


def test_withdrawal_preserves_source_excludes_active_projection(case):
    url, doctor, _, _ = case
    send(
        doctor,
        url + "entries/",
        revision=0,
        kind="problem",
        fields={"condition": "Training problem", "status": "active"},
    )
    e = Entry.objects.get()
    result = send(doctor, url + f"entries/{e.pk}/withdraw/", revision=1, reason="Wrong synthetic entry")
    assert result.status_code == 201
    chart = doctor.get(url).json()
    assert chart["findings"] == []
    assert chart["visit"]["entries"][0]["fields"]["condition"] == "Training problem"
    assert chart["visit"]["entries"][0]["withdrawal__reason"] == "Wrong synthetic entry"
    assert send(doctor, url + f"entries/{e.pk}/withdraw/", revision=2, reason="Repeat").status_code == 404
