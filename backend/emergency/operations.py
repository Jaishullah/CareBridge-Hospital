from datetime import datetime

from django.db.models import Q
from django.db.models.functions import Greatest
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from care.models import Doctor, Notification, User
from .models import Appointment, CapacityDeclaration, Space, SurgeDuty, Unit


CAPACITY_ACTIONS = {"declare-capacity", "finish-capacity"}
SURGE_ACTIONS = {"grant-surge-duty", "finish-surge-duty"}


def active_duties(unit=None, now=None):
    qs = Appointment.objects.annotate(effective_expiry=Greatest("expires", "surge_expires")).filter(
        effective_expiry__gt=now or timezone.now(),
    )
    return qs if unit is None else qs.filter(unit=unit)


def eligible_staff(unit):
    return User.objects.filter(
        location_id=unit.department.location_id, role__in=("doctor", "nurse"),
        is_active=True, is_superuser=False,
    )


def active_capacity(unit, as_of):
    return CapacityDeclaration.objects.filter(unit=unit, expires__gt=as_of, finished=None)


def usable_spaces(as_of):
    return Q(temporary_capacity__isnull=True) | Q(
        temporary_capacity__expires__gt=as_of, temporary_capacity__finished__isnull=True,
    )


def space_accepts_placement(space):
    if space.status != "available":
        return False
    if space.temporary_capacity_id is None:
        return True
    capacity = CapacityDeclaration.objects.select_for_update().get(pk=space.temporary_capacity_id)
    return capacity.finished is None and capacity.expires > timezone.now()


def capacity_details(action, unit, actor, data, now):
    from .services import Conflict

    if action == "finish-capacity":
        record = get_object_or_404(active_capacity(unit, now).select_for_update(), pk=data["declaration"])
        record.finished, record.finished_by, record.finish_reason = now, actor, data["reason"]
        record.save(update_fields=["finished", "finished_by", "finish_reason"])
        return {"capacity": record.pk}
    if active_capacity(unit, now).exists():
        raise Conflict("Finish the current capacity declaration before creating another.")
    labels = data.get("temporary_bays", [])
    if Space.objects.filter(unit=unit, label__in=labels).exists():
        raise Conflict("Temporary bay labels must be distinct from previously registered bays.")
    permanent = Space.objects.filter(unit=unit, temporary_capacity=None).count()
    if data["staffed_bays"] > permanent + len(labels):
        raise ValidationError("Declared staffed bays exceed the registered physical bays.")
    capacity = CapacityDeclaration.objects.create(
        unit=unit, staffed_bays=data["staffed_bays"], opened_by=actor, reason=data["reason"],
        expires=expiry(data, now),
    )
    Space.objects.bulk_create([
        Space(unit=unit, label=label, area=data.get("area", ""), temporary_capacity=capacity)
        for label in labels
    ])
    return {"capacity": capacity.pk}


def expiry(data, now):
    until = datetime.fromisoformat(data["expires"])
    if until <= now:
        raise ValidationError("Choose a future expiry time.")
    return until


def surge_details(action, unit, actor, data, now):
    from .services import Conflict

    if action == "finish-surge-duty":
        record = get_object_or_404(
            SurgeDuty, pk=data["duty"], appointment__unit=unit, expires__gt=now, finished=None,
        )
        grant = Appointment.objects.select_for_update().get(pk=record.appointment_id)
        if grant.surge_expires != record.expires:
            raise Conflict("The current surge duty has changed.")
        record.finished, record.finished_by, record.finish_reason = now, actor, data["reason"]
        record.save(update_fields=["finished", "finished_by", "finish_reason"])
        grant.surge_expires = None
        grant.save(update_fields=["surge_expires"])
        return {"surge_duty": record.pk}
    recipient = get_object_or_404(eligible_staff(unit), pk=data["staff"])
    if recipient.role == "doctor":
        get_object_or_404(Doctor, user=recipient, location_id=actor.location_id)
    until = expiry(data, now)
    grant, _ = Appointment.objects.select_for_update().get_or_create(
        unit=unit, user=recipient, defaults={"expires": now},
    )
    if grant.surge_expires and grant.surge_expires > now:
        raise Conflict("This clinician already has an active surge duty for this unit.")
    if until <= grant.expires:
        raise Conflict("The clinician already has standard duty through this time.")
    grant.surge_expires = until
    grant.save(update_fields=["surge_expires"])
    record = SurgeDuty.objects.create(appointment=grant, granted_by=actor, expires=until, reason=data["reason"])
    Notification.objects.create(user=recipient, message="A time-limited ED surge duty has been assigned.")
    return {"surge_duty": record.pk}


def change(action, unit, actor, data):
    unit = Unit.objects.select_for_update().get(pk=unit.pk)
    handler = capacity_details if action in CAPACITY_ACTIONS else surge_details
    return handler(action, unit, actor, data, timezone.now())
