from django.conf import settings
from django.db.models import (
    BigIntegerField, BooleanField, Case, Count, Exists, F, OuterRef, Q, Subquery,
    Value, When,
)
from django.db.models.functions import Cast
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes
from care.models import EMAR_TRAINING_MEDICINE_CODE, AuditEvent, Prescription, User
from . import campus_transfers, consultations, departures, inputs, observations, operations, resuscitation, result_followups, safeguarding
from .models import CapacityDeclaration, Unit, IdentityLink, Event, Placement, Space, SurgeDuty, Visit
from .services import receiving_handovers, CLINICAL, execute, grants, team


def page(request, rows):
    paginator = PageNumberPagination()
    paginator.page_size = 30
    return paginator.get_paginated_response(paginator.paginate_queryset(rows, request))


def list_units(request):
    return grants(request.user).select_related("unit").order_by("unit_id")


class EmergencyView(APIView):
    def finalize_response(self, *args, **kwargs):
        from django.utils.cache import add_never_cache_headers

        response = super().finalize_response(*args, **kwargs)
        add_never_cache_headers(response)
        return response

    def handle_exception(self, exc):
        response = super().handle_exception(exc)
        actor = self.request.user
        if response.status_code in (403, 404) and actor.is_authenticated:
            AuditEvent.objects.create(
                actor=actor,
                location_id=actor.location_id,
                action="ed.access.denied",
                object_type="ed",
                object_id="",
            )
        return response


