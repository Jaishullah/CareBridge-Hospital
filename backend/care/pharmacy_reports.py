"""Read-only, campus-scoped pharmacy operating reports. Do not expose clinical notes."""
from datetime import timedelta

from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, serializers
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response

from pharmacy_ops.models import Purchase, Transfer
from .models import HospitalLocation, PharmacyEvent, PharmacyLot, Prescription
from .pagination import Pagination


class RecentMovement(serializers.Serializer):
    created = serializers.DateTimeField()
    kind = serializers.CharField()
    delta = serializers.IntegerField()
    medicine = serializers.CharField()
    batch = serializers.CharField()
    campus = serializers.CharField()


class PharmacyDashboardData(serializers.Serializer):
    as_of = serializers.DateTimeField()
    open_prescriptions = serializers.IntegerField()
    awaiting_verification = serializers.IntegerField()
    dispensing_queue = serializers.IntegerField()
    available_lines = serializers.IntegerField()
    low_stock_lines = serializers.IntegerField()
    near_expiry_lots = serializers.IntegerField()
    expired_lots = serializers.IntegerField()
    held_lots = serializers.IntegerField()
    recalled_lots = serializers.IntegerField()
    pending_transfers = serializers.IntegerField()
    recent_movements = RecentMovement(many=True)


class ReportRow(serializers.Serializer):
    campus = serializers.CharField()
    item = serializers.CharField()
    detail = serializers.CharField()
    quantity = serializers.IntegerField()
    unit = serializers.CharField()
    status = serializers.CharField()


