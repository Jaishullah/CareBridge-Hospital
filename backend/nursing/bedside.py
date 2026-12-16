"""Read models for a currently assigned nurse. Writes still use the transactional command API."""
from django.db.models import Count, F, OuterRef, Subquery
from django.utils import timezone

from care.models import PharmacyEvent
from ehr.models import Entry
from inpatient.models import Transfer, Discharge
from .models import ObservationAlert
from .models import Activity, Administration, Correction, Occurrence, Order, Shift, StaffingPolicy, Verification


def medication_history(queryset):
    rows = list(queryset.values("id", "occurrence_id", "placement_id", "status", "amount", "unit",
                                "route", "reason", "occurred", "recorded", "actor_id", "version",
                                medicine=F("occurrence__order__prescription__medicine__name")))
    indexed = {row["id"]: row for row in rows}
    for row in rows:
        row.update(effective_status=row["status"], corrections=[])
    amendments = Correction.objects.filter(original_id__in=indexed).order_by("created", "pk").values(
        "original_id", "kind", "reason", "author_id", "created", "reviewed", "reviewer_id")
    for amendment in amendments:
        row = indexed[amendment["original_id"]]
        row["corrections"].append(amendment)
        if amendment["reviewed"] and amendment["kind"] == "entered_in_error":
            row["effective_status"] = "entered_in_error"
    return rows


def patient_work(placement, nurse, emar):
    tasks = Activity.objects.filter(placement=placement, nurse=nurse, status="pending").exclude(kind="incident")
    handovers = Activity.objects.filter(placement=placement, recipient=nurse, kind="handover", status="presented")
    result = {"pending_activities": list(tasks.order_by("due").values("id","kind","due","detail")[:50]),
              "incoming_handovers": list(handovers.values("id","nurse_id","detail")[:50])}
    result["open_alerts"] = list(ObservationAlert.objects.filter(observation__encounter=placement.stay.request.encounter,
        acknowledged=None).values("id","status","physician_id","observation_id")[:50])
    result["discharge_work"] = list(Discharge.objects.filter(stay=placement.stay).values("expected","tasks","authorized"))
    result["pending_transfers"] = list(Transfer.objects.filter(source=placement,status__in=["requested","accepted"]).values("status","destination_id","tasks"))
    for task in result["pending_activities"]:
        task["overdue"] = task["due"] < timezone.now()
    if not emar:
        return result
    result.update(medication_work(Order.objects.filter(stay=placement.stay), nurse, placement=placement))
    return result


def medication_work(orders, nurse, **assignment):
    latest = Verification.objects.filter(
        actor=nurse, occurrence=OuterRef("pk"), version=OuterRef("version"), **assignment
    ).order_by("-pk")
    doses = list(Occurrence.objects.filter(order__in=orders, order__state="active",
                 version=F("order__revision"), administration=None).order_by("due","pk").annotate(
                 latest_check=Subquery(latest.values("pk")[:1]), matched=Subquery(latest.values("matched")[:1])
                 ).values("id","due","latest_check","matched",amount=F("order__amount"),unit=F("order__unit"),
                          route=F("order__route"),medicine=F("order__prescription__medicine__name"),
                          prescription=F("order__prescription_id"))[:50])
    supplied = {}
    for rx, pk, lot in PharmacyEvent.objects.filter(prescription_id__in=[d["prescription"] for d in doses],
            kind="Dispensed", reversal=None, lot__held=False, lot__recalled=False,
            lot__location_id=nurse.location_id, lot__expiry__gte=timezone.localdate()).order_by("pk").values_list(
                "prescription_id","pk","lot__lot"):
        supplied.setdefault(rx, []).append({"id":pk,"lot":lot})
    for dose in doses:
        dose["verification"] = dose.pop("latest_check")
        dose["supplies"] = supplied.get(dose.pop("prescription"), [])
    return {
        "due_doses": doses,
        "medication_history": medication_history(
            Administration.objects.filter(occurrence__order__in=orders).order_by("-recorded")[:50]
        ),
    }


def ed_medication_work(visit, nurse):
    orders = Order.objects.filter(ed_visit=visit)
    review = Entry.objects.filter(
        encounter_id=visit.encounter_id, kind="allergy_review", correction=None, withdrawal=None
    ).order_by("-created", "-pk").first()
    return {
        "patient_reference": f"CB-{visit.patient_id:08d}",
        "patient": visit.patient.get_full_name() or visit.patient.username,
        "allergy_status": review.fields.get("assessment", "unknown") if review else "unknown",
        **medication_work(orders, nurse, ed_assignment=visit.nursing_assignment),
    }


def coverage(wards, shifts):
    present = dict(shifts.filter(attended__isnull=False,left=None).values_list("ward_id").annotate(n=Count("nurse",distinct=True)))
    required = dict(StaffingPolicy.objects.filter(ward__in=wards).values_list("ward_id","required_staff"))
    return [{"ward":w.name,"required":required.get(w.pk),"present":present.get(w.pk,0),
             "shortfall":max(0,required[w.pk]-present.get(w.pk,0)) if w.pk in required else None}
            for w in wards.order_by("name","pk")]


def period_counts(wards, start, end):
    """Period [start,end), based on documentation time except for presented handovers."""
    # A linked approved entered-in-error correction supersedes the original for this report.
    excluded = Correction.objects.filter(kind="entered_in_error",reviewed__isnull=False).values("original_id")
    outcomes = Administration.objects.filter(placement__bed__room__ward__in=wards,recorded__gte=start,
        recorded__lt=end).exclude(pk__in=excluded)
    handovers = Activity.objects.filter(placement__bed__room__ward__in=wards,kind="handover",created__gte=start,created__lt=end)
    return {"start":start, "end_exclusive":end,
            "documented_outcomes":dict(outcomes.order_by().values_list("status").annotate(total=Count("pk"))),
            "handovers_presented":handovers.count(),"acknowledged_before_end":handovers.filter(acknowledged__lt=end).count(),
            "incidents_reported":Activity.objects.filter(placement__bed__room__ward__in=wards,kind="incident",created__gte=start,created__lt=end).count()}