class Workspace(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(
            {
                "units": [
                    {
                        "id": g.unit_id,
                        "name": g.unit.name,
                        "triage": g.triage and g.expires > timezone.now() and g.unit.demonstration_triage,
                        "campus_transfers": request.user.effective_role == "doctor" and campus_transfers.available(g.unit),
                    }
                    for g in list_units(request)
                ]
                + [
                    {
                        "id": u.pk,
                        "name": u.name,
                        "triage": False,
                        "receiving_only": True,
                    }
                    for u in Unit.objects.filter(
                        pk__in=receiving_handovers(request.user).values(
                            "visit__unit_id"
                        )
                    )
                    .exclude(pk__in=list_units(request).values("unit_id"))
                    .order_by("pk")
                ],
                "role": request.user.effective_role,
                "actor": request.user.pk,
            }
        )


def board_indicators(qs, actor, as_of):
    hidden = Value(None, output_field=BooleanField())
    indicators = {
        "pending_laboratory": hidden,
        "pending_radiology": hidden,
        "pending_consultation": hidden,
        "assigned_observation_task": hidden,
    }
    role = actor.effective_role
    if role not in CLINICAL:
        return qs.annotate(**indicators)
    if role == "doctor":
        from ehr.models import ClinicalOrder
        from laboratory.models import LabOrderItem
        from laboratory.permissions import visible_orders
        from radiology.workflow import scoped as scoped_imaging

        on_team = Q(encounter__doctor__user=actor)
        laboratory = LabOrderItem.objects.filter(
            order__in=visible_orders(actor),
            order__encounter_id=OuterRef("encounter_id"),
            order__patient_id=OuterRef("patient_id"),
            order__origin_id=actor.location_id,
        ).exclude(status__in=["released", "cancelled"])
        imaging = scoped_imaging(actor).filter(
            encounter_id=OuterRef("encounter_id")
        ).exclude(state__in=["released", "cancelled", "rejected", "no_show"])
        consultation = ClinicalOrder.objects.filter(
            encounter_id=OuterRef("encounter_id"),
            encounter__campus_id=actor.location_id,
            kind="referral",
            status__in=["requested", "accepted"],
        )
        indicators.update(
            pending_laboratory=Case(When(on_team, then=Exists(laboratory)), default=hidden),
            pending_radiology=Case(When(on_team, then=Exists(imaging)), default=hidden),
            pending_consultation=Case(When(on_team, then=Exists(consultation)), default=hidden),
        )
    else:
        on_team = Q(nurse=actor) & (
            Q(encounter__isnull=True)
            | Q(
                nursing_assignment__nurse=actor,
                nursing_assignment__revoked=None,
                nursing_assignment__expires__gt=as_of,
            )
        )
    completion = (
        Event.objects.filter(visit_id=OuterRef("visit_id"), action="complete-task")
        .alias(original=Cast("fields__event", BigIntegerField()))
        .filter(original=OuterRef("pk"))
    )
    assigned_tasks = Event.objects.filter(
        visit_id=OuterRef("pk"),
        action="observation-task",
        fields__recipient=actor.pk,
    ).filter(~Exists(completion))
    indicators["assigned_observation_task"] = Case(
        When(on_team, then=Exists(assigned_tasks)), default=hidden
    )
    return qs.annotate(**indicators)


class Board(EmergencyView):
    @extend_schema(
        parameters=[
            OpenApiParameter("area", str, description="Treatment area label from the unit area list."),
            OpenApiParameter("clinician", int, description="Treating physician user ID."),
            OpenApiParameter("nurse", int, description="Assigned nurse user ID."),
            OpenApiParameter("space", int, description="Currently occupied ED space ID."),
            OpenApiParameter("overdue", str, enum=["1"]),
            OpenApiParameter("priority", str, enum=["1", "2", "3", "unassessed"]),
            OpenApiParameter("mine", str, enum=["1"]),
            OpenApiParameter("boarding", str, enum=["1"]),
        ],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request, unit):
        get_object_or_404(list_units(request), unit_id=unit)
        if request.user.effective_role == "housekeeping":
            raise PermissionDenied()
        as_of = timezone.now()
        qs = Visit.objects.filter(unit_id=unit, departed=None)
        for param, field in [
            ("clinician", "encounter__doctor__user_id"),
            ("nurse", "nurse_id"),
            ("space", "placement__space_id"),
        ]:
            raw = request.query_params.get(param)
            if raw:
                if not raw.isascii() or not raw.isdecimal() or len(raw) > 18:
                    raise ValidationError("Invalid filter identifier.")
                qs = qs.filter(
                    **{
                        field: int(raw),
                        **({"placement__ended": None} if param == "space" else {}),
                    }
                )
        area = request.query_params.get("area")
        if area:
            if len(area) > Space._meta.get_field("area").max_length:
                raise ValidationError("Invalid treatment area.")
            qs = qs.filter(placement__space__area=area, placement__ended=None)
        if request.query_params.get("overdue") == "1":
            qs = qs.filter(reassess_at__lte=as_of)
        category = request.query_params.get("priority")
        if category in ("1", "2", "3"):
            qs = qs.filter(rank=int(category))
        elif category == "unassessed":
            qs = qs.filter(rank__isnull=True)
        if request.query_params.get("mine") == "1":
            qs = qs.filter(
                Q(nurse=request.user) | Q(encounter__doctor__user=request.user)
            )
        if request.query_params.get("boarding") == "1":
            qs = qs.filter(disposition="admission")
        current_placement = Placement.objects.filter(visit=OuterRef("pk"), ended=None)
        qs = qs.annotate(
            verified_link=Exists(
                IdentityLink.objects.filter(visit=OuterRef("pk"), revoked_at=None)
            ),
            identity_review=Subquery(
                Event.objects.filter(
                    visit=OuterRef("pk"),
                    action="review-link",
                    pk__gt=Subquery(
                        Event.objects.filter(
                            visit=OuterRef("visit_id"), action="link-identity"
                        )
                        .order_by("-pk")
                        .values("pk")[:1]
                    ),
                )
                .order_by("-pk")
                .values("pk")[:1]
            ),
            space=Subquery(current_placement.values("space__label")[:1]),
            area=Subquery(current_placement.values("space__area")[:1]),
        ).order_by(F("rank").asc(nulls_last=True), "arrived", "pk")
        response = page(
            request,
            board_indicators(qs, request.user, as_of).values(
                "id",
                "patient_id",
                "temporary",
                "verified_link",
                "identity_review",
                "reassess_at",
                "arrived",
                "source",
                "rank",
                "space",
                "area",
                "disposition",
                "decided",
                "revision",
                "nurse_id",
                "encounter__doctor__user_id",
                "pending_laboratory",
                "pending_radiology",
                "pending_consultation",
                "assigned_observation_task",
            ),
        )
        response.data["as_of"] = as_of
        return response


class Directory(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, resource):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        if resource in ("campus-transfer-options", "campus-transfers"):
            if request.user.effective_role != "doctor":
                raise PermissionDenied()
            if resource == "campus-transfer-options":
                rows = campus_transfers.eligible_receivers(grant.unit).order_by(
                    "unit__department__location__name", "unit_id", "user__username",
                ).values(
                    "id", "user__username", "unit__name", "unit__department__location__name",
                )
                return page(request, rows)
            result = page(request, campus_transfers.visible(request.user, grant.unit))
            result.data["results"] = [campus_transfers.display(row, request.user) for row in result.data["results"]]
            AuditEvent.objects.create(
                actor=request.user, location_id=request.user.location_id,
                action="ed.campus-transfer.read", object_type="ed.unit", object_id=str(unit),
            )
            return result
        if resource in ("result-followups", "result-followup-offers"):
            if request.user.effective_role != "doctor":
                raise PermissionDenied()
            if resource == "result-followup-offers":
                qs = result_followups.offers(unit, request.user).order_by("-offer").values(
                    "id", "patient_id", "departed", "revision", "offer",
                )
            else:
                qs = result_followups.followups(unit).filter(owner_id=request.user.pk).order_by(
                    "-departed", "-pk"
                ).values("id", "patient_id", "departed", "revision")
        elif resource == "followups":
            from .models import DischargeReview

            if request.user.effective_role != "doctor":
                raise PermissionDenied()
            latest = (
                DischargeReview.objects.filter(visit_id=OuterRef("visit_id"))
                .order_by("-pk")
                .values("pk")[:1]
            )
            qs = (
                DischargeReview.objects.filter(
                    pk=Subquery(latest),
                    owner=request.user,
                    visit__unit_id=unit,
                    visit__departed__isnull=False,
                    visit__disposition="discharge",
                    created__gte=F("visit__decided"),
                    closed=None,
                )
                .order_by("created")
                .values("id", "visit_id", "visit__patient_id", "outstanding", "created")
            )
        elif resource == "departures":
            if request.user.effective_role not in {"doctor", "ward_manager"}:
                raise PermissionDenied()
            qs = departures.records(unit, request.user).order_by("-visit__departed", "-pk").values(
                "id", "action", "visit_id", "visit__patient_id", "visit__revision",
                "visit__departed", "effective_at", "departure_kind", "correction_event",
            )
        elif resource == "exceptional-departures":
            if request.user.effective_role != "doctor":
                raise PermissionDenied()
            qs = (
                Event.objects.filter(
                    action="record-exceptional-departure",
                    visit__unit_id=unit,
                    visit__encounter__doctor__user=request.user,
                    visit__departed__isnull=False,
                    fields__follow_up_owner=request.user.pk,
                )
                .order_by("-visit__departed", "-pk")
            )
            qs = departures.with_corrections(qs).values(
                "visit_id", "visit__patient_id", "effective_at", "fields__kind",
                "visit__departed", "departure_kind", "correction_event",
            )
        elif resource in {"capacity", "surge-staffing", "surge-candidates"}:
            if request.user.effective_role != "ward_manager":
                raise PermissionDenied()
            if resource == "capacity":
                qs = CapacityDeclaration.objects.filter(unit_id=unit).annotate(
                    temporary_bays=Count("bays"),
                    active=Case(When(expires__gt=timezone.now(), finished=None, then=True), default=False),
                ).order_by("-pk").values(
                    "id", "staffed_bays", "temporary_bays", "opened", "expires", "active",
                    "opened_by_id", "reason", "finished", "finished_by_id", "finish_reason",
                )
            elif resource == "surge-staffing":
                qs = SurgeDuty.objects.filter(appointment__unit_id=unit).annotate(
                    active=Case(When(expires__gt=timezone.now(), finished=None, then=True), default=False),
                ).order_by("-pk").values(
                    "id", "appointment__user__username", "opened", "expires", "active",
                    "granted_by_id", "reason", "finished", "finished_by_id", "finish_reason",
                )
            else:
                qs = operations.eligible_staff(grant.unit).order_by("username").values("id", "username", "role")
        elif resource == "spaces":
            qs = Space.objects.filter(unit_id=unit).annotate(
                usable=Case(When(operations.usable_spaces(timezone.now()), then=True), default=False),
            ).order_by("label").values(
                "id", "label", "area", "status", "cleaner_id", "usable", "temporary_capacity_id",
            )
            if request.query_params.get("assignable") == "1":
                qs = qs.filter(status="available", usable=True)
        elif resource == "areas" and request.user.effective_role != "housekeeping":
            qs = (
                Space.objects.filter(unit_id=unit)
                .exclude(area="")
                .order_by("area")
                .values("area")
                .annotate(id=F("area"), label=F("area"))
                .values("id", "label")
                .distinct()
            )
        elif resource == "staff" and request.user.effective_role != "housekeeping":
            qs = User.objects.filter(
                pk__in=operations.active_duties(unit).values("user_id"),
                is_active=True,
                is_superuser=False,
                role__in=CLINICAL
                | (
                    {"housekeeping"}
                    if request.user.effective_role == "ward_manager"
                    else set()
                ),
                location_id=grant.unit.department.location_id,
            )
            role = request.query_params.get("role")
            if role:
                qs = qs.filter(role=role)
            qs = qs.order_by("username").values("id", "username", "role")
        else:
            raise PermissionDenied()
        return page(request, qs)


class Detail(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, pk):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        visit = get_object_or_404(Visit, unit_id=unit, pk=pk)
        if not team(request.user, visit):
            raise PermissionDenied()
        if visit.departed and (
            request.user.effective_role != "doctor"
            or not visit.events.filter(
                action="record-exceptional-departure",
                fields__follow_up_owner=request.user.pk,
            ).exists()
        ):
            raise PermissionDenied()
        AuditEvent.objects.create(
            actor=request.user,
            location_id=grant.unit.department.location_id,
            action="ed.read",
            object_type="ed.visit",
            object_id=str(pk),
        )
        events = page(
            request,
            visit.events.exclude(action__in=resuscitation.ACTIONS).order_by("-id").values(
                "id",
                "actor_id",
                "action",
                "fields",
                "recorded",
                "actor_role",
                "effective_at",
                "request_key",
            ),
        )
        from ehr.models import Entry

        recorded = Entry.objects.filter(
            encounter_id=visit.encounter_id,
            kind__in=[
                "vital",
                "blood_pressure",
                "nursing_note",
                "allergy_review",
                "allergy",
            ],
            withdrawal__isnull=True,
            correction__isnull=True,
        ).order_by("-pk")
        from django.core.paginator import Paginator

        history = Paginator(
            recorded.values("id", "kind", "fields", "created", "author_id"), 30
        )
        raw = request.query_params.get("history_page", "1")
        if (
            not raw.isascii()
            or not raw.isdecimal()
            or len(raw) > 9
            or not 1 <= int(raw) <= history.num_pages
        ):
            raise ValidationError("Invalid clinical history page.")
        selected = history.page(int(raw))
        events.data.update(
            clinical_entries=list(selected.object_list),
            history_page=selected.number,
            history_pages=history.num_pages,
            history_count=history.count,
        )
        if request.user.effective_role == "doctor" and campus_transfers.available(visit.unit):
            events.data["active_campus_transfer"] = visit.campus_transfers.filter(state__in=campus_transfers.ACTIVE).exists()
        incoming = getattr(visit, "incoming_campus_transfer", None)
        if incoming is not None:
            events.data["received_campus_handover"] = incoming.summary
        if safeguarding.eligible(request.user):
            events.data["safeguarding_available"] = True
        events.data["observation_trends"] = observations.trends(visit)
        period = observations.active_period(visit) if not visit.departed else None
        events.data["observation_period_open"] = period is not None
        events.data["observation_plan"] = observations.current_plan(visit, period) if period else None
        if request.user.effective_role == "doctor" and not visit.departed:
            events.data["consultations"] = consultations.worklist(visit, timezone.now())
        from laboratory.models import LabOrderItem
        from laboratory.permissions import visible_orders

        events.data["laboratory"] = []
        if visit.encounter_id and request.user.effective_role == "doctor":
            items = (
                LabOrderItem.objects.filter(
                    order__in=visible_orders(request.user),
                    order__encounter=visit.encounter,
                    order__patient_id=visit.patient_id,
                    order__origin_id=request.user.location_id,
                )
                .prefetch_related("reports", "specimens", "critical_events")
                .order_by("-pk")[:30]
            )
            for item in items:
                latest = max(item.reports.all(), key=lambda r: r.version, default=None)
                released = latest and latest.released_at and item.status == "released"
                events.data["laboratory"].append(
                    {
                        "test": item.name,
                        "status": item.status,
                        "specimens": [x.status for x in item.specimens.all()],
                        "released_value": latest.snapshot["value"]
                        if released
                        else None,
                        "unit": latest.snapshot["unit"] if released else None,
                        "critical_pending": any(
                            x.recipient_id == request.user.pk
                            and x.acknowledged_at is None
                            for x in item.critical_events.all()
                        ),
                    }
                )
        if settings.NURSING_EMAR_DEMO and not visit.departed and visit.encounter_id:
            if request.user.effective_role == "doctor":
                events.data["ed_prescriptions"] = list(
                    Prescription.objects.filter(
                        ed_visit=visit, prescriber=request.user,
                        medicine__code=EMAR_TRAINING_MEDICINE_CODE,
                    ).order_by("-pk").values(
                        "id", "medicine__name", "quantity", "dispensed_quantity", "status", "order__id",
                    )[:50]
                )
            elif request.user.effective_role == "nurse":
                from nursing.bedside import ed_medication_work
                from nursing.services import credentialed

                if credentialed(request.user, "assignment") and credentialed(request.user, "emar"):
                    events.data["ed_medications"] = ed_medication_work(visit, request.user)
        events.data.update(
            {
                "complaint": visit.complaint,
                "ed_emar_demo": settings.NURSING_EMAR_DEMO and visit.departed is None,
                "patient": visit.patient_id,
                "encounter": visit.encounter_id,
                "revision": visit.revision,
                "nursing_assignment": visit.nursing_assignment_id,
                "ehr_revision": visit.encounter.revision
                if visit.encounter_id
                else None,
            }
        )
        return events


class SafeguardingDocumentation(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, pk):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        if not safeguarding.eligible(request.user):
            raise PermissionDenied()
        visit = get_object_or_404(Visit, unit_id=unit, pk=pk)
        safeguarding.require_access(request.user, visit)
        AuditEvent.objects.create(
            actor=request.user,
            location_id=grant.unit.department.location_id,
            action="ed.safeguarding.read",
            object_type="ed.visit",
            object_id=str(pk),
        )
        return page(request, visit.safeguarding_records.order_by("-pk").values(
            "id", "author_id", "author_role", "category", "detail", "amends_id", "recorded",
        ))


class ResuscitationTimeline(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, pk):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        visit = get_object_or_404(Visit, unit_id=unit, pk=pk)
        if not team(request.user, visit):
            raise PermissionDenied()
        AuditEvent.objects.create(
            actor=request.user,
            location_id=grant.unit.department.location_id,
            action="ed.resuscitation.read",
            object_type="ed.visit",
            object_id=str(pk),
        )
        rows = visit.events.filter(action__in=resuscitation.ACTIONS).order_by("-effective_at", "-pk")
        result = page(request, rows.values("id", "action", "actor_id", "actor_role", "recorded", "effective_at", "fields"))
        result.data.update(open=resuscitation.is_open(visit), active_visit=visit.departed is None, revision=visit.revision)
        return result


class DiagnosticFollowUp(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, pk):
        get_object_or_404(list_units(request), unit_id=unit)
        if request.user.effective_role != "doctor":
            raise PermissionDenied()
        visit = get_object_or_404(
            result_followups.followups(unit), pk=pk, owner_id=request.user.pk
        )
        AuditEvent.objects.create(
            actor=request.user,
            location_id=request.user.location_id,
            action="ed.read.result_follow_up",
            object_type="ed.visit",
            object_id=str(visit.pk),
        )
        return Response(result_followups.released_results(visit, request.user))


class Inbox(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit):
        receiving_only = not list_units(request).filter(unit_id=unit).exists()
        if request.user.effective_role not in CLINICAL | {"ward_manager"}:
            raise PermissionDenied()
        qs = Event.objects.filter(
            visit__unit_id=unit,
            visit__departed=None,
            action__in=[
                "handover",
                "escalate",
                "ward-handover",
                "observation-task",
                "offer-coverage",
                "escalate-consultation",
            ],
            fields__recipient=request.user.pk,
        )
        from django.db.models import Exists
        from django.db.models.functions import Cast
        from django.db.models import IntegerField

        if receiving_only:
            qs = qs.filter(pk__in=receiving_handovers(request.user).values("pk"))
        latest_offer = (
            Event.objects.filter(visit_id=OuterRef("visit_id"), action="offer-coverage")
            .order_by("-pk")
            .values("pk")[:1]
        )
        qs = qs.filter(~Q(action="offer-coverage") | Q(pk=Subquery(latest_offer)))
        acknowledged = (
            Event.objects.filter(
                action__in=["acknowledge", "complete-task", "accept-coverage"],
                visit_id=OuterRef("visit_id"),
            )
            .annotate(original=Cast("fields__event", IntegerField()))
            .filter(original=OuterRef("pk"))
        )
        return page(
            request,
            qs.filter(~Exists(acknowledged))
            .order_by("-pk")
            .values(
                "id",
                "visit_id",
                "visit__revision",
                "action",
                "fields",
                "recorded",
                "actor_id",
            ),
        )


class Report(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        if request.user.effective_role != "ward_manager":
            raise PermissionDenied()
        qs = Visit.objects.filter(unit_id=unit, departed=None)
        from .reporting import activity, comparison_campuses, current_workload

        return Response(
            {
                "activity": activity(request.query_params, unit),
                "comparison_available": comparison_campuses(request.user).count() >= 2,
                "as_of": timezone.now(),
                "present": qs.count(),
                "awaiting_triage": qs.filter(rank=None).count(),
                "workload": current_workload(qs, grant.unit.department.location_id),
                "boarding": qs.filter(disposition="admission").count(),
                "usable_bays": Space.objects.filter(unit_id=unit).filter(operations.usable_spaces(timezone.now())).count(),
                "declared_staffed_bays": operations.active_capacity(unit, timezone.now()).values_list("staffed_bays", flat=True).first(),
                "spaces": list(
                    Space.objects.filter(unit_id=unit)
                    .values("status")
                    .annotate(count=Count("pk"))
                ),
            }
        )


class CampusComparison(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit):
        from .reporting import campus_comparison, comparison_campuses

        grant = get_object_or_404(list_units(request), unit_id=unit)
        campuses = list(comparison_campuses(request.user))
        if len(campuses) < 2:
            raise PermissionDenied()
        AuditEvent.objects.create(
            actor=request.user, location_id=grant.unit.department.location_id,
            action="ed.campus-comparison.read", object_type="ed.unit", object_id=str(unit),
        )
        return Response(campus_comparison([campus.pk for campus in campuses], campuses))


def command_view(action):
    schema = inputs.SCHEMAS[action]

    class Command(EmergencyView):
        @extend_schema(
            request=schema,
            responses=OpenApiTypes.OBJECT,
            operation_id="emergency_" + action.replace("-", "_"),
        )
        def post(self, request):
            serializer = schema(data=request.data)
            serializer.is_valid(raise_exception=True)
            return Response(execute(request.user, action, serializer.validated_data))

    return Command.as_view()
