from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient

from care.models import (
    AppointmentSlot, Department, Doctor, Hospital, HospitalLocation,
    PatientProfile, SiteSetting, User,
)


@pytest.fixture(scope="session", autouse=True)
def rate_limit_cache(django_db_setup, django_db_blocker):
    """Run the same cache-table deployment step against Django's isolated test DB."""
    with django_db_blocker.unblock():
        call_command("createcachetable", verbosity=0)


@pytest.fixture
def campus():
    hospital = Hospital.objects.create(name="Fictional teaching hospital")
    return HospitalLocation.objects.create(hospital=hospital, name="East clinic", address="Test campus")


@pytest.fixture
def scenario(campus):
    second = HospitalLocation.objects.create(
        hospital=campus.hospital, name="West clinic", address="Second test campus"
    )
    department = Department.objects.create(name="Cardiology", location=campus, group="Cardiac care")
    patient = User.objects.create_user(username="patient-a", role="patient")
    other = User.objects.create_user(username="patient-b", role="patient")
    PatientProfile.objects.get_or_create(user=patient)
    PatientProfile.objects.get_or_create(user=other)
    staff = User.objects.create_user(username="east-desk", role="receptionist", location=campus)
    visitor = User.objects.create_user(username="west-desk", role="receptionist", location=second)
    physician = User.objects.create_user(username="doctor-a", role="doctor", location=campus)
    doctor = Doctor.objects.create(
        name="Dr. Demo Beacon", department=department, location=campus,
        user=physician, language="English",
    )
    SiteSetting.objects.get_or_create(pk=1)
    start = (timezone.now() + timedelta(days=5)).replace(minute=0, second=0, microsecond=0)
    slots = [
        AppointmentSlot.objects.create(doctor=doctor, location=campus,
                                       start=start + timedelta(hours=offset),
                                       end=start + timedelta(hours=offset, minutes=30))
        for offset in (0, 1)
    ]
    return SimpleNamespace(
        campus=campus, second=second, department=department, doctor=doctor,
        patient=patient, other=other, reception=staff, foreign_reception=visitor,
        physician=physician, first=slots[0], second_slot=slots[1],
    )


@pytest.fixture
def client_for():
    def make(user=None):
        client = APIClient()
        if user is not None:
            client.force_authenticate(user=user)
        return client
    return make
