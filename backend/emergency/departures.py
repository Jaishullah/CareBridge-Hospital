from datetime import datetime

from django.db.models import CharField, OuterRef, Subquery
from django.db.models.functions import Coalesce
from django.db.models.fields.json import KeyTextTransform
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import Event


def records(unit, actor):
    events = Event.objects.filter(
        visit__unit_id=unit, visit__departed__isnull=False,
        action__in=("depart", "record-exceptional-departure"),
    )
    if actor.effective_role == "doctor":
        events = events.filter(visit__encounter__doctor__user=actor)
    return with_corrections(events)


def with_corrections(events):
    revisions = Event.objects.filter(
        visit_id=OuterRef("visit_id"), action="correct-departure",
    ).order_by("-pk")
    return events.annotate(
        correction_event=Subquery(revisions.values("pk")[:1]),
        departure_kind=Coalesce(
            Subquery(revisions.annotate(kind=KeyTextTransform("kind", "fields")).values("kind")[:1]),
            KeyTextTransform("kind", "fields"), output_field=CharField(),
        ),
    )


def correct(actor, visit, data):
    from .services import Conflict, team

    if actor.effective_role != "ward_manager" and not team(actor, visit):
        raise PermissionDenied("The treating physician or on-duty ED manager is required.")
    if visit.departed is None:
        raise Conflict("Only a recorded departure can be corrected.")
    original = get_object_or_404(
        records(visit.unit_id, actor), visit=visit, pk=data["original_event"],
    )
    exceptional = original.action == "record-exceptional-departure"
    if "kind" in data and not exceptional:
        raise ValidationError("A routine departure has no exceptional departure type.")
    if original.correction_event != data.get("previous_event"):
        raise Conflict("A newer departure correction exists. Refresh the record.")
    occurred = datetime.fromisoformat(data["departed_at"])
    earliest = visit.arrived if exceptional else max(visit.arrived, visit.decided or visit.arrived)
    if not earliest <= occurred <= original.recorded:
        raise ValidationError("Corrected departure time must fall within the documented visit and original recording time.")
    current_kind = original.departure_kind
    updated_kind = data.get("kind", current_kind)
    if occurred == visit.departed and updated_kind == current_kind:
        raise ValidationError("Change the documented time or exceptional departure type.")
    previous_time = visit.departed
    visit.departed = occurred
    return {
        "previous_departed_at": previous_time.isoformat(),
        "previous_kind": current_kind,
        **({"kind": updated_kind} if exceptional else {}),
    }
