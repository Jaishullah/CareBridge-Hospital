"""Explicitly authorized handovers between ED units in the same hospital."""
from django.conf import settings
from django.db.models import F, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from care.models import AuditEvent, Doctor, Notification, User
from .models import CampusTransfer, Event, Unit, Visit
from .operations import active_duties


OFFER = "offer-campus-transfer"
ACCEPT = "accept-campus-transfer"
DECLINE = "decline-campus-transfer"
WITHDRAW = "withdraw-campus-transfer"
RECEIVE = "receive-campus-transfer"
ACTIONS = {OFFER, ACCEPT, DECLINE, WITHDRAW, RECEIVE}
ACTIVE = ("offered", "accepted")


def configured_targets(source):
    targets = settings.ED_CAMPUS_TRANSFER_ROUTES.get(str(source), [])
    return [unit for unit in targets if type(unit) is int and unit > 0] if isinstance(targets, list) else []


def destinations(unit):
    campus = unit.department.location
    return Unit.objects.filter(
        pk__in=configured_targets(unit.pk), department__location__hospital_id=campus.hospital_id,
    ).exclude(department__location_id=campus.pk)


def available(unit):
    return bool(configured_targets(unit.pk)) or any(
        unit.pk in configured_targets(source) for source in settings.ED_CAMPUS_TRANSFER_ROUTES
    )


def eligible_receivers(unit):
    return active_duties().filter(
        unit__in=destinations(unit), user__role="doctor", user__is_active=True,
        user__is_superuser=False, user__location_id=F("unit__department__location_id"),
        user_id__in=Doctor.objects.filter(location_id=F("user__location_id")).values("user_id"),
    )


def visible(actor, unit):
    base = CampusTransfer.objects.select_related(
        "source__unit__department__location", "destination__department__location", "source__patient",
    ).filter(source__departed=None, state__in=ACTIVE, decision_at=F("source__decided"))
    outgoing = Q(source__unit=unit, source__encounter__doctor__user=actor)
    incoming = Q(
        destination=unit, receiver=actor,
        source__unit_id__in=[
            source for source in settings.ED_CAMPUS_TRANSFER_ROUTES
            if str(source).isascii() and str(source).isdecimal() and len(str(source)) <= 18
            and unit.pk in configured_targets(source)
        ],
    )
    return base.filter(outgoing | incoming).order_by("-pk")


def display(transfer, actor):
    source = transfer.source
    return {
        "id": transfer.pk, "state": transfer.state, "summary": transfer.summary,
        "incoming": transfer.receiver_id == actor.pk,
        "source": source.unit.department.location.name, "source_unit": source.unit.name,
        "destination": transfer.destination.department.location.name,
        "destination_unit": transfer.destination.name,
        "patient_reference": f"CB-{source.patient_id:08d}",
        "patient_name": source.patient.get_full_name() or source.patient.username,
        "offered_at": transfer.offered_at, "accepted_at": transfer.accepted_at,
    }


def locked_origin(actor, unit, data):
    from .services import Conflict, team

    visit = get_object_or_404(Visit.objects.select_for_update(), pk=data["visit"], unit=unit)
    if not team(actor, visit):
        raise PermissionDenied()
    if visit.departed or visit.revision != data["revision"] or visit.disposition != "external-transfer":
        raise Conflict("Refresh the active ED transfer decision.")
    return visit


def offer(actor, unit, data):
    from .services import Conflict

    visit = locked_origin(actor, unit, data)
    if visit.temporary or not visit.patient.is_active:
        raise Conflict("An active verified patient identity is required for an internal campus transfer.")
    if visit.campus_transfers.filter(state__in=ACTIVE).exists():
        raise Conflict("Withdraw the current campus handover before creating another.")
    receiver = get_object_or_404(eligible_receivers(unit), pk=data["receiving_duty"])
    handover = CampusTransfer.objects.create(
        source=visit, destination=receiver.unit, receiver=receiver.user, offered_by=actor,
        decision_at=visit.decided, summary=data["detail"],
    )
    Notification.objects.create(
        user=receiver.user, message="An ED campus transfer handover is available for review.",
    )
    return {"visit": str(visit.pk), "transfer": handover.pk, "revision": visit.revision}


