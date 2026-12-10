from django.db.models import Count, Exists, F, Q, Subquery, OuterRef
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiTypes
from care.models import AuditEvent, User
from . import inputs
from .models import Unit, IdentityLink, Event, Placement, Space, Visit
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
                        "triage": g.triage and g.unit.demonstration_triage,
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


class Board(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit):
        get_object_or_404(list_units(request), unit_id=unit)
        if request.user.effective_role == "housekeeping":
            raise PermissionDenied()
        qs = Visit.objects.filter(unit_id=unit, departed=None)
        for param, field in [
            ("clinician", "encounter__doctor__user_id"),
            ("space", "placement__space_id"),
        ]:
            raw = request.query_params.get(param)
            if raw:
                from rest_framework.exceptions import ValidationError

                if not raw.isascii() or not raw.isdecimal() or len(raw) > 18:
                    raise ValidationError("Invalid filter identifier.")
                qs = qs.filter(
                    **{
                        field: int(raw),
                        **({"placement__ended": None} if param == "space" else {}),
                    }
                )
        if request.query_params.get("overdue") == "1":
            qs = qs.filter(reassess_at__lte=timezone.now())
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
            space=Subquery(
                Placement.objects.filter(visit=OuterRef("pk"), ended=None).values(
                    "space__label"
                )[:1]
            ),
        ).order_by(F("rank").asc(nulls_last=True), "arrived", "pk")
        return page(
            request,
            qs.values(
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
                "disposition",
                "decided",
                "revision",
                "nurse_id",
                "encounter__doctor__user_id",
            ),
        )


class Directory(EmergencyView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, unit, resource):
        grant = get_object_or_404(list_units(request), unit_id=unit)
        if resource == "followups":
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
        elif resource == "spaces":
            qs = (
                Space.objects.filter(unit_id=unit)
                .order_by("label")
                .values("id", "label", "status", "cleaner_id")
            )
        elif resource == "staff" and request.user.effective_role != "housekeeping":
            qs = User.objects.filter(
                ed_grants__unit_id=unit,
                ed_grants__expires__gt=timezone.now(),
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
        if not team(request.user, visit) or visit.departed:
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
            visit.events.order_by("-id").values(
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
        from rest_framework.exceptions import ValidationError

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
        events.data.update(
            {
                "complaint": visit.complaint,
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
        get_object_or_404(list_units(request), unit_id=unit)
        if request.user.effective_role != "ward_manager":
            raise PermissionDenied()
        qs = Visit.objects.filter(unit_id=unit, departed=None)
        from .reporting import activity

        return Response(
            {
                "activity": activity(request.query_params, unit),
                "as_of": timezone.now(),
                "present": qs.count(),
                "awaiting_triage": qs.filter(rank=None).count(),
                "boarding": qs.filter(disposition="admission").count(),
                "spaces": list(
                    Space.objects.filter(unit_id=unit)
                    .values("status")
                    .annotate(count=Count("pk"))
                ),
            }
        )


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
