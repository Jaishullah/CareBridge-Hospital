from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import connections
from django.utils import timezone
from rest_framework.test import APIClient

from care.models import Appointment, AuditEvent, Medicine, Prescription
from ehr.models import Entry, Encounter, ExportDecision
from .fhir_schema import assert_r4_schema

pytestmark = pytest.mark.django_db


@pytest.fixture
def visit(scenario):
    slot = scenario.first
    slot.start = timezone.now() - timedelta(hours=2)
    slot.end = slot.start + timedelta(minutes=45)
    slot.save()
    appt = Appointment.objects.create(patient=scenario.patient, slot=slot, status="Confirmed", phone="000")
    return appt, f"/api/v1/ehr/appointments/{appt.pk}/"


def post(client, path, **data):
    return client.post(path, data, format="json")


def test_chart_lifecycle(scenario, visit, client_for):
    appt, url = visit
    doctor = client_for(scenario.physician)
    patient = client_for(scenario.patient)
    assert post(doctor, url+"start/").status_code == 201
    assert post(doctor, url+"start/").status_code == 200
    assert post(doctor, url+"sign/", revision=0).status_code == 409
    assert patient.get(url).json()["visit"] is None
    kinds = {
        "history": {"category":"surgical", "subject":"Synthetic history", "detail":"Fixture only"},
        "allergy": {"substance":"Demo substance","reaction":"Synthetic reaction","status":"active"},
        "diagnosis": {"condition":"Demo condition","status":"provisional"},
        "vital": {"measurement":"temperature","value":"36.70"},
        "note": {"subject":"Fictional visit","detail":"Synthetic narrative"},
        "plan": {"goal":"Demo goal","action":"Demo action","follow_up":"Demo follow-up"},
        "medication_history": {"medicine":"Demo item","source":"patient","status":"unknown"},
    }
    for revision, (kind, fields) in enumerate(kinds.items()):
        assert post(doctor,url+"entries/",revision=revision,kind=kind,fields=fields).status_code == 200
    assert post(doctor,url+"sign/",revision=0).status_code == 409
    assert post(doctor,url+"sign/",revision=7).status_code == 200
    assert len(patient.get(url).json()["visit"]["entries"]) == 7
    assert post(patient,url+"entries/",revision=8,kind="note",fields=kinds["note"]).status_code == 403
    assert post(doctor,url+"entries/",revision=8,kind="note",fields=kinds["note"]).status_code == 409
    assert post(doctor,url+"entries/",revision=8,kind="addendum",fields=kinds["note"]).status_code == 200
    initial=Entry.objects.get(kind="vital")
    assert post(doctor,url+"entries/",revision=9,kind="vital",fields={"measurement":"temperature","value":"36.6"},
                corrects=initial.pk,reason="Synthetic correction").status_code == 200
    initial.refresh_from_db()
    assert initial.fields["value"] == "36.70"
    assert post(doctor,url+"export/").status_code == 403
    assert post(doctor,url+"consent/",revision=10,granted=True).status_code == 403
    assert post(patient,url+"consent/",revision=10,granted=True).status_code == 200
    response = post(doctor,url+"export/")
    assert response["Content-Type"] == "application/fhir+json"
    payload = response.json()
    assert_r4_schema(payload)
    resources = {item["resource"]["resourceType"]:item["resource"] for item in payload["entry"]}
    assert len(payload["entry"]) == 6
    assert resources["Observation"]["valueQuantity"]["value"] == 36.6
    assert resources["Observation"]["subject"]["reference"] == "urn:uuid:"+resources["Patient"]["id"]
    assert post(patient,url+"consent/",revision=11,granted=False).status_code == 200
    assert post(patient,url+"export/").status_code == 403
    assert list(ExportDecision.objects.order_by("pk").values_list("granted",flat=True)) == [True,False]
    assert AuditEvent.objects.filter(action="ehr.export",actor=scenario.physician,location=scenario.campus).count()==1


@pytest.mark.parametrize("role", ["receptionist","admin","system_admin","pharmacist","pharmacy_tech","pharmacy_manager","auditor"])
def test_other_roles_have_no_chart_access(scenario, visit, client_for, role):
    _, url=visit
    scenario.reception.role=role
    scenario.reception.save()
    client=client_for(scenario.reception)
    for result in (client.get(url), post(client,url+"start/"), post(client,url+"export/")):
        assert result.status_code == 403


