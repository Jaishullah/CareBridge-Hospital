import hashlib
import json
from datetime import datetime
from django.conf import settings
from django.db import IntegrityError, connection, transaction
from django.db.models import F,Q,OuterRef,Subquery
from django.utils import timezone
from django.utils.cache import add_never_cache_headers
from django.utils.dateparse import parse_datetime
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied,ValidationError,NotFound
from rest_framework.response import Response
from ehr.api import ClinicalAPIView
from ehr.models import Entry
from care.models import User
from care.pagination import Pagination
from care.services import Conflict,audit
from inpatient.models import Assignment,Ward
from .models import (Profile,Credential,Shift,Duty,Activity,ActivityEvent,Order,Occurrence,
                     Verification,Administration,Correction,Receipt)
from .models import CourseRevision,StaffingPolicy,ShiftTemplate,AssessmentTemplate,ObservationAlert
from .services import ACTIONS,active,assigned,credentialed
from .bedside import medication_history, patient_work, coverage, period_counts

class ExplicitTime(serializers.DateTimeField):
    def to_internal_value(self,value):
        try:
            stamp=parse_datetime(str(value))
        except (TypeError,ValueError,OverflowError):
            stamp=None
        if not stamp or timezone.is_naive(stamp):
            raise ValidationError("Include a timezone offset.")
        return super().to_internal_value(value)

def convert(spec):
    if isinstance(spec,list): return serializers.ChoiceField(choices=spec)
    if isinstance(spec,int): return serializers.CharField(max_length=spec)
    return {"decimal":lambda: serializers.DecimalField(max_digits=12,decimal_places=4),
            "number":lambda: serializers.IntegerField(min_value=0,max_value=1000000),
            "id":lambda: serializers.IntegerField(min_value=1,max_value=2**63-1),"time":ExplicitTime,
            "uuid":serializers.UUIDField,"bool":serializers.BooleanField}[spec]()

@transaction.atomic
def execute(u,action,data):
    if action not in ACTIONS: raise NotFound()
    roles,spec,fn=ACTIONS[action]
    if not isinstance(data,dict) or set(data)-set(spec)-{"request_key"}: raise ValidationError("Unexpected fields.")
    form=serializers.Serializer(data=data)
    form.fields.update({k:convert(v) for k,v in spec.items()})
    form.fields["request_key"]=serializers.UUIDField()
    form.is_valid(raise_exception=True)
    args=dict(form.validated_data)
    key=args.pop("request_key")
    # One ordering with ADT transfer/departure. SQL constraints also guard repeated events.
    with connection.cursor() as cur: cur.execute("SELECT pg_advisory_xact_lock(119802,13)")
    u=User.objects.select_for_update().get(pk=u.pk)
    if not u.is_active or not u.location_id or u.effective_role not in roles: raise PermissionDenied()
    digest=hashlib.sha256(json.dumps([action,u.location_id,args],sort_keys=True,default=str).encode()).hexdigest()
    prior=Receipt.objects.filter(actor=u,key=key).first()
    if prior:
        if prior.fingerprint!=digest: raise Conflict("Request key already used for different data.")
        return prior.record,False,prior.model
    result=fn(u,**args)
    Receipt.objects.create(actor=u,campus_id=u.location_id,key=key,action=action,model=result._meta.model_name,
                           record=result.pk,fingerprint=digest)
    return result.pk,True,result._meta.model_name

class Private(ClinicalAPIView):
    def finalize_response(self,*args,**kwargs):
        response=super().finalize_response(*args,**kwargs)
        add_never_cache_headers(response)
        return response

class Command(Private):
    @extend_schema(request=OpenApiTypes.OBJECT,responses=OpenApiTypes.OBJECT,description="See workspace for each action's fields. Include a stable UUID request_key.")
    def post(self,request,name):
        try:
            pk,new,model=execute(request.user,name,request.data)
        except IntegrityError as exc: raise Conflict("The command conflicts with an existing record.") from exc
        result={"id":pk}
        if model=="verification":
            result["matched"]=Verification.objects.get(pk=pk).matched
        return Response(result,status=201 if new else 200)

