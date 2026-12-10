from django.db.models import Q, F, Count, Avg, Exists, OuterRef, Subquery, Case, When, Value, CharField
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from .workflow import ADMIN, WARD, CLEAN, DOC, NURSE, OPS
from .models import WardDuty, Ward,Room,Bed,Request,Assignment,Reservation,Transfer,Discharge,Turnover,Event
from ehr.models import NursingAssignment

OPS_ROLES=ADMIN+WARD+OPS
READERS={
    "wards":OPS_ROLES+DOC+NURSE,"rooms":OPS_ROLES,"beds":OPS_ROLES+CLEAN,"availability":OPS_ROLES,
    "admission-requests":OPS+DOC+WARD,"admissions":OPS+DOC+WARD+NURSE,"assignments":OPS+DOC+WARD,
    "reservations":OPS+WARD,"transfers":OPS+DOC+WARD,"handovers":DOC+WARD+NURSE,
    "discharges":OPS+DOC+WARD+NURSE,"turnover":CLEAN+("bed_manager",)+WARD,
    "reports":ADMIN+WARD+("bed_manager","auditor"),"dashboard":ADMIN+WARD+("bed_manager","auditor"),
    "ward-duties":WARD+NURSE,
    "audit":("auditor","system_admin","admin")
}


def wards(u):
    qs=Ward.objects.all()
    if u.effective_role!="system_admin":
        if not u.location_id: raise PermissionDenied("Campus assignment required.")
        qs=qs.filter(department__location_id=u.location_id)
    return qs.filter(manager=u) if u.effective_role=="ward_manager" else qs


def board(u):
    now=timezone.now()
    return Bed.objects.filter(room__ward__in=wards(u)).annotate(
        occupied=Exists(Assignment.objects.filter(bed_id=OuterRef("pk"),ended=None)),
        reserved=Exists(Reservation.objects.filter(bed_id=OuterRef("pk"),ended=None,expires__gt=now)),
    ).annotate(state=Case(
        When(occupied=True,then=Value("occupied")),
        When(Q(room__active=False)|Q(room__ward__active=False),then=Value("out_of_service")),
        When(room__maintenance=True,then=Value("maintenance")),
        When(~Q(operational="operational"),then=F("operational")),
        When(~Q(hygiene="ready"),then=F("hygiene")),
        When(room__restricted=True,then=Value("blocked")),
        When(reserved=True,then=Value("reserved")),
        default=Value("available"),output_field=CharField()))


def placements(u):
    qs=Assignment.objects.all()
    if u.effective_role=="doctor":
        return qs.filter(stay__request__encounter__doctor__user=u)
    qs=qs.filter(bed__room__ward__in=wards(u))
    if u.effective_role=="nurse":
        visits=NursingAssignment.objects.filter(nurse=u,revoked=None,expires__gt=timezone.now(),encounter__campus_id=u.location_id,encounter__signed=None)
        qs=qs.filter(stay__request__encounter_id__in=visits.values("encounter_id"))
    return qs


def rows(u,resource,params):
    if u.effective_role not in READERS.get(resource,()): raise PermissionDenied("Inpatient access is restricted.")
    ws=wards(u)
    ward=params.get("ward")
    if ward:
        if not ward.isdigit(): raise ValidationError("Invalid ward ID.")
        ws=ws.filter(pk=int(ward))
    q=params.get("search","").strip()[:120]
    if resource=="ward-duties":
        duties=WardDuty.objects.filter(ward__in=ws,expires__gt=timezone.now())
        if u.effective_role=="nurse": duties=duties.filter(nurse=u)
        return duties.values("id","ward_id","nurse_id","expires")
    if resource=="wards":
        return ws.filter(name__icontains=q).values("id","name","code","kind","building","floor","active","manager_id","department_id",campus=F("department__location_id"))
    if resource=="rooms":
        return Room.objects.filter(ward__in=ws,number__icontains=q).values("id","ward_id","number","kind","capacity","accessible","restricted","maintenance","active")
    if resource in ("beds","availability"):
        b=board(u).filter(room__ward__in=ws).filter(Q(code__icontains=q)|Q(room__ward__name__icontains=q)|Q(room__number__icontains=q))
        state="available" if resource=="availability" else params.get("state")
        if state: b=b.filter(state=state)
        return b.values("id","code","kind","state","occupied","reserved","hygiene","operational",ward=F("room__ward__name"),room_number=F("room__number"),campus=F("room__ward__department__location__name"))
    if resource=="admission-requests":
        r=Request.objects.filter(ward__in=ws)
        if u.effective_role=="doctor": r=r.filter(encounter__doctor__user=u)
        cols=["id","status","ward_id","priority","kind","requested_date","accessible"]
        if u.effective_role in DOC+WARD: cols.append("reason")
        return r.values(*cols,patient_id=F("encounter__patient_id"),requesting_doctor=F("encounter__doctor_id"))
    if resource in ("assignments","admissions"):
        p=placements(u)
        if ward or u.effective_role!="doctor": p=p.filter(bed__room__ward__in=ws)
        if resource=="admissions": p=p.filter(ended=None)
        cols=["id","stay_id","bed_id","started","ended","stay__patient_id","bed__room__ward__name"]
        if u.effective_role in DOC+NURSE+WARD: cols.extend(["stay__request__encounter_id","stay__request__encounter__appointment_id"])
        return p.values(*cols)
    if resource=="reservations":
        return Reservation.objects.filter(bed__room__ward__in=ws,ended=None,expires__gt=timezone.now()).values("id","bed_id","request_id","expires","actor_id")
    if resource in ("transfers","handovers"):
        t=Transfer.objects.filter(Q(source__bed__room__ward__in=ws)|Q(destination__room__ward__in=ws))
        if u.effective_role=="doctor": t=t.filter(source__stay__request__encounter__doctor__user=u)
        if u.effective_role=="nurse": t=t.filter(Q(source__in=placements(u).filter(ended=None))|Q(destination__room__ward__in=WardDuty.objects.filter(nurse=u,expires__gt=timezone.now()).values("ward_id"),status="accepted"))
        cols=["id","source__stay_id","source__bed_id","destination_id","status","created","sender_id","receiver_id"]
        if resource=="handovers":
            # Earlier releases already recorded both timestamps in the event history.
            events=Event.objects.filter(record=OuterRef("pk")).order_by("created","pk")
            t=t.annotate(sent_at=Subquery(events.filter(action="handover").values("created")[:1]),
                         acknowledged_at=Subquery(events.filter(action="acknowledge").values("created")[:1]))
            cols+=["source__stay__patient_id","source__bed__room__ward_id","destination__room__ward_id",
                   "sent_at","acknowledged_at","summary","concerns","tasks","precautions"]
        return t.values(*cols)
    if resource=="discharges":
        d=Discharge.objects.filter(stay_id__in=placements(u).filter(ended=None).values("stay_id"))
        cols=["id","stay_id","expected","authorized"]
        if u.effective_role in WARD+DOC+NURSE: cols+=["tasks","follow_up","medication_review","instructions","transport","disposition","document_id"]
        return d.values(*cols)
    if resource=="turnover":
        return Turnover.objects.filter(assignment__bed__room__ward__in=ws,finished=None).values("id","cleaner_id","created",bed=F("assignment__bed__code"),state=F("assignment__bed__hygiene"))
    if resource=="audit":
        events=Event.objects.all() if u.effective_role=="system_admin" else Event.objects.filter(campus_id=u.location_id)
        return events.values("id","campus_id","actor_id","action","record","created","before","after")
    raise ValidationError("Unknown resource.")


