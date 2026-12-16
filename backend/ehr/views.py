from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from .api import ClinicalAPIView

from care.models import Prescription
from care.services import Conflict, audit
from .fhir import collection
from .laboratory import order_summaries
from .medications import ORDER_FIELDS, review_digest
from .inputs import ExportConsentInput, Documentation, Revision
from .models import Encounter, Entry, ExportDecision
from .schema import ActionSchema, Started


from .access import appointment_for, permitted_visits, resolve


def validate(serializer, data):
    obj = serializer(data=data)
    obj.is_valid(raise_exception=True)
    return obj.validated_data


def granted(visit):
    return visit.decisions.order_by("-pk").values_list("granted", flat=True).first() is True


def document(visit, actor):
    patient = actor.effective_role == "patient"
    docs = visit.documents.all()
    if patient:
        docs = docs.filter(patient_visible=True)
    entries = list(
        visit.entries.order_by("pk").values(
            "id",
            "kind",
            "fields",
            "created",
            "corrects_id",
            "reason",
            "author_id",
            "withdrawal__reason",
            "withdrawal__created",
        )
    )
    return {
        "id": visit.pk,
        "started": visit.started,
        "signed": visit.signed,
        "revision": visit.revision,
        "campus": visit.campus.name,
        "doctor": visit.doctor.name,
        "export_allowed": granted(visit),
        "entries": entries,
        "assignments": []
        if patient
        else list(
            visit.nursing_assignments.filter(revoked__isnull=True, expires__gt=timezone.now()).values(
                "id", "nurse__username", "expires"
            )
        ),
        "orders": order_summaries(visit, patient, actor),
        "documents": list(
            docs.order_by("-created").values(
                "id", "title", "digest", "created", "previous_id", "patient_visible"
            )
        ),
        "reviews": list(
            visit.medication_reviews.order_by("-created").values(
                "id",
                "outcome",
                "explanation",
                "author_id",
                "created",
                "reviewed_orders",
                "reported_entries",
            )
        ),
    }


from inpatient.queries import chart_stay


class Chart(ClinicalAPIView):
    @extend_schema(
        responses=OpenApiTypes.OBJECT,
        description="Scoped chart, findings, previous signed visits, and prescription history. See the EHR API contract.",
    )
    @transaction.atomic
    def get(self, request, pk):
        user = request.user
        anchor, current = resolve(user, pk)
        booking = anchor if anchor is not current else None
        campus = booking.slot.location if booking else current.campus
        doctor = booking.slot.doctor if booking else current.doctor
        visits = permitted_visits(user, anchor.patient_id)
        past = visits.filter(signed__isnull=False)
        if current:
            past = past.exclude(pk=current.pk)
        if user.effective_role == "doctor":
            prescriptions = Prescription.objects.for_patient(anchor.patient_id).filter(
                prescriber=user, location_id=user.location_id
            )
        else:
            prescriptions = Prescription.objects.patient_portal(anchor.patient_id)
        findings = Entry.objects.filter(
            encounter__in=visits,
            correction__isnull=True,
            withdrawal__isnull=True,
            kind__in=["allergy", "diagnosis", "medication_history", "problem"],
        ).order_by("-created", "-pk")
        allergy_review = (
            Entry.objects.filter(
                encounter__in=visits,
                kind="allergy_review",
                correction__isnull=True,
                withdrawal__isnull=True,
            )
            .order_by("-created", "-pk")
            .values("fields", "created")
            .first()
        )
        rx_rows = list(prescriptions.order_by("-created").values(*ORDER_FIELDS, "created"))
        finding_rows = list(
            findings.values("id", "kind", "fields", "created", "encounter__appointment_id", "encounter_id")
        )
        digest = review_digest(
            rx_rows, [f["id"] for f in finding_rows if f["kind"] == "medication_history"]
        )
        from radiology.views import visible_reports, report_rows
        radiology = list(report_rows(visible_reports(user).filter(order__encounter=current)).order_by("-created")[:50]) if current else []
        audit(user, "ehr.chart.read", anchor, campus.pk)
        return Response(
            {
                "patient": anchor.patient.get_full_name() or anchor.patient.username,
                "patient_reference": f"CB-{anchor.patient_id:08d}",
                "appointment": str(booking.reference) if booking else None,
                "campus": campus.name,
                "doctor": doctor.name,
                "medication_snapshot": digest
                if current and user.effective_role == "doctor" and not current.signed
                else None,
                "can_open": user.effective_role == "doctor"
                and current is None
                and booking is not None
                and booking.status in ("Confirmed", "Completed")
                and booking.slot.start <= timezone.now(),
                "allergy_review": allergy_review,
                "visit": document(current, user) if current else None,
                "radiology_reports":radiology,
                "inpatient":chart_stay(current) if user.effective_role=="doctor" else None,
                "findings": finding_rows,
                "previous": [
                    {
                        "appointment_id": v.appointment_id,
                        "id": v.pk,
                        "started": v.started,
                        "doctor": v.doctor.name,
                        "campus": v.campus.name,
                    }
                    for v in past.order_by("-started")
                ],
                "prescriptions": rx_rows,
            }
        )


