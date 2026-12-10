import secrets

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.test import APIClient

from care.models import Appointment, AppointmentStatusHistory, AuditEvent, Department, User

pytestmark = pytest.mark.django_db
API = "/api/v1/"


def book(client, slot):
    return client.post(API + "appointments/", {"slot": slot.pk, "phone": "+15550100000"}, format="json")


def change(client, pk, **fields):
    return client.post(f"{API}appointments/{pk}/change/", fields, format="json")


def test_public_directory(scenario, client_for):
    client = client_for()
    page = client.get(API + "departments/").json()
    assert any(row["id"] == scenario.department.pk for row in page["results"])
    matches = client.get(API + "doctors/", {"search": "Beacon", "department": scenario.department.pk}).json()
    assert matches["count"] == 1
    assert matches["results"][0]["location_name"] == scenario.campus.name
    none = client.get(API + "doctors/", {"search": "no-such-clinician"}).json()
    assert none["results"] == []
    date = timezone.localdate(scenario.first.start).isoformat()
    slots = client.get(API + "slots/", {"doctor": scenario.doctor.pk, "date": date}).json()
    assert scenario.first.pk in [row["id"] for row in slots["results"]]


def test_patient_booking_and_reception_confirmation(scenario, client_for):
    patient = client_for(scenario.patient)
    created = book(patient, scenario.first)
    assert created.status_code == 201, created.data
    item = created.json()
    assert item["reference"] and item["status"] == "Requested"
    assert book(client_for(scenario.other), scenario.first).status_code == 409
    assert change(client_for(scenario.reception), item["id"], status="Confirmed").status_code == 200
    assert patient.get(API + "appointments/").json()["results"][0]["status"] == "Confirmed"
    assert client_for(scenario.physician).get(API + "appointments/").json()["results"][0]["id"] == item["id"]
    assert AppointmentStatusHistory.objects.filter(appointment_id=item["id"]).count() >= 2
    assert AuditEvent.objects.filter(actor=scenario.reception).exists()


def test_guest_and_foreign_patient_cannot_read_or_change(scenario, client_for):
    item = book(client_for(scenario.patient), scenario.first).json()
    assert client_for().get(API + "appointments/").status_code in (401, 403)
    for outsider in (scenario.other, scenario.foreign_reception):
        c = client_for(outsider)
        assert c.get(API + "appointments/").json()["results"] == []
        assert c.get(f"{API}appointments/{item['id']}/").status_code == 404
        assert change(c, item["id"], status="Cancelled").status_code == 404
    assert Appointment.objects.get(pk=item["id"]).status == "Requested"


def test_only_treating_doctor_can_view_schedule(scenario, client_for):
    user = User.objects.create_user(username="unassigned-doctor", role="doctor")
    item = book(client_for(scenario.patient), scenario.first).json()
    assert client_for(user).get(API + "appointments/").json()["results"] == []
    assert client_for(scenario.physician).get(API + "appointments/").json()["results"][0]["id"] == item["id"]


def test_reschedule_cancel_and_release_slot(scenario, client_for):
    patient = client_for(scenario.patient)
    pk = book(patient, scenario.first).json()["id"]
    response = change(patient, pk, slot=scenario.second_slot.pk)
    assert response.status_code == 200, response.data
    assert Appointment.objects.get(pk=pk).slot_id == scenario.second_slot.pk
    two = book(client_for(scenario.other), scenario.first)
    assert two.status_code == 201, two.data
    assert change(patient, pk, slot=scenario.first.pk).status_code == 409
    assert Appointment.objects.get(pk=pk).slot_id == scenario.second_slot.pk
    assert change(patient, pk, status="Cancelled").status_code == 200
    assert book(client_for(scenario.other), scenario.second_slot).status_code == 201


def test_postgres_constraint_against_independent_writes(scenario):
    Appointment.objects.create(patient=scenario.patient, slot=scenario.first, phone="000")
    with pytest.raises(IntegrityError), transaction.atomic():
        Appointment.objects.create(patient=scenario.other, slot=scenario.first, phone="000")


def test_patient_cannot_assign_role_or_administer_departments(scenario, client_for):
    client = client_for(scenario.patient)
    assert client.get(API + "admin/stats/").status_code == 403
    assert client.post(API + "departments/", {
        "name": "Unapproved department", "group": "Services", "location": scenario.campus.pk,
    }, format="json").status_code in (403, 405)
    assert not Department.objects.filter(name="Unapproved department").exists()


def test_session_registration_login_logout_and_csrf():
    client = APIClient(enforce_csrf_checks=True)
    password = secrets.token_urlsafe(20)
    registration = {"username": "portal-patient", "email": "test@example.invalid", "password": password,
                    "first_name": "Demo", "last_name": "Patient"}
    assert client.post(API + "auth/register/", registration, format="json").status_code == 403
    def csrf():
        result = client.get(API + "auth/me/")
        assert result.status_code == 200
        return result.json()["csrfToken"]
    register = client.post(API + "auth/register/", registration, format="json", HTTP_X_CSRFTOKEN=csrf())
    assert register.status_code in (200, 201), register.data
    assert client.get(API + "auth/me/").json()["user"]["role"] == "patient"
    assert client.post(API + "auth/logout/", {}, format="json", HTTP_X_CSRFTOKEN=csrf()).status_code in (200, 204)
    assert client.get(API + "auth/me/").json()["user"] is None
    sign_in = client.post(API + "auth/login/", {"username": registration["username"], "password": password},
                          format="json", HTTP_X_CSRFTOKEN=csrf())
    assert sign_in.status_code == 200, sign_in.data
    assert sign_in.json()["user"]["username"] == registration["username"]


def test_lost_booking_acknowledgement(scenario, client_for):
    from uuid import uuid4
    from care.models import Notification
    user = client_for(scenario.patient)
    payload = {"slot":scenario.first.pk,"phone":"5550100","request_key":str(uuid4())}
    url = API+"appointments/"
    first = user.post(url,payload,format="json")
    assert first.status_code == 201
    assert user.post(url,payload,format="json").data["reference"] == first.data["reference"]
    assert user.post(url,{**payload,"slot":scenario.second_slot.pk},format="json").status_code == 409
    assert Appointment.objects.count() == AppointmentStatusHistory.objects.count() == Notification.objects.count() == 1


def test_conflicting_reschedule_preserves_visit(scenario,client_for):
    user = client_for(scenario.patient)
    first = book(user,scenario.first).data
    book(client_for(scenario.other),scenario.second_slot)
    assert change(user,first["id"],slot=scenario.second_slot.pk).status_code == 409
    assert Appointment.objects.get(pk=first["id"]).slot_id == scenario.first.pk
    assert AppointmentStatusHistory.objects.filter(appointment_id=first["id"]).count() == 1


def test_replay_checks_original_slot_and_owner(scenario,client_for):
    from uuid import uuid4
    user = client_for(scenario.patient)
    url = API+"appointments/"
    body = {"slot":scenario.first.pk,"phone":"5550100","request_key":str(uuid4())}
    first = user.post(url,body,format="json").data
    assert change(user,first["id"],slot=scenario.second_slot.pk).status_code == 200
    assert client_for(scenario.other).post(url,body,format="json").status_code == 409
    repeated = user.post(url,body,format="json").data
    assert (repeated["reference"],repeated["slot"]) == (first["reference"],scenario.second_slot.pk)
