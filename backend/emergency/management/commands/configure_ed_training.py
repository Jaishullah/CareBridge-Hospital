"""Explicit provisioning in a synthetic deployment; credentials stay with the existing accounts."""

from datetime import timedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from care.models import Department, User
from emergency.models import Appointment, Space, Unit


class Command(BaseCommand):
    help = "Configure a training ED unit and grant duty to selected existing synthetic accounts."

    def add_arguments(self, parser):
        parser.add_argument("--department", type=int, required=True)
        parser.add_argument("--unit", required=True)
        parser.add_argument("--staff", nargs="+", required=True)
        parser.add_argument("--triage", nargs="*", default=[])
        parser.add_argument("--spaces", nargs="+", required=True)
        parser.add_argument("--area", help="Treatment area for the listed spaces.")

    @transaction.atomic
    def handle(self, department, unit, staff, triage, spaces, area=None, **options):
        if area is not None:
            area = area.strip()
            if not area or len(area) > 80:
                raise CommandError("Enter a treatment area of 1 to 80 characters.")
        dept = Department.objects.get(pk=department)
        record, _ = Unit.objects.get_or_create(department=dept, name=unit)
        if set(triage) - set(staff):
            raise CommandError("Triage staff must be included in the duty list.")
        if triage:
            record.demonstration_triage = True
            record.save(update_fields=["demonstration_triage"])
        for name in staff:
            user = User.objects.filter(
                username=name,
                location=dept.location,
                is_active=True,
                is_superuser=False,
            ).first()
            if not user or user.role not in {
                "doctor",
                "nurse",
                "receptionist",
                "housekeeping",
                "admissions",
                "ward_manager",
            }:
                raise CommandError("Invalid staff identity or campus.")
            if name in triage and user.role not in {"doctor", "nurse"}:
                raise CommandError("Triage requires a clinician.")
            Appointment.objects.update_or_create(
                user=user,
                unit=record,
                defaults={
                    "triage": name in triage,
                    "expires": timezone.now() + timedelta(days=1),
                },
            )
        for label in spaces:
            if area is None:
                Space.objects.get_or_create(unit=record, label=label)
            else:
                Space.objects.update_or_create(
                    unit=record, label=label, defaults={"area": area}
                )
        self.stdout.write(
            f"Configured training unit {record.pk}. Duty grants expire in 24 hours."
        )