class Start(ClinicalAPIView):
    @extend_schema(request=None, responses={200: Started, 201: Started})
    @transaction.atomic
    def post(self, request, pk):
        if request.user.effective_role != "doctor":
            raise PermissionDenied()
        appt = appointment_for(request.user, pk, lock=True)
        if appt.status not in ("Confirmed", "Completed") or appt.slot.start > timezone.now():
            raise Conflict("A confirmed visit must have started.")
        visit, created = Encounter.objects.get_or_create(
            appointment=appt,
            defaults={
                "slot": appt.slot,
                "opened_by": request.user,
                "patient": appt.patient,
                "campus": appt.slot.location,
                "doctor": appt.slot.doctor,
            },
        )
        if created:
            audit(request.user, "ehr.encounter.open", visit, appt.slot.location_id)
        return Response({"id": visit.pk}, status=201 if created else 200)


class Action(ClinicalAPIView):
    schema = ActionSchema()

    @transaction.atomic
    def post(self, request, pk, action):
        user = request.user
        _, visit = resolve(user, pk, lock=True)
        if visit is None:
            raise NotFound()
        if action == "export":
            if not visit.signed or not granted(visit):
                raise PermissionDenied("Patient authorization for this encounter is required.")
            audit(user, "ehr.export", visit, visit.campus_id)
            return Response(collection(visit), content_type="application/fhir+json")
        if action == "consent":
            if user.effective_role != "patient":
                raise PermissionDenied()
            data = validate(ExportConsentInput, request.data)
        else:
            if user.effective_role != "doctor":
                raise PermissionDenied()
            data = validate(Documentation if action == "entries" else Revision, request.data)
        if data["revision"] != visit.revision:
            raise Conflict("Chart changed. Refresh before saving.")
        if action == "consent":
            ExportDecision.objects.create(encounter=visit, actor=user, granted=data["granted"])
        elif action == "sign":
            if (
                visit.signed
                or not visit.entries.filter(
                    kind="note", withdrawal__isnull=True, correction__isnull=True
                ).exists()
            ):
                raise Conflict("Signing requires an open encounter and a clinical note.")
            visit.signed = timezone.now()
        else:
            kind = data["kind"]
            if visit.signed and kind != "addendum" and "corrects" not in data:
                raise Conflict("Use an addendum or a reasoned correction after signing.")
            if not visit.signed and kind == "addendum":
                raise ValidationError("Sign the encounter before adding an addendum.")
            prior = None
            if "corrects" in data:
                prior = get_object_or_404(
                    visit.entries,
                    pk=data["corrects"],
                    kind=kind,
                    correction__isnull=True,
                    withdrawal__isnull=True,
                )
            entry = Entry.objects.create(
                encounter=visit,
                author=user,
                kind=kind,
                fields=data["fields"],
                corrects=prior,
                reason=data.get("reason", ""),
            )
            audit(user, "ehr.entry.created", entry, visit.campus_id)
        visit.revision += 1
        visit.save(update_fields=["revision", "signed"])
        audit(user, "ehr." + action, visit, visit.campus_id)
        return Response({"revision": visit.revision})
