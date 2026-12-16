"""Append-only ED resuscitation documentation."""
from datetime import datetime

from django.db.models import Max
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError


START = "resuscitation-start"
RECORD = "resuscitation-event"
END = "resuscitation-end"
ADDENDUM = "resuscitation-addendum"
ACTIONS = (START, RECORD, END, ADDENDUM)


def last_boundary(visit):
    return visit.events.filter(action__in=(START, END)).order_by("-pk").first()


def is_open(visit):
    boundary = last_boundary(visit)
    return boundary is not None and boundary.action == START


def document(action, visit, data, now):
    from .services import Conflict

    if action == ADDENDUM:
        original = get_object_or_404(visit.events, pk=data["original_event"], action__in=(START, RECORD, END))
        return {"episode": original.pk if original.action == START else original.fields["episode"]}

    occurred = datetime.fromisoformat(data["observed_at"])
    if not visit.arrived <= occurred <= now:
        raise ValidationError("Occurrence time must fall between ED arrival and now.")
    boundary = last_boundary(visit)
    if action == START:
        if boundary and (boundary.action == START or occurred < boundary.effective_at):
            raise Conflict("A new episode requires the previous episode to end first.")
        return {}

    if not boundary or boundary.action != START:
        raise Conflict("Open a resuscitation episode before documenting this event.")
    if occurred < boundary.effective_at:
        raise ValidationError("Occurrence time cannot precede the start of the episode.")
    if action == END:
        latest = visit.events.filter(action=RECORD, fields__episode=boundary.pk).aggregate(
            latest=Max("effective_at"),
        )["latest"]
        if latest and occurred < latest:
            raise ValidationError("The documented end cannot precede an event in this episode.")
    return {"episode": boundary.pk}
