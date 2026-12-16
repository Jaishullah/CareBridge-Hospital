from collections import defaultdict

from django.db.models import F, Q, Window
from django.db.models.fields.json import KeyTextTransform
from django.db.models.functions import RowNumber
from django.utils.dateparse import parse_datetime

from ehr.inputs import VITALS
from ehr.models import Entry


def trends(visit):
    if not visit.encounter_id:
        return []
    latest = Entry.objects.filter(
        encounter_id=visit.encounter_id, withdrawal__isnull=True, correction__isnull=True,
    ).filter(Q(kind="blood_pressure") | Q(kind="vital", fields__measurement__in=list(VITALS))).annotate(
        measurement_key=KeyTextTransform("measurement", "fields"),
        position=Window(RowNumber(), partition_by=[F("kind"), F("measurement_key")], order_by=F("pk").desc()),
    ).filter(position__lte=30)
    groups = defaultdict(list)
    for entry in latest:
        groups[entry.measurement_key if entry.kind == "vital" else "blood_pressure"].append(entry)
    series = []
    for metric, (_, unit) in VITALS.items():
        points = reading_points(groups[metric], ("value",))
        if points:
            series.append({"measurement": metric, "unit": unit, "points": points})
    pressure = reading_points(groups["blood_pressure"], ("systolic", "diastolic"))
    if pressure:
        series.append({"measurement": "blood_pressure", "unit": "mmHg", "points": pressure})
    return series


def reading_points(entries, fields):
    points = []
    for entry in entries:
        if not all(field in entry.fields for field in fields):
            continue
        try:
            observed = parse_datetime(entry.fields.get("observed_at") or "")
        except (ValueError, TypeError):
            observed = None
        points.append({
            "observed_at": observed if observed and observed.tzinfo else entry.created,
            "author_id": entry.author_id, "entry_id": entry.pk,
            **{field: entry.fields[field] for field in fields},
        })
    return sorted(points, key=lambda point: (point["observed_at"], point["entry_id"]))


def active_period(visit):
    event = visit.events.filter(action__in=("observation-start", "observation-end")).order_by("-pk").first()
    return event if event and event.action == "observation-start" else None


def current_plan(visit, period):
    event = visit.events.filter(action="observation-plan", fields__period=period.pk).order_by("-pk").first()
    return event.fields if event else None
