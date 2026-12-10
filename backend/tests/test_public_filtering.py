
import pytest

from care.models import Appointment, Specialty

pytestmark = pytest.mark.django_db


def test_local_day_boundaries_use_instants_and_exclude_upper_bound(scenario, client_for):
    s = scenario
    client = client_for()
    params = {"doctor": s.doctor.pk, "start_from": s.first.start.isoformat(),
              "start_before": s.second_slot.start.isoformat()}
    reply = client.get("/api/v1/slots/", params)
    assert reply.status_code == 200
    assert [item["id"] for item in reply.data["results"]] == [s.first.pk]
    params["start_from"] = s.first.start.replace(tzinfo=None).isoformat()
    assert client.get("/api/v1/slots/", params).status_code == 400


def test_physician_availability_reflects_booking_and_deduplicates_specialties(scenario, client_for):
    s = scenario
    s.doctor.specialties.add(Specialty.objects.create(name="Heart support"), Specialty.objects.create(name="Heart care"))
    client = client_for()
    url = "/api/v1/doctors/"
    query = {"available":"true","specialty":"Heart","location":s.campus.pk,"ordering":"next_available,id"}
    assert client.get(url, query).data["count"] == 1
    Appointment.objects.create(patient=s.patient,slot=s.first,phone="5550100")
    row = client.get(url, query).data["results"][0]
    from django.utils.dateparse import parse_datetime
    assert parse_datetime(row["next_available"]) == s.second_slot.start
    Appointment.objects.create(patient=s.patient,slot=s.second_slot,phone="5550101")
    assert client.get(url,query).data["count"] == 0
