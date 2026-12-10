from datetime import timedelta
from django.db import IntegrityError, connection, transaction
from django.db.models import Exists, OuterRef
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from .models import ACTIVE, Appointment, AppointmentSlot, AppointmentStatusHistory, AuditEvent, Notification, SiteSetting


class Conflict(APIException):
    status_code = 409
    default_detail = "This slot or appointment is no longer available."


def visible_bookings(user):
    qs = Appointment.objects.select_related("patient","slot__doctor","slot__location").order_by("slot__start","id")
    role = user.effective_role
    if role == "system_admin":
        return qs
    if role in ("admin", "receptionist") and user.location_id:
        return qs.filter(slot__location_id=user.location_id)
    if role == "doctor":
        return qs.filter(slot__doctor__user=user)
    if role == "patient":
        return qs.filter(patient=user)
    return qs.none()


def available_slots():
    occupied = Appointment.objects.filter(slot_id=OuterRef("pk"), status__in=ACTIVE)
    return AppointmentSlot.objects.filter(start__gt=timezone.now()).filter(~Exists(occupied))


def audit(actor, action, instance, location_id=None):
    AuditEvent.objects.create(actor=actor, action=action, object_type=instance._meta.model_name,
                              object_id=str(instance.pk), location_id=location_id)


def record(user, obj, prior):
    AppointmentStatusHistory.objects.create(appointment=obj, actor=user, old_status=prior,
                                           status=obj.status, slot=obj.slot)
    audit(user, "appointment.changed" if prior else "appointment.created", obj, obj.slot.location_id)
    Notification.objects.create(user=obj.patient, message=f"Appointment {obj.reference}: {obj.status}.")


def lock_slot(pk):
    slot = get_object_or_404(AppointmentSlot.objects.select_for_update(), pk=pk)
    if slot.start <= timezone.now() or Appointment.objects.filter(slot=slot,status__in=ACTIVE).exists():
        raise Conflict()
    return slot


def book(user, data):
    if user.effective_role != "patient":
        raise PermissionDenied("A patient account is required to request an appointment.")
    try:
        with transaction.atomic():
            key = data.get("request_key")
            if key:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(%s)", [int.from_bytes(key.bytes[:8], "big", signed=True)])
                prior = Appointment.objects.filter(request_key=key).first()
                if prior:
                    if (prior.patient_id != user.pk or prior.phone != data["phone"] or
                            prior.history.order_by("pk").values_list("slot_id", flat=True).first() != data["slot"]):
                        raise Conflict("Booking reference already used.")
                    return prior
            slot = lock_slot(data["slot"])
            obj = Appointment.objects.create(patient=user, slot=slot, phone=data["phone"], request_key=key)
            record(user, obj, "")
            return obj
    except IntegrityError as exc:
        raise Conflict() from exc


def change(user, pk, data):
    with transaction.atomic():
        obj = get_object_or_404(visible_bookings(user).select_for_update(of=("self",)), pk=pk)
        prior = obj.status
        if ("slot" in data or data.get("status") in ("Cancelled", "No-show")) and hasattr(obj, "encounter"):
            raise Conflict("An encounter has started. Keep its appointment and campus history.")
        if prior not in ACTIVE:
            raise Conflict("The appointment is already closed.")
        role = user.effective_role
        if role == "patient":
            policy = SiteSetting.objects.filter(pk=1).first()
            cutoff = policy.booking_cutoff_hours if policy else 24
            if obj.slot.start <= timezone.now() + timedelta(hours=cutoff):
                raise ValidationError("Contact reception to change this appointment inside the change window.")
        if "slot" in data:
            if role == "doctor":
                raise PermissionDenied("Reception manages changes to appointment times.")
            target = lock_slot(data["slot"])
            if role in ("admin","receptionist") and target.location_id != user.location_id:
                raise PermissionDenied("Choose a slot at your assigned campus.")
            obj.slot = target
            obj.status = "Requested"
        else:
            target = data["status"]
            if role == "patient" and target != "Cancelled":
                raise PermissionDenied()
            if role == "doctor" and target not in ("Completed","No-show"):
                raise PermissionDenied()
            if target == "Confirmed" and prior != "Requested":
                raise ValidationError("Only requested appointments can be confirmed.")
            if target in ("Completed","No-show") and (prior != "Confirmed" or obj.slot.start > timezone.now()):
                raise ValidationError("A confirmed appointment can be closed after its start time.")
            obj.status = target
        obj.save()
        record(user, obj, prior)
        return obj
