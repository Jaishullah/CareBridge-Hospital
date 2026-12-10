import pytest
from care.models import Appointment

pytestmark = pytest.mark.django_db


def test_contact_lookup_limits_results_by_campus(scenario, client_for):
    s = scenario
    booking = Appointment.objects.create(slot=s.first, patient=s.patient, phone="55501001")
    api = "/api/v1/appointments/lookup/"
    for term in ["555010", s.patient.username, str(booking.reference)]:
        result = client_for(s.reception).post(api, {"term":term}, format="json")
        assert result.status_code == 200, result.data
        assert [r["id"] for r in result.data["results"]] == [booking.pk]
        assert client_for(s.foreign_reception).post(api, {"term":term}).data["count"] == 0
    assert client_for(s.patient).post(api, {"term":"555010"}).status_code == 403
    assert client_for(s.reception).post(api, {"term":"5"}).status_code == 400


def test_auth_bootstrap_prevents_browser_cache(client):
    response = client.get("/api/v1/auth/me/")
    assert response.status_code == 200
    assert "no-store" in response["Cache-Control"]


def test_upcoming_excludes_cancelled_and_keeps_patient_scope(scenario, client_for):
    s = scenario
    current = Appointment.objects.create(patient=s.patient, slot=s.first, phone="55501001")
    Appointment.objects.create(patient=s.patient, slot=s.second_slot, phone="55501001", status="Cancelled")
    result = client_for(s.patient).get("/api/v1/appointments/", {"period":"upcoming"})
    assert [r["id"] for r in result.data["results"]] == [current.pk]
    assert client_for(s.other).get("/api/v1/appointments/", {"period":"upcoming"}).data["count"] == 0
    assert client_for(s.patient).get("/api/v1/appointments/", {"period":"past"}).data["results"] == []
