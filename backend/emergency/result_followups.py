"""Diagnostic review responsibility after ED departure."""

from django.db.models import BigIntegerField, Case, Exists, F, OuterRef, Q, Subquery, Value, When
from django.db.models.functions import Cast, Coalesce
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied

from care.models import Doctor, Notification
from .models import DischargeReview, Event, Visit


ACTIONS = {"offer-result-follow-up", "accept-result-follow-up", "close-result-follow-up"}


def followups(unit):
    owned_departure = Event.objects.filter(
        visit_id=OuterRef("pk"), action__in=("record-exceptional-departure", "receive-campus-transfer"),
    ).order_by("-pk")
    review = DischargeReview.objects.filter(
        visit_id=OuterRef("pk"), created__gte=OuterRef("decided")
    ).order_by("-pk")
    accepted = Event.objects.filter(
        visit_id=OuterRef("pk"), action="accept-result-follow-up"
    ).order_by("-pk")
    return (
        Visit.objects.filter(unit_id=unit, departed__isnull=False, encounter__isnull=False)
        .annotate(
            has_departure_owner=Exists(owned_departure),
            original_owner=Case(
                When(
                    Exists(owned_departure),
                    then=Subquery(owned_departure.annotate(
                        owner=Cast("fields__follow_up_owner", BigIntegerField())
                    ).values("owner")[:1]),
                ),
                default=Subquery(review.values("owner_id")[:1]),
                output_field=BigIntegerField(),
            ),
            discharge_review_closed=Subquery(review.values("closed")[:1]),
            acceptance=Subquery(accepted.values("pk")[:1]),
            owner_id=Coalesce(
                Subquery(accepted.annotate(
                    owner=Cast("fields__follow_up_owner", BigIntegerField())
                ).values("owner")[:1]),
                F("original_owner"),
                output_field=BigIntegerField(),
            ),
        )
        .filter(
            Q(has_departure_owner=True) | Q(disposition="discharge", discharge_review_closed=None)
            | Q(disposition="discharge", acceptance__isnull=False),
            original_owner__isnull=False,
        )
        .exclude(events__action="close-result-follow-up")
    )


def offers(unit, recipient):
    latest = (
        Event.objects.filter(visit_id=OuterRef("pk"), action="offer-result-follow-up")
        .order_by("-pk")
        .annotate(recipient_id=Cast("fields__recipient", BigIntegerField()))
    )
    return followups(unit).annotate(
        offer=Subquery(latest.values("pk")[:1]),
        recipient_id=Subquery(latest.values("recipient_id")[:1]),
        sender_id=Subquery(latest.values("actor_id")[:1]),
    ).filter(
        offer__gt=Coalesce(F("acceptance"), Value(0), output_field=BigIntegerField()),
        recipient_id=recipient.pk,
        sender_id=F("owner_id"),
    )


def transition(action, actor, visit, data):
    from .services import Conflict, target_staff

    current = get_object_or_404(followups(visit.unit_id), pk=visit.pk)
    if action == "accept-result-follow-up":
        pending = offers(visit.unit_id, actor).filter(pk=visit.pk, offer=data["event"]).first()
        if pending is None:
            raise Conflict("The latest offer is unavailable for this clinician.")
        return {"follow_up_owner": actor.pk}
    if actor.pk != current.owner_id:
        raise PermissionDenied("Current diagnostic follow-up responsibility is required.")
    if action == "offer-result-follow-up":
        receiver = target_staff(visit.unit, "doctor", data["recipient"])
        if receiver.pk == actor.pk:
            raise Conflict("Select a different clinician.")
        get_object_or_404(Doctor, user=receiver, location_id=actor.location_id)
        Notification.objects.create(
            user=receiver, message="An ED diagnostic follow-up is awaiting your acceptance."
        )
    return {}


def released_results(visit, actor):
    from laboratory.models import LabReport
    from radiology.models import Report

    lab_versions = LabReport.objects.filter(item_id=OuterRef("item_id")).order_by("-version")
    laboratory = LabReport.objects.filter(
        pk=Subquery(lab_versions.values("pk")[:1]),
        item__order__encounter_id=visit.encounter_id,
        item__order__patient_id=visit.patient_id,
        item__order__origin_id=actor.location_id,
        item__status="released",
        released_at__isnull=False,
    ).order_by("-released_at").values(
        "item__name", "version", "released_at", "snapshot__value", "snapshot__unit"
    )[:100]

    imaging_versions = Report.objects.filter(order_id=OuterRef("order_id")).order_by("-version")
    radiology = Report.objects.filter(
        pk=Subquery(imaging_versions.values("pk")[:1]),
        order__encounter_id=visit.encounter_id,
        order__procedure__campus_id=actor.location_id,
        order__state="released",
        signed__isnull=False,
        released__isnull=False,
    ).order_by("-released").values(
        "order__procedure__name", "version", "released", "impression"
    )[:100]
    return {"laboratory": list(laboratory), "radiology": list(radiology)}
