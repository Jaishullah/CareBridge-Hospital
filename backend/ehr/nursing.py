from datetime import timedelta
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .api import ClinicalAPIView

from care.models import User
from care.services import Conflict, audit
from .inputs import ClinicalText, Revision, Vital
from .models import Encounter, Entry, NursingAssignment
from .views import validate
from .workflows import check_revision, saved, scoped_visit


class AssignInput(Revision):
    nurse = serializers.IntegerField(min_value=1)
    hours = serializers.IntegerField(min_value=1, max_value=24)


class Assign(ClinicalAPIView):
    @extend_schema(request=AssignInput, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk):
        visit = scoped_visit(request, pk, write=True)
        data = validate(AssignInput, request.data)
        check_revision(visit, data)
        if visit.signed:
            raise Conflict("Encounter is signed.")
        nurse = get_object_or_404(
            User,
            pk=data["nurse"],
            role="nurse",
            location_id=visit.campus_id,
            is_active=True,
            is_superuser=False,
        )
        now = timezone.now()
        if visit.nursing_assignments.filter(nurse=nurse, expires__gt=now, revoked__isnull=True).exists():
            raise Conflict("An active assignment already exists.")
        assignment = NursingAssignment.objects.create(
            encounter=visit,
            nurse=nurse,
            assigned_by=request.user,
            expires=now + timedelta(hours=data["hours"]),
        )
        return saved(request, visit, "ehr.nurse.assign", assignment)


class Revoke(ClinicalAPIView):
    @extend_schema(request=Revision, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk, assignment_id):
        visit = scoped_visit(request, pk, write=True)
        check_revision(visit, validate(Revision, request.data))
        item = get_object_or_404(visit.nursing_assignments, pk=assignment_id, revoked__isnull=True)
        item.revoked = timezone.now()
        item.save(update_fields=["revoked"])
        return saved(request, visit, "ehr.nurse.revoke", item)


def active(user):
    if user.effective_role != "nurse" or not user.location_id:
        raise PermissionDenied()
    qs = NursingAssignment.objects.filter(
        nurse=user,
        nurse__location_id=user.location_id,
        encounter__campus_id=user.location_id,
        encounter__signed__isnull=True,
        expires__gt=timezone.now(),
        revoked__isnull=True,
    )

    from nursing.models import Profile,Duty
    from nursing.services import active as active_placements
    from emergency.services import grants
    from django.db.models import Q
    from emergency.models import Visit
    ed = Q(pk__in=Visit.objects.exclude(nursing_assignment=None).values("nursing_assignment_id"), encounter__visit__unit_id__in=grants(user).values("unit_id"),
           encounter__visit__nurse=user, encounter__visit__departed=None)
    ordinary = ~Q(pk__in=Visit.objects.exclude(nursing_assignment=None).values("nursing_assignment_id"))
    if Profile.objects.filter(user=user).exists():
        ordinary &= Q(pk__in=Duty.objects.filter(shift__nurse=user,link__placement__in=active_placements(user)).values("link__ehr_assignment_id"))
    qs = qs.filter(ordinary | ed)
    return qs


class Worklist(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    @transaction.atomic
    def get(self, request):
        qs = active(request.user).select_related("encounter__patient").order_by("expires")
        rows = []
        for a in qs:
            visit = a.encounter
            patient = visit.patient
            rows.append(
                {
                    "id": a.pk,
                    "patient": patient.get_full_name() or patient.username,
                    "patient_reference": f"CB-{patient.pk:08d}",
                    "expires": a.expires,
                    "inpatient_tasks":list(visit.entries.filter(kind="plan",withdrawal__isnull=True)
                                          .exclude(correction__isnull=False).values("id","fields")[:50]) if
                    visit.request_set.filter(status="admitted").exists() else [],
                    "revision": visit.revision,
                }
            )
        audit(request.user, "ehr.nurse.worklist", request.user, request.user.location_id)
        return Response({"results": rows})


class NursingInput(Revision):
    kind = serializers.ChoiceField(choices=["nursing_note", "vital"])
    fields = serializers.DictField()


class Record(ClinicalAPIView):
    @extend_schema(request=NursingInput, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, assignment_id):
        first = get_object_or_404(active(request.user), pk=assignment_id)
        visit = get_object_or_404(Encounter.objects.select_for_update(), pk=first.encounter_id)
        get_object_or_404(active(request.user), pk=assignment_id)
        data = validate(NursingInput, request.data)
        check_revision(visit, data)
        from nursing.models import Profile
        from nursing.services import credentialed
        if Profile.objects.filter(user=request.user).exists() and not credentialed(request.user,"observation" if data["kind"]=="vital" else "note"):
            raise PermissionDenied("Current nursing competency required.")
        fields = validate(Vital if data["kind"] == "vital" else ClinicalText, data["fields"])
        entry = Entry.objects.create(encounter=visit, author=request.user, kind=data["kind"], fields=fields)
        return saved(request, visit, "ehr.nurse.record", entry)


class AvailableNurses(ClinicalAPIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, pk):
        if request.user.effective_role != "doctor":
            raise PermissionDenied()
        visit = scoped_visit(request, pk)
        from rest_framework.pagination import PageNumberPagination

        page = PageNumberPagination()
        page.page_size = 20
        nurses = (
            User.objects.filter(
                role="nurse", is_active=True, is_superuser=False, location_id=visit.campus_id
            )
            .order_by("username")
            .values("id", "username", "first_name", "last_name")
        )
        return page.get_paginated_response(page.paginate_queryset(nurses, request))
