from datetime import datetime

from django.db.models import Min
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from rest_framework.exceptions import ValidationError

from care.models import Notification
from ehr.models import ClinicalOrder
from .models import Event


def waiting(visit):
    return ClinicalOrder.objects.filter(
        encounter_id=visit.encounter_id, encounter__campus_id=visit.unit.department.location_id,
        kind="referral", status="requested", recipient__isnull=False,
    )


def latest_deadline(visit, order):
    return visit.events.filter(action="consultation-deadline", fields__consultation=str(order.pk)).order_by("-pk").first()


def transition(action, actor, visit, data, now):
    from .services import Conflict, target_staff

    order = get_object_or_404(waiting(visit).select_for_update(of=("self",)), pk=data["consultation"])
    deadline = latest_deadline(visit, order)
    if action == "consultation-deadline":
        requested = order.events.filter(status="requested").aggregate(first=Min("created"))["first"]
        due = datetime.fromisoformat(data["response_due_at"])
        if requested is None or due <= requested:
            raise ValidationError("Set a response deadline after the referral was sent.")
        if deadline and parse_datetime(deadline.fields["response_due_at"]) == due:
            raise Conflict("This response deadline is already recorded.")
        return {"previous_deadline": deadline.pk if deadline else None}
    if deadline is None or parse_datetime(deadline.fields["response_due_at"]) > now:
        raise Conflict("A documented response deadline must pass before escalation.")
    if visit.events.filter(action="escalate-consultation", fields__deadline=deadline.pk).exists():
        raise Conflict("This overdue consultation was already escalated.")
    receiver = target_staff(visit.unit, "doctor", data["recipient"])
    if receiver.pk in (actor.pk, order.recipient.user_id):
        raise ValidationError("Select a different duty-granted ED physician for escalation.")
    Notification.objects.create(user=receiver, message="An overdue ED consultation escalation requires acknowledgement.")
    return {"deadline": deadline.pk, "original_recipient": order.recipient.user_id}


def worklist(visit, now):
    orders = list(waiting(visit).order_by("-created", "-pk").values("id", "destination")[:30])
    deadlines = {}
    escalated = set()
    for event in Event.objects.filter(
        visit=visit, action__in=("consultation-deadline", "escalate-consultation"),
        fields__consultation__in=[str(order["id"]) for order in orders],
    ).order_by("-pk"):
        if event.action == "consultation-deadline":
            deadlines.setdefault(event.fields["consultation"], event)
        else:
            escalated.add(event.fields["deadline"])
    for order in orders:
        deadline = deadlines.get(str(order["id"]))
        due = parse_datetime(deadline.fields["response_due_at"]) if deadline else None
        order.update(response_due_at=due, overdue=bool(due and due <= now),
                     escalated=deadline is not None and deadline.pk in escalated)
    return orders
