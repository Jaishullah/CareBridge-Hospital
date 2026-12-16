"""Explicitly authorized ED safeguarding records."""
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied

from .models import SafeguardingRecord


ACTION = "record-safeguarding"


def eligible(actor):
    people = settings.ED_SAFEGUARDING_USERS.get(str(actor.location_id), [])
    return actor.effective_role in {"doctor", "nurse"} and isinstance(people, list) and any(
        type(person) is int and actor.pk == person for person in people
    )


def require_access(actor, visit):
    from .services import team

    if not eligible(actor) or not team(actor, visit):
        raise PermissionDenied()


def record(actor, visit, data):
    from .services import Conflict

    if visit.departed or visit.revision != data["revision"]:
        raise Conflict("The visit closed or changed. Refresh the current record.")
    original = None
    if "original_record" in data:
        original = get_object_or_404(
            SafeguardingRecord, pk=data["original_record"], visit=visit, category=data["category"],
        )
    entry = SafeguardingRecord.objects.create(
        visit=visit, author=actor, author_role=actor.effective_role,
        category=data["category"], detail=data["detail"], amends=original,
    )
    return {"visit": str(visit.pk), "safeguarding_record": entry.pk, "revision": visit.revision}