RESOURCES={
    "admin":["staff","credentials","policies","assessment-templates","reports"],
    "ward_manager":["staff","shifts","shift-templates","placements","assignments","activities","incidents","corrections","reports","ed-dose-checks"],
    "nurse":["shifts","assignments","assessment-templates","observations","activities","handovers","medication-schedules","verifications","administrations","corrections","ed-dose-checks"],
    "doctor":["placements","orders","alerts"],"pharmacist":["orders"],"auditor":["audit","reports"]
}

class Workspace(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request):
        role=request.user.effective_role
        if role not in RESOURCES or not request.user.location_id: raise PermissionDenied()
        return Response({"resources":RESOURCES[role],"actions":{k:v[1] for k,v in ACTIONS.items() if role in v[0]},"demo_emar":settings.NURSING_EMAR_DEMO})

class Chart(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,placement):
        p=assigned(request.user,placement,"assignment")
        v=p.stay.request.encounter
        chart=Entry.objects.filter(encounter__patient=p.stay.patient,encounter__campus=v.campus,withdrawal=None,correction=None).filter(Q(encounter=v)|Q(encounter__signed__isnull=False)).order_by("-created","-pk")
        review=chart.filter(kind="allergy_review").first()
        audit(request.user,"nursing.chart.read",v,v.campus_id)
        return Response({"patient":p.stay.patient.get_full_name() or p.stay.patient.username,
            "patient_reference":f"CB-{p.stay.patient_id:08d}","placement":p.pk,"ward":p.bed.room.ward.name,"bed":p.bed.code,
            "encounter":v.pk,"allergy_status":review.fields.get("assessment","unknown") if review else "unknown",
            "active_allergies":list(chart.filter(kind="allergy",fields__status="active").values_list("fields__substance",flat=True)),
            "recent_entries":list(chart.filter(encounter=v,kind__in=("vital","blood_pressure","history","diagnosis","plan","nursing_note","medication_history")).values("id","kind","fields","created")[:30]),
            **patient_work(p,request.user,credentialed(request.user,"emar")),
            "laboratory":"awaiting integration"})

