from django.db import transaction
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from drf_spectacular.types import OpenApiTypes
from rest_framework.pagination import PageNumberPagination
from .api import ClinicalAPIView
from care.services import audit
from .inputs import KINDS
from .models import Entry
from .access import permitted_visits, resolve


class TimelineFilter(serializers.Serializer):
    kind = serializers.ChoiceField(choices=list(KINDS), required=False)
    q = serializers.CharField(max_length=80, required=False, allow_blank=True)


class Timeline(ClinicalAPIView):
    @extend_schema(request=TimelineFilter, responses=OpenApiTypes.OBJECT)
    @transaction.atomic
    def post(self, request, pk):
        anchor, current = resolve(request.user, pk)
        visits = permitted_visits(request.user, anchor.patient_id)
        entries = Entry.objects.filter(encounter__in=visits)
        form = TimelineFilter(data=request.data)
        form.is_valid(raise_exception=True)
        kind = form.validated_data.get("kind", "")
        query = form.validated_data.get("q", "")
        if kind:
            entries = entries.filter(kind=kind)
        if query:
            entries = entries.filter(
                Q(fields__subject__icontains=query)
                | Q(fields__condition__icontains=query)
                | Q(fields__substance__icontains=query)
                | Q(fields__medicine__icontains=query)
                | Q(fields__measurement__icontains=query)
            )
        rows = entries.order_by("-created", "-pk").values(
            "id",
            "kind",
            "fields",
            "created",
            "author_id",
            "encounter__appointment_id",
            "corrects_id",
            "correction__id",
            "withdrawal__reason",
        )
        pages = PageNumberPagination()
        pages.page_size = 20
        page = pages.paginate_queryset(rows, request)
        audit(
            request.user,
            "ehr.timeline.read",
            anchor,
            current.campus_id if current else anchor.slot.location_id,
        )
        return pages.get_paginated_response(page)
