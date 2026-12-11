import uuid
from datetime import timedelta
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.cache import add_never_cache_headers
from drf_spectacular.utils import extend_schema
from rest_framework import filters, generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from care.services import audit
from care.views import checked_pk, filter_date
from . import services
from .models import LabOrder, LabOrderItem, LabCriticalEvent, LabEvent
from .permissions import visible_orders, visible_items, visible_reports, ROLE_ACTIONS, require, REVIEWER, SUPERVISOR
from .serializers import Input, OrderInput, ItemInput, OrderData, ItemData, ReportData, CriticalData, CommunicationData


def hydrated(items):
    return items.select_related("draft", "order__patient", "order__doctor").prefetch_related(
        "specimens", "reports", "critical_events")


def orders(user):
    return visible_orders(user).select_related("patient","doctor").prefetch_related(
        Prefetch("items",queryset=hydrated(visible_items(user)).order_by("id"))).order_by("-id")


def validated(serializer):
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def scope_filters(rows, params, campus_field="campus_id", date_field="created"):
    if raw:=params.get("campus"):
        rows=rows.filter(**{campus_field:checked_pk(raw,"campus")})
    if raw:=params.get("date"):
        rows=rows.filter(**{date_field+"__date":filter_date(raw)})
    if raw:=params.get("status"):
        rows=rows.filter(status=raw)
    return rows


class Private:
    def finalize_response(self, request, response, *args, **kwargs):
        response=super().finalize_response(request,response,*args,**kwargs)
        add_never_cache_headers(response)
        return response


class Orders(Private,generics.ListAPIView):
    serializer_class=OrderData
    filter_backends=[filters.SearchFilter,filters.OrderingFilter]
    search_fields=["=reference","items__code","items__name"]
    ordering_fields=["id","created","updated","status"]
    ordering=["-id"]

    def get_queryset(self):
        return scope_filters(orders(self.request.user),self.request.query_params)

    @extend_schema(request=OrderInput,responses={201:OrderData,200:OrderData})
    def post(self,request):
        order,created=services.order_tests(request.user,validated(OrderInput(data=request.data)))
        return Response(self.get_serializer(orders(request.user).get(pk=order.pk)).data,status=201 if created else 200)


class OrderDetail(Private,generics.RetrieveAPIView):
    serializer_class=OrderData

    def get_queryset(self):
        return orders(self.request.user)


class Cancel(Private,generics.GenericAPIView):
    serializer_class=Input

    @extend_schema(request=Input,responses=OrderData)
    def post(self,request,pk):
        services.cancel(request.user,pk,validated(Input(data=request.data)))
        obj=get_object_or_404(orders(request.user),pk=pk)
        return Response(OrderData(obj,context=self.get_serializer_context()).data)


class Worklist(Private,generics.ListAPIView):
    serializer_class=ItemData
    filter_backends=[filters.SearchFilter,filters.OrderingFilter]
    search_fields=["code","name","=order__reference","=specimens__accession"]
    ordering_fields=["id","updated","name","status"]
    ordering=["-id"]

    def get_queryset(self):
        params=self.request.query_params
        rows=scope_filters(hydrated(visible_items(self.request.user)),params,"order__campus_id","order__created")
        queue = params.get("queue")
        if queue=="overdue":
            rows=rows.filter(due_at__lt=timezone.now()).exclude(status__in=("released","cancelled"))
        elif queue=="assigned":
            rows=rows.filter(assigned_to=self.request.user)
        elif queue=="rejected":
            rows=rows.filter(specimens__status="rejected").distinct()
        elif queue in ("critical","late-critical"):
            require(self.request.user,("doctor",REVIEWER,SUPERVISOR))
            rows=rows.filter(critical_events__acknowledged_at__isnull=True,critical_events__isnull=False).distinct()
            if queue=="late-critical":
                open_events = LabCriticalEvent.objects.filter(acknowledged_at__isnull=True,acknowledgement_due__lte=timezone.now())
                rows=rows.filter(pk__in=open_events.values("item_id"))
        elif queue=="flagged":
            require(self.request.user,(REVIEWER,SUPERVISOR))
            rows=rows.filter(draft__isnull=False).exclude(draft__flag__in=("unflagged","normal"))
        elif queue=="pending":
            rows=rows.exclude(status__in=("released","cancelled"))
        elif queue:
            raise ValidationError({"queue":"Unknown work queue."})
        if raw:=params.get("test"):
            rows=rows.filter(test_id=checked_pk(raw,"test"))
        if raw:=params.get("accession"):
            try:
                accession=uuid.UUID(raw)
            except ValueError:
                raise ValidationError({"accession":"Enter a specimen accession UUID."})
            rows=rows.filter(specimens__accession=accession)
        if params.get("assigned")=="me":
            rows=rows.filter(assigned_to=self.request.user)
        return rows


