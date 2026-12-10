from django.db import transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from .api import ClinicalAPIView
from care.models import Doctor, User
from care.services import Conflict, audit
from .models import Encounter, VisitRequest
from .views import validate


class IntakeInput(serializers.Serializer):
    doctor = serializers.IntegerField(min_value=1)
    reason = serializers.CharField(max_length=300)
    request_key = serializers.UUIDField()


class VisitRequests(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        user = request.user
        qs = VisitRequest.objects.select_related("doctor", "patient", "encounter").order_by("-pk")
        if user.effective_role == "patient":
            qs = qs.filter(patient=user)
        elif user.effective_role == "doctor" and user.location_id:
            qs = qs.filter(doctor__user=user, campus_id=user.location_id)
        else:
            raise PermissionDenied()
        pages = PageNumberPagination()
        pages.page_size = 20
        rows = []
        for r in pages.paginate_queryset(qs, request):
            visible = r.encounter_id and (user.effective_role == "doctor" or r.encounter.signed is not None)
            rows.append(
                {
                    "id": r.pk,
                    "patient": r.patient.get_full_name() or r.patient.username,
                    "patient_reference": f"CB-{r.patient_id:08d}",
                    "doctor": r.doctor.name,
                    "reason": r.reason,
                    "status": r.status,
                    "encounter": r.encounter_id if visible else None,
                }
            )
        audit(user, "ehr.intake.list", user, user.location_id)
        return pages.get_paginated_response(rows)

    @extend_schema(request=IntakeInput, responses={200: OpenApiTypes.OBJECT, 201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request):
        if request.user.effective_role != "patient":
            raise PermissionDenied()
        data = validate(IntakeInput, request.data)
        patient = User.objects.select_for_update().get(pk=request.user.pk)
        prev = VisitRequest.objects.filter(patient=patient, request_key=data["request_key"]).first()
        if prev:
            if prev.doctor_id != data["doctor"] or prev.reason != data["reason"]:
                raise Conflict("Request key already used.")
            return Response({"id": prev.pk})
        doctor = get_object_or_404(
            Doctor, pk=data["doctor"], user__role="doctor", user__is_active=True, user__is_superuser=False
        )
        if doctor.user.location_id != doctor.location_id:
            raise Conflict("Clinician campus assignment is unavailable.")
        item = VisitRequest.objects.create(
            patient=patient,
            doctor=doctor,
            campus=doctor.location,
            reason=data["reason"],
            request_key=data["request_key"],
        )
        audit(patient, "ehr.intake.request", item, item.campus_id)
        return Response({"id": item.pk}, status=201)


class IntakeDecision(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["accept", "decline", "withdraw"])


class Decide(ClinicalAPIView):
    @extend_schema(request=IntakeDecision, responses=OpenApiTypes.OBJECT)
    @transaction.atomic
    def post(self, request, request_id):
        user = request.user
        decision = validate(IntakeDecision, request.data)["decision"]
        qs = VisitRequest.objects.select_for_update()
        if decision == "withdraw" and user.effective_role == "patient":
            item = get_object_or_404(qs, pk=request_id, patient=user)
        elif decision != "withdraw" and user.effective_role == "doctor" and user.location_id:
            item = get_object_or_404(qs, pk=request_id, doctor__user=user, campus_id=user.location_id)
        else:
            raise PermissionDenied()
        if item.status != "pending":
            raise Conflict("This request has already been processed.")
        item.status = {"accept": "accepted", "withdraw": "withdrawn", "decline": "declined"}[decision]
        if decision == "accept":
            item.encounter = Encounter.objects.create(
                patient=item.patient, doctor=item.doctor, campus=item.campus, opened_by=user
            )
        item.save(update_fields=["encounter", "status"])
        audit(user, "ehr.intake." + decision, item, item.campus_id)
        return Response({"status": item.status, "encounter": item.encounter_id})


class AvailableDoctors(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        from django.db.models import F

        if request.user.effective_role != "patient":
            raise PermissionDenied()
        qs = Doctor.objects.filter(
            user__role="doctor",
            user__is_active=True,
            user__is_superuser=False,
            user__location_id=F("location_id"),
        ).order_by("name", "pk")
        term = request.query_params.get("search", "").strip()[:100]
        if term:
            qs = qs.filter(name__icontains=term)
        page = PageNumberPagination()
        page.page_size = 20
        return page.get_paginated_response(
            page.paginate_queryset(qs.values("id", "name", "location__name"), request)
        )
