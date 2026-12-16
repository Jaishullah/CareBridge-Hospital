from datetime import timedelta
from django.db.models import Avg, Count, F, Min, OuterRef, Q, Subquery
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from .departures import with_corrections
from .models import Event, Visit


class Window(serializers.Serializer):
    start = serializers.DateField(required=False)
    end = serializers.DateField(required=False)


def consultation_activity(cohort):
    from ehr.models import ClinicalOrder

    valid_response = Q(first_response__gte=F("first_request"))
    summary = (
        ClinicalOrder.objects.filter(
            encounter_id__in=cohort.exclude(encounter=None).values("encounter_id"),
            kind="referral",
        )
        .annotate(
            first_request=Min("events__created", filter=Q(events__status="requested")),
            first_response=Min(
                "events__created", filter=Q(events__status__in=["accepted", "declined"])
            ),
        )
        .filter(first_request__isnull=False)
        .aggregate(
            requests=Count("pk"),
            responses=Count("pk", filter=valid_response),
            mean=Avg(F("first_response") - F("first_request"), filter=valid_response),
        )
    )
    mean = summary.pop("mean")
    summary["mean_first_response_minutes"] = (
        round(mean.total_seconds() / 60, 2) if mean is not None else None
    )
    return summary


def daily_counts(visits, timestamp):
    return dict(visits.annotate(day=TruncDate(timestamp)).values("day").annotate(count=Count("pk")).values_list("day", "count"))


def occupancy_by_day(history, cohort, start, end):
    arrivals = daily_counts(cohort, "arrived")
    departures = daily_counts(history.filter(departed__date__range=(start, end)), "departed")
    present = history.filter(arrived__date__lt=start).filter(Q(departed=None) | Q(departed__date__gte=start)).count()
    result = []
    for offset in range((end - start).days + 1):
        day = start + timedelta(days=offset)
        present += arrivals.get(day, 0) - departures.get(day, 0)
        result.append({"day": day, "present_at_day_end": present})
    return result


def current_workload(visits, campus):
    from laboratory.models import LabOrderItem
    from radiology.models import ImagingOrder

    totals = visits.aggregate(
        nurses=Count("nurse_id", distinct=True),
        physicians=Count("encounter__doctor__user_id", distinct=True),
        unassigned_nurse=Count("pk", filter=Q(nurse=None)),
        unassigned_physician=Count("pk", filter=Q(encounter__doctor__user=None)),
    )
    encounters = visits.exclude(encounter=None).values("encounter_id")
    totals["pending_laboratory_items"] = LabOrderItem.objects.filter(
        order__encounter_id__in=encounters, order__origin_id=campus,
    ).exclude(status__in=("released", "cancelled")).count()
    totals["pending_radiology_orders"] = ImagingOrder.objects.filter(
        encounter_id__in=encounters, procedure__campus_id=campus,
    ).exclude(state__in=("released", "cancelled", "rejected", "no_show")).count()
    return totals


def activity(params, unit):
    query = Window(data=params)
    query.is_valid(raise_exception=True)
    end = query.validated_data.get("end", timezone.localdate())
    start = query.validated_data.get("start", end - timedelta(days=6))
    if not start <= end <= start + timedelta(days=365):
        raise ValidationError("Use an ordered date range of up to 366 days.")
    history = Visit.objects.filter(unit_id=unit)
    cohort = history.filter(arrived__date__range=(start, end))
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
    routine_departures = cohort.filter(departed__isnull=False).exclude(
        events__action="record-exceptional-departure"
    )
    boarding = routine_departures.filter(disposition="admission").aggregate(
        duration=Avg(F("departed") - F("decided"))
    )
    durations["completed_boarding"] = boarding["duration"]
    return {
        "start": start,
        "end": end,
        "visits": cohort.count(),
        "occupancy_by_day": occupancy_by_day(history, cohort, start, end),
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
            routine_departures.values("disposition")
            .annotate(count=Count("pk"))
            .order_by("disposition")
        ),
        "exceptional_departures": [
            {"fields__kind": row["departure_kind"], "count": row["count"]}
            for row in with_corrections(Event.objects.filter(
                visit__in=cohort, action="record-exceptional-departure",
            )).values("departure_kind").annotate(count=Count("pk")).order_by("departure_kind")
        ],
        "consultations": consultation_activity(cohort),
        "assessments": Event.objects.filter(visit__in=cohort, action="triage").count(),
        "mean_minutes": {
            key: round(value.total_seconds() / 60, 2) if value is not None else None
            for key, value in durations.items()
        },
    }


COMPARISON_MINIMUM = 5


def comparison_campuses(actor):
    from django.conf import settings
    from care.models import HospitalLocation

    targets = settings.ED_COMPARISON_CAMPUSES.get(str(actor.pk), [])
    if actor.effective_role != "ward_manager" or not isinstance(targets, list) or not targets:
        return HospitalLocation.objects.none()
    ids = {campus for campus in targets if type(campus) is int and campus > 0}
    return HospitalLocation.objects.filter(
        pk__in=ids | {actor.location_id}, hospital_id=actor.location.hospital_id,
    ).order_by("name", "pk")


def campus_comparison(campus_ids, campuses):
    month_end = timezone.localdate().replace(day=1)
    month_start = (month_end - timedelta(days=1)).replace(day=1)
    arrival = Q(arrived__date__gte=month_start, arrived__date__lt=month_end)
    departure = Q(departed__date__gte=month_start, departed__date__lt=month_end)
    counts = {
        row["campus_id"]: row for row in Visit.objects.filter(
            unit__department__location_id__in=campus_ids,
        ).filter(arrival | departure).annotate(campus_id=F("unit__department__location_id")).values("campus_id").annotate(
            arrivals=Count("pk", filter=arrival),
            departures=Count("pk", filter=departure),
            triaged_arrivals=Count("pk", filter=arrival & Q(rank__isnull=False)),
        )
    }
    rows = []
    for campus in campuses:
        totals = counts.get(campus.pk, {})
        rows.append({
            "campus": campus.name,
            **{metric: totals[metric] if totals.get(metric, 0) >= COMPARISON_MINIMUM else None
               for metric in ("arrivals", "departures", "triaged_arrivals")},
        })
    return {
        "start": month_start, "end": month_end - timedelta(days=1),
        "minimum_count": COMPARISON_MINIMUM, "results": rows,
    }