class Records(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,resource):
        u=request.user
        role=u.effective_role
        if not u.location_id or resource not in RESOURCES.get(role,[]): raise PermissionDenied()
        wards=Ward.objects.filter(department__location_id=u.location_id)
        if role=="ward_manager": wards=wards.filter(manager=u)
        w=request.query_params.get("ward")
        if w:
            if not w.isdecimal() or len(w)>12: raise ValidationError("Invalid ward ID.")
            wards=wards.filter(pk=int(w))
        placements=Assignment.objects.filter(bed__room__ward__in=wards,ended=None)
        if role=="nurse": placements=active(u).filter(bed__room__ward__in=wards)
        elif role=="doctor": placements=placements.filter(stay__request__encounter__doctor__user=u)
        if resource=="reports":
            now=timezone.now()
            shifts=Shift.objects.filter(ward__in=wards,status="published",starts__lte=now,ends__gt=now)
            window={}
            if "start" in request.query_params or "end" in request.query_params:
                bounds=serializers.Serializer(data=request.query_params)
                bounds.fields.update(start=ExplicitTime(),end=ExplicitTime())
                bounds.is_valid(raise_exception=True)
                start,end=bounds.validated_data.values()
                if end<=start: raise ValidationError("End must follow start.")
                window["period"]=period_counts(wards,start,end)
            audit(u,"nursing.read.reports",u,u.location_id)
            return Response({"results":[{**window,"as_of":now,"ward_coverage":coverage(wards,shifts),"occupied_beds":placements.count(),"scheduled_now":shifts.count(),"present_now":shifts.filter(attended__isnull=False,left=None).count(),"pending_tasks":Activity.objects.filter(placement__in=placements,kind="task",status="pending").count()}],"count":1})
        if resource=="policies":
            rows=StaffingPolicy.objects.filter(ward__in=wards).values()
        elif resource=="assessment-templates":
            rows=AssessmentTemplate.objects.filter(campus_id=u.location_id).values()
        elif resource=="shift-templates":
            rows=ShiftTemplate.objects.filter(ward__in=wards).values()
        elif resource=="alerts":
            rows=ObservationAlert.objects.filter(physician=u,rule__campus_id=u.location_id).values("id","status","observation_id","acknowledged")
        elif resource=="staff":
            rows=Profile.objects.filter(user__location_id=u.location_id).values("id","user_id","staff_code","title","enabled")
        elif resource=="credentials":
            rows=Credential.objects.filter(profile__user__location_id=u.location_id).values("id","profile__user_id","competency","expires","revoked")
        elif resource=="shifts":
            qs=Shift.objects.filter(ward__in=wards)
            if role=="nurse": qs=qs.filter(nurse=u,status="published")
            rows=qs.values("id","ward_id","starts","ends","category","status","revision","nurse_id","attended","left")
        elif resource=="placements":
            rows=placements.values("id","bed__code","stay__patient_id")
        elif resource=="assignments":
            qs=Duty.objects.filter(link__placement__in=placements,link__ehr_assignment__revoked=None,link__ehr_assignment__expires__gt=timezone.now())
            if role=="nurse": qs=qs.filter(shift__nurse=u)
            rows=qs.values("id","function","shift_id","shift__nurse_id",placement=F("link__placement_id"),patient=F("link__placement__stay__patient__username"),bed=F("link__placement__bed__code"))
        elif resource=="observations":
            rows=Entry.objects.filter(encounter_id__in=placements.values("stay__request__encounter_id"),kind__in=["vital","blood_pressure"],correction=None,withdrawal=None).values("id","fields","author_id","created")
        elif resource in ("activities","handovers","incidents"):
            qs=Activity.objects.filter(placement__in=placements)
            if role=="nurse": qs=qs.filter(Q(nurse=u)|Q(recipient=u))
            qs=qs.filter(kind="incident") if resource=="incidents" else qs.filter(kind="handover") if resource=="handovers" else qs.exclude(kind="incident") if role!="nurse" else qs
            rows=qs.values("id","entry_id","placement_id","kind","detail","due","status","revision","nurse_id","recipient_id","acknowledged")
        elif resource=="orders":
            qs=Order.objects.filter(prescription__location_id=u.location_id)
            if role=="doctor": qs=qs.filter(author=u)
            draft=CourseRevision.objects.filter(order_id=OuterRef("pk"),revision=OuterRef("revision"))
            rows=qs.annotate(course_count=Subquery(draft.values("count")[:1]),
                interval_minutes=Subquery(draft.values("interval_minutes")[:1])).values("id","state","amount","unit",
                "route","scheduled","revision","prescription_id","prescription__medicine__name","course_count","interval_minutes")
        elif resource=="medication-schedules":
            rows=Occurrence.objects.filter(order__stay__in=placements.values("stay_id"),order__state="active",version=F("order__revision"),administration=None).values("id","due","version","order__amount","order__unit","order__route","order__prescription__medicine__name","order__stay__patient_id")
        elif resource=="verifications":
            rows=Verification.objects.filter(actor=u,placement__in=placements).values("id","occurrence_id","placement_id","method","matched","version","created")
        elif resource=="administrations":
            rows=Administration.objects.filter(occurrence__order__stay__in=placements.values("stay_id")).order_by("-recorded","-pk")
            paginator=Pagination()
            selected=paginator.paginate_queryset(rows,request)
            indexed=medication_history(rows.filter(pk__in=[row.pk for row in selected]))
            audit(u,"nursing.read.administrations",u,u.location_id)
            return paginator.get_paginated_response(indexed)
        elif resource=="ed-dose-checks":
            from emergency.services import grants

            if not settings.NURSING_EMAR_DEMO:
                raise PermissionDenied("ED medication recording is disabled.")
            if role == "nurse" and not all(
                credentialed(u, skill) for skill in ("assignment", "double_check", "emar")
            ):
                raise PermissionDenied("Current independent-check competencies are required.")
            rows = Verification.objects.filter(
                matched=True,
                ed_assignment__isnull=False,
                ed_assignment__revoked=None,
                ed_assignment__expires__gt=timezone.now(),
                ed_assignment_id=F("occurrence__order__ed_visit__nursing_assignment_id"),
                version=F("occurrence__order__revision"),
                occurrence__administration__isnull=True,
                occurrence__order__state="active",
                occurrence__order__ed_visit__departed=None,
                occurrence__order__ed_visit__unit_id__in=grants(u).values("unit_id"),
            )
            latest = Verification.objects.filter(
                occurrence_id=OuterRef("occurrence_id"), actor_id=OuterRef("actor_id")
            ).order_by("-pk")
            rows = rows.filter(pk=Subquery(latest.values("pk")[:1]), independentcheck__isnull=True)
            fields = {
                "ed_visit": F("occurrence__order__ed_visit_id"),
                "nurse": F("actor_id"),
            }
            visible_fields = ["id", "occurrence_id", "created"]
            if role == "nurse":
                rows = rows.filter(edmedicationchecker__nurse=u)
                fields.update(
                    patient_id=F("occurrence__order__ed_visit__patient_id"),
                    due=F("occurrence__due"),
                    medicine=F("occurrence__order__prescription__medicine__name"),
                    amount=F("occurrence__order__amount"), unit=F("occurrence__order__unit"),
                    route=F("occurrence__order__route"),
                )
            else:
                rows = rows.filter(edmedicationchecker__isnull=True)
            rows = rows.values(*visible_fields, **fields)
        elif resource=="corrections":
            from emergency.services import grants

            unit_ids = grants(u).values("unit_id")
            inpatient_scope = Q(original__placement__bed__room__ward__in=wards)
            ed_scope = Q(original__occurrence__order__ed_visit__unit_id__in=unit_ids)
            if role == "nurse":
                inpatient_scope &= Q(original__placement__in=placements)
                ed_scope &= Q(
                    original__ed_assignment__nurse=u, original__ed_assignment__revoked=None,
                    original__ed_assignment__expires__gt=timezone.now(),
                    original__occurrence__order__ed_visit__departed=None,
                )
            qs = Correction.objects.filter(inpatient_scope | ed_scope)
            if role == "nurse":
                qs = qs.filter(author=u)
            rows=qs.values("id","original_id","kind","reason","author_id","reviewer_id","reviewed")
        else:
            rows=Receipt.objects.filter(campus_id=u.location_id).values("id","actor_id","action","model","record","created","key")
        audit(u,"nursing.read."+resource,u,u.location_id)
        paginator=Pagination()
        return paginator.get_paginated_response(paginator.paginate_queryset(rows.order_by("-pk"),request))