class ReportPage(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = ReportRow(many=True)


class CampusParameter(serializers.Serializer):
    campus = serializers.IntegerField(min_value=1, required=False)


def reporting_campus(request):
    user = request.user
    role = user.effective_role
    if role != "system_admin" and (
        role not in ("admin", "pharmacist", "pharmacy_tech", "pharmacy_manager") or not user.location_id
    ):
        raise PermissionDenied("Pharmacy operational access is required.")
    params = CampusParameter(data=request.query_params)
    params.is_valid(raise_exception=True)
    selected = params.validated_data.get("campus")
    if role == "system_admin":
        if selected is not None:
            get_object_or_404(HospitalLocation.objects.only("pk"), pk=selected)
        return selected
    if selected is not None and selected != user.location_id:
        raise PermissionDenied("This campus is outside your assigned scope.")
    return user.location_id


def scoped(queryset, campus, campus_field="location_id"):
    if campus is None:
        return queryset
    return queryset.filter(**{campus_field: campus})


def lines(lots, today):
    """One stocking line per previously stocked medicine and campus, across stores."""
    usable = Q(expiry__gte=today, held=False, recalled=False)
    return lots.values(
        "location_id", "location__name", "medicine_id", "medicine__code",
        "medicine__name", "medicine__unit", "medicine__reorder_level",
    ).annotate(on_hand=Sum("balance"), available=Sum("balance", filter=usable, default=0))


CAMPUS_PARAM = OpenApiParameter("campus", int, description="Campus ID. System administrators may select any campus.")


class PharmacyDashboard(generics.GenericAPIView):
    serializer_class = PharmacyDashboardData

    @extend_schema(parameters=[CAMPUS_PARAM], responses=PharmacyDashboardData)
    def get(self, request):
        campus = reporting_campus(request)
        now = timezone.now()
        today = timezone.localdate(now)
        lots = scoped(PharmacyLot.objects.all(), campus)
        stock = lines(lots, today)
        counts = lots.filter(balance__gt=0).aggregate(
            near_expiry_lots=Count("id", filter=Q(expiry__range=(today, today + timedelta(days=90)))),
            expired_lots=Count("id", filter=Q(expiry__lt=today)),
            held_lots=Count("id", filter=Q(held=True)),
            recalled_lots=Count("id", filter=Q(recalled=True)),
        )
        orders = scoped(Prescription.objects.all(), campus).aggregate(
            awaiting_verification=Count("id", filter=Q(status="Pending")),
            dispensing_queue=Count("id", filter=Q(status__in=["Verified", "Partial"])),
        )
        transfers = Transfer.objects.filter(status="Pending")
        if campus is not None:
            transfers = transfers.filter(Q(lot__location_id=campus) | Q(destination__campus_id=campus))
        recent = scoped(PharmacyEvent.objects.all(), campus, "lot__location_id").order_by("-created", "-id")
        recent = recent.values(
            "created", "kind", "delta", medicine=F("lot__medicine__name"),
            batch=F("lot__lot"), campus=F("lot__location__name"),
        )[:8]
        return Response(PharmacyDashboardData({
            "as_of": now, **counts, **orders, "open_prescriptions": sum(orders.values()),
            "available_lines": stock.filter(available__gt=0).count(),
            "low_stock_lines": stock.filter(available__lte=F("medicine__reorder_level")).count(),
            "pending_transfers": transfers.count(), "recent_movements": list(recent),
        }).data)


def row(campus, item, detail, quantity, unit, status):
    return dict(campus=campus, item=item, detail=detail, quantity=quantity, unit=unit, status=status)


def stock_row(record):
    low = record["available"] <= record["medicine__reorder_level"]
    return row(record["location__name"], record["medicine__name"],
               f"{record['medicine__code']} · {record['on_hand']} on hand · reorder at {record['medicine__reorder_level']}",
               record["available"], record["medicine__unit"], "Low stock" if low else "Available")


def expiry_row(lot, today):
    flags = ["Expired" if lot.expiry < today else "Expiring"]
    if lot.held:
        flags.append("Held")
    if lot.recalled:
        flags.append("Recalled")
    return row(lot.location.name, lot.medicine.name, f"Batch {lot.lot} · expiry {lot.expiry.isoformat()}",
               lot.balance, lot.medicine.unit, " / ".join(flags))


def movement_row(event):
    return row(event.lot.location.name, event.lot.medicine.name,
               f"Batch {event.lot.lot} · {timezone.localtime(event.created).isoformat(timespec='minutes')}",
               event.delta, event.lot.medicine.unit, event.kind)


def purchase_row(order):
    return row(order.campus.name, order.medicine.name, f"Purchase #{order.pk} · {order.supplier.name}",
               order.quantity, order.medicine.unit, order.status)


def activity_row(record):
    return row(record["lot__location__name"], record["kind"], record["day"].isoformat(),
               record["events"], "events", "Recorded")


REPORTS = ("inventory", "low-stock", "expiry", "movements", "dispensing", "procurement", "activity")


class PharmacyReport(generics.GenericAPIView):
    serializer_class = ReportRow
    pagination_class = Pagination

    @extend_schema(parameters=[
        CAMPUS_PARAM, OpenApiParameter("report", str, OpenApiParameter.PATH, enum=list(REPORTS)),
        OpenApiParameter("page", int), OpenApiParameter("page_size", int, description="Maximum 100 rows."),
    ], responses=ReportPage)
    def get(self, request, report):
        campus = reporting_campus(request)
        if report not in REPORTS:
            raise NotFound("Unknown pharmacy report.")
        today = timezone.localdate()
        if report in ("inventory", "low-stock"):
            qs = lines(scoped(PharmacyLot.objects.all(), campus), today)
            if report == "low-stock":
                qs = qs.filter(available__lte=F("medicine__reorder_level"))
            qs = qs.order_by("location__name", "medicine__code", "location_id", "medicine_id")
            render = stock_row
        elif report == "expiry":
            qs = scoped(PharmacyLot.objects.select_related("medicine", "location"), campus).filter(
                balance__gt=0, expiry__lte=today + timedelta(days=90)
            ).order_by("expiry", "pk")
            def render(lot):
                return expiry_row(lot, today)
        elif report == "procurement":
            qs = scoped(Purchase.objects.select_related("medicine", "supplier", "campus"), campus,
                        "campus_id").order_by("-created", "-id")
            render = purchase_row
        else:
            qs = scoped(PharmacyEvent.objects.all(), campus, "lot__location_id")
            if report == "activity":
                qs = qs.filter(created__date__gte=today - timedelta(days=29)).annotate(
                    day=TruncDate("created")
                ).values("day", "lot__location_id", "lot__location__name", "kind").annotate(
                    events=Count("pk")
                ).order_by("-day", "lot__location_id", "kind")
                render = activity_row
            else:
                if report == "dispensing":
                    qs = qs.filter(kind__in=["Dispensed", "Reversed"])
                qs = qs.select_related("lot__location", "lot__medicine").order_by("-created", "-id")
                render = movement_row
        page = self.paginate_queryset(qs)
        return self.get_paginated_response([render(entry) for entry in page])
