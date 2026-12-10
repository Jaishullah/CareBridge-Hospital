"""Create an isolated fictional appointment for a human walkthrough."""
from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from care.models import Appointment, AppointmentSlot, Department, Doctor, Hospital, HospitalLocation, PatientProfile, User
from care.services import record


class Command(BaseCommand):
    help = "Create a synthetic EHR walkthrough with disabled passwords; use changepassword and enroll_mfa to sign in."

    @transaction.atomic
    def handle(self, *args, **options):
        # Refuse name collisions rather than repurpose a real account or directory.
        if (User.objects.filter(username__in=["ehr-training-patient", "ehr-training-doctor"]).exists()
                or Hospital.objects.filter(name="Fictional EHR Training Hospital").exists()
                or HospitalLocation.objects.filter(name="Fictional EHR Training Campus").exists()
                or Department.objects.filter(name="Fictional EHR Training Department").exists()):
            raise CommandError("Training identifiers already exist. Use the existing fixture or a new disposable database.")
        hospital = Hospital.objects.create(name="Fictional EHR Training Hospital")
        campus = HospitalLocation.objects.create(hospital=hospital, name="Fictional EHR Training Campus", address="Synthetic location")
        department = Department.objects.create(location=campus, name="Fictional EHR Training Department", group="Training")
        clinician = User.objects.create_user("ehr-training-doctor", role="doctor", location=campus,
                                             first_name="Demo", last_name="Clinician")
        doctor = Doctor.objects.create(name="Demo Clinician", department=department, location=campus, user=clinician)
        patient = User.objects.create_user("ehr-training-patient", role="patient", first_name="Synthetic", last_name="Patient")
        PatientProfile.objects.create(user=patient)
        start = timezone.now()-timedelta(hours=1)
        slot = AppointmentSlot.objects.create(doctor=doctor, location=campus, start=start, end=start+timedelta(minutes=30))
        booking = Appointment.objects.create(slot=slot, patient=patient, status="Confirmed", phone="000")
        record(clinician, booking, "")
        self.stdout.write(f"Training booking {booking.pk} created. Both accounts require local password setup.")