def test_wrong_patient_doctor_campus_and_future(scenario, visit, client_for):
    appt,url=visit
    assert client_for().get(url).status_code == 403
    assert client_for(scenario.other).get(url).status_code == 404
    doctor=client_for(scenario.physician)
    future=Appointment.objects.create(patient=scenario.patient, slot=scenario.second_slot,status="Confirmed",phone="000")
    assert post(doctor,f"/api/v1/ehr/appointments/{future.pk}/start/").status_code == 409
    scenario.physician.location=scenario.second
    scenario.physician.save()
    assert doctor.get(url).status_code == 404
    scenario.reception.role="doctor"
    scenario.reception.save()
    assert client_for(scenario.reception).get(url).status_code == 404


def test_validation_and_appointment_integrity(scenario, visit, client_for):
    appt,url=visit
    doctor=client_for(scenario.physician)
    post(doctor,url+"start/")
    for fields in ({"measurement":"oxygen_saturation","value":101},{"measurement":"temperature","value":"NaN"},
                   {"measurement":"height","value":12,"patient":333}):
        assert post(doctor,url+"entries/",revision=0,kind="vital",fields=fields).status_code == 400
    assert Encounter.objects.get().revision == 0
    assert post(client_for(scenario.reception),f"/api/v1/appointments/{appt.pk}/change/",slot=scenario.second_slot.pk).status_code == 409
    assert post(doctor,f"/api/v1/appointments/{appt.pk}/change/",status="Completed").status_code == 200


def test_prescription_history_is_scoped_and_read_only(scenario,visit,client_for):
    appt,url=visit
    med=Medicine.objects.create(code="SYN",name="Synthetic item",unit="each")
    args=dict(location=scenario.campus,medicine=med,quantity=2,directions="Synthetic directions",prescriber=scenario.physician)
    Prescription.objects.create(appointment=appt,**args)
    other=Appointment.objects.create(patient=scenario.other,slot=scenario.second_slot,phone="000")
    Prescription.objects.create(appointment=other,**args)
    for user in (scenario.physician,scenario.patient):
        records=client_for(user).get(url).json()["prescriptions"]
        assert len(records)==1 and records[0]["medicine__name"]=="Synthetic item"
    assert Prescription.objects.count()==2


@pytest.mark.django_db(transaction=True)
def test_simultaneous_edits_keep_one_revision(scenario,visit,client_for):
    _,url=visit
    post(client_for(scenario.physician),url+"start/")
    barrier=Barrier(2)
    def submit():
        try:
            client=client_for(scenario.physician)
            barrier.wait(timeout=5)
            return post(client,url+"entries/",revision=0,kind="note",fields={"subject":"Demo","detail":"Test"}).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: submit(),range(2))) == [200,409]
    assert Entry.objects.count()==1


def test_longitudinal_release_and_corrections(scenario,visit,client_for):
    original,url=visit
    doctor=client_for(scenario.physician)
    patient=client_for(scenario.patient)
    post(doctor,url+"start/")
    post(doctor,url+"entries/",revision=0,kind="allergy",
         fields={"substance":"Synthetic material","reaction":"Fixture","status":"active"})
    prior=Entry.objects.get()
    post(doctor,url+"entries/",revision=1,kind="note",fields={"subject":"Release","detail":"Synthetic note"})
    next_booking=Appointment.objects.create(patient=scenario.patient,slot=scenario.second_slot,status="Confirmed",phone="000")
    next_url=f"/api/v1/ehr/appointments/{next_booking.pk}/"
    assert patient.get(next_url).json()["findings"] == []
    assert patient.get(next_url).json()["previous"] == []
    post(doctor,url+"sign/",revision=2)
    assert patient.get(next_url).json()["previous"][0]["appointment_id"] == original.pk
    result=post(doctor,url+"entries/",revision=3,kind="allergy",corrects=prior.pk,reason="Updated synthetic record",
                fields={"substance":"Synthetic material","reaction":"Fixture","status":"refuted"})
    assert result.status_code == 200
    findings=patient.get(next_url).json()["findings"]
    assert len(findings)==1 and findings[0]["fields"]["status"]=="refuted"


def test_logout_and_csrf_protect_chart(scenario,visit):
    _,url=visit
    client=APIClient(enforce_csrf_checks=True)
    client.force_login(scenario.patient)
    assert client.get(url).status_code==200
    assert "no-store" in client.get(url)["Cache-Control"]
    assert client.post(url+"consent/",{"revision":0,"granted":True},format="json").status_code==403
    client.logout()
    assert client.get(url).status_code==403
