from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import connection, connections
from rest_framework.test import APIClient

from care.models import Appointment, AppointmentStatusHistory, User


@pytest.mark.postgres
@pytest.mark.django_db(transaction=True)
def test_two_database_connections_compete_for_capacity_one_slot(scenario):
    assert connection.vendor == "postgresql"
    start = Barrier(2)
    slot_id = scenario.first.pk

    def submit(user_id):
        # Each thread opens its own PostgreSQL connection and handles a complete request.
        try:
            client = APIClient()
            client.force_authenticate(user=User.objects.get(pk=user_id))
            start.wait(timeout=10)
            return client.post("/api/v1/appointments/", {"slot": slot_id, "phone": "+15550100000"},
                               format="json").status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(submit, user.pk) for user in (scenario.patient, scenario.other)]
        assert sorted(job.result(timeout=30) for job in jobs) == [201, 409]
    appointment = Appointment.objects.get(slot_id=slot_id)
    assert appointment.status == "Requested"
    assert AppointmentStatusHistory.objects.filter(appointment=appointment).count() == 1