def reports(u,params):
    if u.effective_role not in READERS["reports"]: raise PermissionDenied("Aggregate reports require an operations role.")
    ws=wards(u)
    if params.get("ward"):
        if not params["ward"].isdigit(): raise ValidationError("Invalid ward.")
        ws=ws.filter(pk=int(params["ward"]))
    campus_param=params.get("campus")
    if campus_param:
        if not campus_param.isdigit(): raise ValidationError("Invalid campus.")
        ws=ws.filter(department__location_id=int(campus_param))
    b=board(u).filter(room__ward__in=ws)
    a=Assignment.objects.filter(bed__room__ward__in=ws)
    live=a.filter(ended=None)
    from .models import Stay
    from django.db.models.functions import TruncDate
    starts=Stay.objects.filter(request__ward__in=ws)
    # Attribute departure to the final occupied ward, even after a campus transfer.
    finishes=Stay.objects.filter(departed__isnull=False,placements__bed__room__ward__in=ws,placements__ended=F("departed"))
    moves=Transfer.objects.filter(destination__room__ward__in=ws)
    def by(qs,field):
        return list(qs.values(field).annotate(count=Count("pk")).order_by(field))
    def daily(qs,field):
        return by(qs.annotate(day=TruncDate(field)),"day")
    def hours(qs,expression):
        v=qs.aggregate(mean=Avg(expression))["mean"]
        return round(v.total_seconds()/3600,2) if v is not None else None
    return {"active_inpatients":live.count(),"bed_states":by(b,"state"),
            "ward_capacity":list(b.values("room__ward__id","room__ward__name").annotate(beds=Count("pk"),occupied_beds=Count("pk",filter=Q(occupied=True))).order_by("room__ward__id")),
            "campus_capacity":list(b.values("room__ward__department__location__name").annotate(beds=Count("pk"),occupied_beds=Count("pk",filter=Q(occupied=True))).order_by("room__ward__department__location__name")),
            "daily_admissions":daily(starts,"started"),"daily_discharges":daily(finishes,"departed"),
            "pending_transfers":moves.filter(status__in=["requested","accepted"]).count(),
            "mean_stay_hours":hours(finishes,F("departed")-F("started")),
            "mean_transfer_hours":hours(moves.filter(status="completed"),F("completed")-F("created")),
            "admission_status":by(Request.objects.filter(ward__in=ws),"status"),
            "dispositions":by(Discharge.objects.filter(stay__in=finishes),"disposition")}

def chart_stay(visit):
    if not visit: return None
    a=Assignment.objects.filter(stay__request__encounter=visit,ended=None).select_related("bed__room__ward","stay").first()
    if not a: return None
    return {"stay":a.stay_id,"ward":a.bed.room.ward.name,"bed":a.bed.code,
            "nurses":list(visit.nursing_assignments.filter(revoked=None,expires__gt=timezone.now()).values_list("nurse__username",flat=True)),
            "transfers":list(Transfer.objects.filter(source__stay=a.stay,status="completed").order_by("completed").values_list("destination__code",flat=True))}
