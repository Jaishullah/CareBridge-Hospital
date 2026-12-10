from datetime import timedelta
from django.db.models import Avg, Count, F, OuterRef, Subquery
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from .models import Event, Visit


class Window(serializers.Serializer):
    start = serializers.DateField(required=False)
    end = serializers.DateField(required=False)


def activity(params, unit):
    query = Window(data=params)
    query.is_valid(raise_exception=True)
    end = query.validated_data.get("end", timezone.localdate())
    start = query.validated_data.get("start", end - timedelta(days=6))
    if not start <= end <= start + timedelta(days=365):
        raise ValidationError("Use an ordered date range of up to 366 days.")
    cohort = Visit.objects.filter(unit_id=unit, arrived__date__range=(start, end))
    first = (
        Event.objects.filter(visit=OuterRef("pk"), action="triage")
        .order_by("pk")
        .values("recorded")[:1]
    )
    durations = cohort.annotate(first_triage=Subquery(first)).aggregate(
        arrival_to_triage=Avg(F("first_triage") - F("arrived")),
        arrival_to_decision=Avg(F("decided") - F("arrived")),
        length_of_stay=Avg(F("departed") - F("arrived")),
    )
    boarding = cohort.filter(disposition="admission").aggregate(
        duration=Avg(F("departed") - F("decided"))
    )
    durations["completed_boarding"] = boarding["duration"]
    return {
        "start": start,
        "end": end,
        "visits": cohort.count(),
        "by_day": list(
            cohort.annotate(day=TruncDate("arrived"))
            .values("day")
            .annotate(count=Count("pk"))
            .order_by("day")
        ),
        "by_source": list(
            cohort.values("source").annotate(count=Count("pk")).order_by("source")
        ),
        "completed_by_disposition": list(
            cohort.filter(departed__isnull=False)
            .values("disposition")
            .annotate(count=Count("pk"))
            .order_by("disposition")
        ),
        "assessments": Event.objects.filter(visit__in=cohort, action="triage").count(),
        "mean_minutes": {
            key: round(value.total_seconds() / 60, 2) if value is not None else None
            for key, value in durations.items()
        },
    }