def change(action, actor, unit, data):
    from .services import Conflict, assign, grants, mark_departure, team

    if action == OFFER:
        return offer(actor, unit, data)

    scoped = CampusTransfer.objects.filter(pk=data["transfer"], state__in=ACTIVE)
    if action == WITHDRAW:
        scoped = scoped.filter(source__unit=unit, source__encounter__doctor__user=actor)
    else:
        scoped = scoped.filter(destination=unit, receiver=actor)
    # Lock the visit before its handover, as source departure uses that same order.
    source_id = get_object_or_404(scoped.values("source_id"))["source_id"]
    source = Visit.objects.select_for_update().get(pk=source_id)
    transfer = get_object_or_404(scoped.select_for_update(of=("self",)), source=source)
    if source.departed or source.disposition != "external-transfer" or source.decided != transfer.decision_at:
        raise Conflict("The source transfer decision is no longer active.")
    if action == WITHDRAW:
        if not team(actor, source):
            raise PermissionDenied()
    elif not destinations(source.unit).filter(pk=unit.pk).exists():
        raise PermissionDenied()
    if action in (ACCEPT, DECLINE) and transfer.state != "offered":
        raise Conflict("This transfer has already been answered.")

    now = timezone.now()
    result = {"visit": str(source.pk), "transfer": transfer.pk}
    if action == ACCEPT:
        transfer.state = "accepted"
        transfer.accepted_at = now
        transfer.save(update_fields=["state", "accepted_at"])
        return result
    if action in (DECLINE, WITHDRAW):
        transfer.state = "declined" if action == DECLINE else "withdrawn"
        transfer.closed_at = now
        transfer.closure_reason = data["reason"]
        transfer.save(update_fields=["state", "closed_at", "closure_reason"])
        return result

    if transfer.state != "accepted":
        raise Conflict("Accept the handover before documenting receipt.")
    occurred = data["source_departed_at"]
    if not transfer.accepted_at <= occurred <= now:
        raise ValidationError("Source departure must fall between handover acceptance and receipt.")
    patient = source.patient
    expected_name = patient.get_full_name() or patient.username
    if data["patient_reference"].upper() != f"CB-{patient.pk:08d}" or (
        " ".join(data["patient_name"].split()).casefold() != " ".join(expected_name.split()).casefold()
    ):
        raise ValidationError("The documented patient identifiers did not match.")
    if source.temporary or not patient.is_active:
        raise Conflict("The patient's verified identity is no longer active.")
    owner = source.encounter.doctor.user
    if not grants(owner).filter(unit=source.unit).exists():
        raise Conflict("An on-duty source physician must retain diagnostic follow-up.")
    # Serialize receiving attempts for the same patient at the destination.
    User.objects.select_for_update().get(pk=patient.pk)
    if Visit.objects.filter(
        unit__department__location_id=unit.department.location_id, patient=patient, departed=None,
    ).exists():
        raise Conflict("This patient already has an active ED visit at the receiving campus.")

    receiving = Visit.objects.create(unit=unit, patient=patient, source="transfer", arrived=now)
    assign(receiving, actor, {"doctor": actor.pk})
    receiving.save(update_fields=["encounter"])
    transfer.state = "received"
    transfer.closed_at = now
    transfer.received_visit = receiving
    transfer.save(update_fields=["state", "closed_at", "received_visit"])
    mark_departure(source, occurred, now)
    source.revision += 1
    source.save(update_fields=["departed", "revision"])
    Event.objects.create(
        visit=source, actor=actor, actor_role=actor.effective_role, action=RECEIVE,
        effective_at=occurred, request_key=data["request_key"],
        fields={"transfer": transfer.pk, "follow_up_owner": owner.pk},
    )
    Event.objects.create(
        visit=receiving, actor=actor, actor_role=actor.effective_role, action="arrive",
        effective_at=now, request_key=data["request_key"],
        fields={"transfer": transfer.pk, "mode": "identified", "source": "transfer"},
    )
    AuditEvent.objects.create(
        actor=actor, location_id=source.unit.department.location_id, action="ed.campus-transfer.depart",
        object_type="ed.visit", object_id=str(source.pk),
    )
    Notification.objects.create(
        user=owner, message="An ED campus transfer was received. Review outstanding diagnostics.",
    )
    return {"visit": str(receiving.pk), "transfer": transfer.pk, "revision": receiving.revision}