def action_schema(actions):
    variants = []
    for action in actions:
        fields = ItemInput(action=action).fields
        props = {}
        for name, field in fields.items():
            prop = {"type":"integer"} if name in ("patient","destination","staff") else {"type":"string"}
            if name in ("request_key","accession"):
                prop["format"] = "uuid"
            if hasattr(field,"choices"):
                prop["enum"] = list(field.choices)
            props[name] = prop
        variants.append({"title":action,"type":"object","properties":props,
                         "additionalProperties":False,
                         "required":[name for name, field in fields.items() if field.required]})
    return {"application/json":{"anyOf":variants,"description":"Use the variant named by the action path segment."}}


class ItemAction(Private,generics.GenericAPIView):
    serializer_class=ItemData

    @extend_schema(request=action_schema(ROLE_ACTIONS), responses=ItemData)
    def post(self, request, pk, action):
        if action not in ROLE_ACTIONS:
            from django.http import Http404
            raise Http404
        data=validated(ItemInput(action=action,data=request.data))
        services.transition(request.user,pk,action,data)
        item=get_object_or_404(hydrated(visible_items(request.user)),pk=pk)
        return Response(self.get_serializer(item).data)


class Reports(Private,generics.ListAPIView):
    serializer_class=ReportData
    def get_queryset(self):
        return visible_reports(self.request.user).order_by("-pk")


class ReportDetail(Private,generics.RetrieveAPIView):
    serializer_class=ReportData

    def get_queryset(self):
        return visible_reports(self.request.user).select_related("item__order")

    def get_object(self):
        report=super().get_object()
        audit(self.request.user,"laboratory.report_read",report,report.item.order.campus_id)
        return report


class CriticalList(Private,generics.ListAPIView):
    serializer_class=CriticalData
    def get_queryset(self):
        user=self.request.user
        require(user,("doctor",REVIEWER,SUPERVISOR))
        rows=LabCriticalEvent.objects.filter(item__order__in=visible_orders(user)).order_by("-pk")
        if self.request.query_params.get("pending")=="true":
            rows=rows.filter(acknowledged_at__isnull=True)
        return rows


class CriticalAction(Private,generics.GenericAPIView):
    serializer_class=CriticalData
    @extend_schema(request=action_schema(("attempt","escalate","acknowledge")), responses=CriticalData)
    def post(self,request,pk,action):
        if action not in ("attempt","escalate","acknowledge"):
            from django.http import Http404
            raise Http404
        data=validated(ItemInput(action=action,data=request.data))
        return Response(self.get_serializer(services.communicate(request.user,pk,action,data)).data)


class CommunicationHistory(Private, generics.ListAPIView):
    serializer_class = CommunicationData

    def get_queryset(self):
        user = self.request.user
        require(user, ("doctor", REVIEWER, SUPERVISOR))
        alarm = get_object_or_404(LabCriticalEvent, pk=self.kwargs["pk"],
                                  item__order__in=visible_orders(user))
        return LabEvent.objects.filter(item_id=alarm.item_id, data__critical=alarm.pk).order_by("-pk")


class CustodyHistory(Private, generics.ListAPIView):
    serializer_class = CommunicationData

    def get_queryset(self):
        user = self.request.user
        require(user, ("doctor", "lab_collector", "lab_tech", REVIEWER, SUPERVISOR))
        item = get_object_or_404(visible_items(user), pk=self.kwargs["pk"])
        return LabEvent.objects.filter(item=item,kind__in=("collect","transfer","receive","reject")).order_by("-pk")
