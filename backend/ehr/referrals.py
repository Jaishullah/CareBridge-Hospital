from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from care.models import Doctor
from care.services import Conflict, audit
from .api import ClinicalAPIView
from .models import Encounter, ClinicalOrder, OrderEvent
from .views import validate


def require_doctor(user):
    if user.effective_role != "doctor" or not user.location_id:
        raise PermissionDenied()


def candidates(user):
    require_doctor(user)
    return Doctor.objects.filter(
        location_id=user.location_id,
        user__role="doctor",
        user__is_active=True,
        user__is_superuser=False,
        user__location_id=F("location_id"),
    ).exclude(user=user)


class Candidates(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        qs = candidates(request.user).order_by("name", "pk").values("id", "name", "department__name")
        page = PageNumberPagination()
        page.page_size = 20
        return page.get_paginated_response(page.paginate_queryset(qs, request))


def received(user):
    require_doctor(user)
    return ClinicalOrder.objects.filter(
        kind="referral",
        recipient__user=user,
        recipient__location_id=user.location_id,
        encounter__campus_id=user.location_id,
    ).exclude(status="draft")


class Inbox(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        qs = received(request.user).order_by("-created").select_related("encounter__patient")
        page = PageNumberPagination()
        page.page_size = 20
        rows = []
        for order in page.paginate_queryset(qs, request):
            patient = order.encounter.patient
            rows.append(
                {
                    "id": order.pk,
                    "patient": patient.get_full_name() or patient.username,
                    "patient_reference": f"CB-{patient.pk:08d}",
                    "request": order.request,
                    "priority": order.priority,
                    "status": order.status,
                }
            )
        audit(request.user, "ehr.referrals.read", request.user, request.user.location_id)
        return page.get_paginated_response(rows)


class Handover(serializers.Serializer):
    status = serializers.ChoiceField(choices=["accepted", "declined", "completed"])
    reason = serializers.CharField(max_length=300)


class Respond(ClinicalAPIView):
    @extend_schema(request=Handover, responses=OpenApiTypes.OBJECT)
    @transaction.atomic
    def post(self, request, order_id):
        data = validate(Handover, request.data)
        initial = get_object_or_404(received(request.user), pk=order_id)
        visit = Encounter.objects.select_for_update().get(pk=initial.encounter_id)
        order = get_object_or_404(received(request.user).select_for_update(of=("self",)), pk=order_id)
        permitted = {"requested": {"accepted", "declined"}, "accepted": {"completed"}}
        if data["status"] not in permitted.get(order.status, set()):
            raise Conflict("Referral has changed. Refresh the inbox.")
        order.status = data["status"]
        order.save(update_fields=["status"])
        OrderEvent.objects.create(
            order=order, actor=request.user, status=order.status, reason=data["reason"]
        )
        visit.revision += 1
        visit.save(update_fields=["revision"])
        audit(request.user, "ehr.referral." + order.status, order, visit.campus_id)
        return Response({"status": order.status})