class Trend(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,placement):
        from datetime import timedelta
        from django.db.models.fields.json import KeyTextTransform
        from django.db.models.functions import Cast
        from django.db.models import DateTimeField
        from ehr.inputs import VITALS
        p=assigned(request.user,placement,"assignment")
        params=serializers.Serializer(data=request.query_params)
        params.fields.update(measurement=serializers.ChoiceField(choices=list(VITALS)),start=ExplicitTime(),end=ExplicitTime())
        params.is_valid(raise_exception=True)
        args=params.validated_data
        start,end=args["start"],args["end"]
        if not start<end<=start+timedelta(days=366):
            raise ValidationError("Select an interval of up to 366 days.")
        rows=Entry.objects.filter(encounter=p.stay.request.encounter,kind="vital",fields__measurement=args["measurement"],
            fields__observed_at__isnull=False,correction=None,withdrawal=None).annotate(
            measured=Cast(KeyTextTransform("observed_at","fields"),DateTimeField())
            ).filter(measured__gte=start,measured__lt=end).order_by("-measured","-pk")
        rows=list(rows.values("id","measured","created","fields","author_id")[:201])
        audit(request.user,"nursing.trend.read",p.stay.request.encounter,request.user.location_id)
        return Response({"results":list(reversed(rows[:200])),"truncated":len(rows)>200,"unit":VITALS[args["measurement"]][1]})
