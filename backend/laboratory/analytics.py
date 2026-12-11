import csv
from datetime import datetime, time, timedelta
from django.db.models import Avg, Count, F, OuterRef, Q, Subquery
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import serializers
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .catalog_api import selected_campus
from .catalog_models import LabQualityControl, LabTest
from .models import LabOrder, LabOrderItem, LabSpecimen, LabReport, LabCriticalEvent, LabEvent
from .permissions import require


def cohort(request):
    require(request.user, ('lab_supervisor','admin','system_admin'))
    campus = selected_campus(request, scoped=True)
    orders = LabOrder.objects.all()
    if campus:
        orders = orders.filter(campus_id=campus)
    bounds = []
    for key in ('date_from', 'date_to'):
        value = request.query_params.get(key)
        bounds.append(serializers.DateField().run_validation(value) if value else None)
    start, end = bounds
    if start and end and end < start:
        raise ValidationError({'date_to':'Choose a date on or after the start date.'})
    if start:
        orders = orders.filter(created__gte=timezone.make_aware(datetime.combine(start,time.min)))
    if end:
        orders = orders.filter(created__lt=timezone.make_aware(datetime.combine(end,time.min))+timedelta(days=1))
    return campus, orders


def mean_minutes(reports):
    delta = reports.aggregate(avg=Avg(F('released_at') - F('item__order__created')))['avg']
    return round(delta.total_seconds()/60, 2) if delta is not None else None


def grouped(rows, *keys):
    return rows.values(*keys).annotate(count=Count('pk')).order_by(*keys)


def private(response):
    response['Cache-Control'] = 'private, no-store'
    return response


@extend_schema(responses=OpenApiTypes.OBJECT)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics(request):
    campus, orders = cohort(request)
    items = LabOrderItem.objects.filter(order__in=orders)
    labs = LabTest.objects.filter(active=True,requires_qc=True)
    if campus:
        labs = labs.filter(campus_id=campus)
    latest = LabQualityControl.objects.filter(test=OuterRef("pk"),campus_id=OuterRef("campus_id")).order_by("-pk")
    labs = labs.annotate(last_qc=Subquery(latest.values("status")[:1]),
                         last_review=Subquery(latest.values("created")[:1]))
    expired = Q(qc_valid_minutes__isnull=False,
                last_review__lte=timezone.now() - F("qc_valid_minutes") * timedelta(minutes=1))
    completed = orders.filter(status__in=['completed','released'])
    return private(Response({
        'total_orders':orders.count(), 'pending_orders':orders.exclude(status__in=['completed','released','cancelled']).count(),
        'completed_orders':completed.count(), 'rejected_specimens':LabSpecimen.objects.filter(item__in=items,status='rejected').count(),
        'awaiting_review':items.filter(status='submitted').count(),
        'unacknowledged_critical_events':LabCriticalEvent.objects.filter(item__in=items,acknowledged_at__isnull=True).count(),
        'average_turnaround_minutes':mean_minutes(LabReport.objects.filter(item__in=items, version=1, released_at__isnull=False)),
        'qc_holds':labs.filter(Q(last_qc__isnull=True)|Q(last_qc__in=['hold','fail'])|expired).count(),
        'by_campus':[{'campus':r['campus_id'],'name':r['campus__name'],'count':r['count']} for r in grouped(orders,'campus_id','campus__name')],
        'by_department':[{'department':r['test__department_id'],'name':r['test__department__name'] or 'Unassigned','count':r['count']} for r in grouped(items,'test__department_id','test__department__name')],
    }))


class AggregatePages(PageNumberPagination):
    page_size = 100
    page_size_query_param = 'page_size'
    max_page_size = 500


@extend_schema(responses={(200, "application/json"):OpenApiTypes.OBJECT,(200, "text/csv"):OpenApiTypes.STR})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def operational_report(request):
    campus, orders = cohort(request)
    items = LabOrderItem.objects.filter(order__in=orders)
    kind = request.query_params.get('kind','daily-orders')
    if kind == 'daily-orders':
        rows = grouped(orders.annotate(day=TruncDate('created')), 'day')
    elif kind == 'test-volumes':
        rows = grouped(items,'code','name')
    elif kind == 'department-workload':
        rows = grouped(items,'test__department__name','status')
    elif kind == 'rejections':
        rows = grouped(LabSpecimen.objects.filter(item__in=items,status='rejected'),'rejection_reason')
    elif kind == 'pending':
        rows = grouped(items.exclude(status__in=['released','cancelled']),'status')
    elif kind == 'turnaround':
        rows = LabReport.objects.filter(item__in=items,version=1,released_at__isnull=False).values('item__code').annotate(
            count=Count('pk'), mean_elapsed=Avg(F('released_at')-F('item__order__created'))).order_by('item__code')
    elif kind == 'quality':
        qc = LabQualityControl.objects.all()
        if campus:
            qc = qc.filter(campus_id=campus)
        for key,op in [('date_from','gte'),('date_to','lte')]:
            if request.query_params.get(key):
                qc = qc.filter(**{'created__date__'+op:request.query_params[key]})
        rows = grouped(qc,'test__code','status')
    elif kind == 'critical':
        rows = (
            LabCriticalEvent.objects.filter(item__in=items).values('item__order__campus__name').annotate(
                count=Count('pk'), pending=Count('pk', filter=Q(acknowledged_at__isnull=True))).order_by('item__order__campus__name'))
    elif kind == 'campus-performance':
        rows = grouped(orders,'campus__name','status')
    elif kind == 'audit':
        rows = grouped(LabEvent.objects.filter(order__in=orders),'kind')
    else:
        raise ValidationError({'kind':'Unknown laboratory report.'})
    pages = AggregatePages()
    records = list(pages.paginate_queryset(rows,request))
    if request.query_params.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{kind}-page-{pages.page.number}.csv"'
        response['X-Total-Rows'] = pages.page.paginator.count
        columns = list(rows.query.values_select) + list(rows.query.annotation_select)
        writer = csv.writer(response)
        writer.writerow(columns)
        for row in records:
            writer.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in (row[c] for c in columns)])
        return private(response)
    return private(pages.get_paginated_response(records))
