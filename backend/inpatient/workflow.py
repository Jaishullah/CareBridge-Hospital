"""Validated, idempotent inpatient commands. Operational state is derived under lock."""
import hashlib
import json
from datetime import timedelta
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers as s
from rest_framework.exceptions import PermissionDenied, ValidationError
from care.models import Department, HospitalLocation, User
from care.pharmacy import lock_request
from care.services import Conflict
from ehr.models import Encounter, NursingAssignment, ClinicalDocument
from .models import (WardDuty, StayNurse, Ward, Room, Bed, Request, Reservation, Stay, Assignment, Transfer,
                     Discharge, Turnover, Event, Command)

ACTIONS = {}
ADMIN = ("admin","system_admin")
OPS = ("bed_manager","admissions")
WARD = ("ward_manager",)
CLEAN = ("housekeeping",)
DOC = ("doctor",)
NURSE = ("nurse",)
MISSING = "The record is outside your assignment."


def action(name, roles, fields):
    def register(fn):
        ACTIONS[name] = (roles, fields, fn)
        return fn
    return register


def field(spec):
    if spec=="id": return s.IntegerField(min_value=1)
    if spec=="uuid": return s.UUIDField()
    if spec=="date": return s.DateField()
    if spec=="bool": return s.BooleanField()
    if spec=="minutes": return s.IntegerField(min_value=1,max_value=1440)
    if isinstance(spec,list): return s.ChoiceField(choices=spec)
    return s.CharField(max_length=spec)


def campus(user, location_id):
    if user.effective_role!="system_admin" and (not user.location_id or user.location_id!=location_id):
        raise PermissionDenied(MISSING)


def ward_access(user, ward):
    campus(user, ward.department.location_id)
    if user.effective_role=="ward_manager" and ward.manager_id!=user.pk:
        raise PermissionDenied(MISSING)


def check(condition, message):
    if not condition: raise Conflict(message)


def log(user, name, obj, ward, before="", after="", reason=""):
    Event.objects.create(actor=user,action=name,record=obj.pk,campus_id=ward.department.location_id,
                         before=before,after=after,reason=reason)
    return obj


@transaction.atomic
def execute(user,name,data):
    roles, specs, function = ACTIONS[name]
    if user.effective_role not in roles or (not user.location_id and user.effective_role!="system_admin"):
        raise PermissionDenied(MISSING)
    if not isinstance(data,dict) or set(data)-set(specs)-{"request_key"}:
        raise ValidationError("Unexpected command fields.")
    form=s.Serializer(data=data)
    form.fields.update({k:field(v) for k,v in specs.items()})
    form.fields["request_key"]=s.UUIDField()
    form.is_valid(raise_exception=True)
    values=dict(form.validated_data)
    key=values.pop("request_key")
    fingerprint=hashlib.sha256(json.dumps([name,user.location_id,values],sort_keys=True,default=str).encode()).hexdigest()
    lock_request(key)
    prior=Command.objects.filter(actor=user,key=key).first()
    if prior:
        check(prior.fingerprint==fingerprint,"This key was used for another command.")
        return prior.record, False
    # One ADT writer at a time also orders locks during cross-campus moves and expiry.
    # Bed and assignment uniqueness remain database-enforced independently.
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(119802,13)")
    if name == "admit":
        values["command_key"] = key
    result=function(user,**values)
    Command.objects.create(actor=user,key=key,record=result.pk,fingerprint=fingerprint)
    return result.pk, True


@action("create-ward",ADMIN,dict(department="id",manager="id",name=120,code=32,kind=60,building=80,floor=32))
def create_ward(u,department,manager,**values):
    dep=get_object_or_404(Department,pk=department)
    campus(u,dep.location_id)
    manager=get_object_or_404(User,pk=manager,location_id=dep.location_id,role="ward_manager",is_active=True)
    w=Ward.objects.create(department=dep,manager=manager,**values)
    return log(u,"create-ward",w,w,after="active")


@action("create-room",ADMIN+WARD,dict(ward="id",number=32,kind=60,capacity="id",accessible="bool",restricted="bool"))
def create_room(u,ward,**values):
    w=get_object_or_404(Ward,pk=ward)
    ward_access(u,w)
    if values["capacity"]>1000: raise ValidationError("Room capacity exceeds 1000.")
    room=Room.objects.create(ward=w,**values)
    return log(u,"create-room",room,w,after="active")


@action("create-bed",ADMIN+("bed_manager",),dict(room="id",code=40,kind=60))
def create_bed(u,room,**values):
    room=get_object_or_404(Room.objects.select_for_update(),pk=room)
    ward_access(u,room.ward)
    check(room.bed_set.count()<room.capacity,"Room capacity is full.")
    return log(u,"create-bed",Bed.objects.create(room=room,**values),room.ward,after="operational")


@action("set-bed-status",("bed_manager",)+WARD,dict(bed="id",status=["operational","blocked","out_of_service","maintenance"],reason=500))
def set_bed(u,bed,status,reason):
    b=get_object_or_404(Bed.objects.select_for_update(),pk=bed)
    ward_access(u,b.room.ward)
    check(not Assignment.objects.filter(bed=b,ended=None).exists(),"Move the occupant first.")
    before=b.operational
    b.operational=status
    b.save(update_fields=["operational"])
    return log(u,"set-bed-status",b,b.room.ward,before,status,reason)


@action("set-location-status",ADMIN+WARD,dict(level=["ward","room"],location="id",active="bool",reason=500))
def set_location(u,level,location,active,reason):
    obj=get_object_or_404(Ward if level=="ward" else Room,pk=location)
    ward=obj if level=="ward" else obj.ward
    ward_access(u,ward)
    if not active:
        filters={"bed__room__ward":ward} if level=="ward" else {"bed__room":obj}
        check(not Assignment.objects.filter(**filters,ended=None).exists(),"Move all occupants first.")
    before=str(obj.active)
    obj.active=active
    obj.save(update_fields=["active"])
    return log(u,"set-"+level,obj,ward,before,str(active),reason)


@action("request-admission",DOC,dict(encounter="uuid",ward="id",reason=500,kind=80,priority=["routine","urgent","immediate"],requested_date="date",accessible="bool"))
def request_admission(u,encounter,ward,**values):
    from emergency.services import orderable_encounters
    visit=get_object_or_404(orderable_encounters(u).select_for_update(of=("self",)),pk=encounter)
    w=get_object_or_404(Ward,pk=ward,active=True,department__location_id=visit.campus_id)
    ward_access(u,w)
    check(not visit.signed,"Open a current clinical encounter before requesting admission.")
    check(not Request.objects.filter(encounter=visit,status__in=["pending","approved","waitlisted","admitted"]).exists(),"This encounter already has an admission request.")
    return log(u,"request-admission",Request.objects.create(encounter=visit,ward=w,**values),w,after="pending")


def end_reservations(u,rows,action):
    for res in rows.filter(ended=None):
        res.ended=timezone.now()
        res.save(update_fields=["ended"])
        log(u,action,res,res.bed.room.ward,"reserved","ended")


@action("decide-request",("admissions",)+DOC,dict(request="id",decision=["approved","waitlisted","cancelled"],reason=500))
def decide(u,request,decision,reason):
    r=get_object_or_404(Request.objects.select_for_update(),pk=request)
    ward_access(u,r.ward)
    if u.effective_role=="doctor" and (r.encounter.doctor.user_id!=u.pk or decision!="cancelled"):
        raise PermissionDenied(MISSING)
    check(r.status in ["pending","approved","waitlisted"] and r.status!=decision,"Request is no longer eligible.")
    before=r.status
    r.status=decision
    r.save(update_fields=["status"])
    if decision!="approved": end_reservations(u,Reservation.objects.filter(request=r),"cancel-reservation")
    return log(u,"decide-request",r,r.ward,before,decision,reason)


def check_bed(u,b,r,admitting=False):
    w=b.room.ward
    ward_access(u,w)
    check(w.active and b.room.active and not b.room.maintenance and not b.room.restricted and b.operational=="operational"
          and b.hygiene=="ready","Bed is unavailable or restricted.")
    check(not r.accessible or b.room.accessible,"An accessible room is required.")
    check(not admitting or r.ward_id==w.pk,"Select the approved ward.")
    check(not Assignment.objects.filter(bed=b,ended=None).exists(),"Bed is occupied.")
    end_reservations(u,Reservation.objects.filter(bed=b,expires__lte=timezone.now()),"expire-reservation")
    check(not Reservation.objects.filter(bed=b,ended=None).exclude(request=r).exists(),"Bed is reserved.")


@action("reserve",OPS,dict(request="id",bed="id",minutes="minutes"))
def reserve(u,request,bed,minutes):
    r=get_object_or_404(Request,pk=request)
    ward_access(u,r.ward)
    check(r.status=="approved","Approval is required.")
    b=get_object_or_404(Bed.objects.select_for_update(),pk=bed)
    check_bed(u,b,r,True)
    end_reservations(u,Reservation.objects.filter(request=r,expires__lte=timezone.now()),"expire-reservation")
    res=Reservation.objects.create(request=r,bed=b,actor=u,expires=timezone.now()+timedelta(minutes=minutes))
    return log(u,"reserve",res,r.ward,after="reserved")


@action("cancel-reservation",OPS,dict(reservation="id",reason=500))
def cancel_res(u,reservation,reason):
    res=get_object_or_404(Reservation,pk=reservation)
    ward_access(u,res.bed.room.ward)
    check(not res.ended,"Already ended.")
    res.ended=timezone.now()
    res.save(update_fields=["ended"])
    return log(u,"cancel-reservation",res,res.bed.room.ward,"reserved","ended",reason)


@action("admit",OPS,dict(request="id",bed="id",verified_patient="id"))
def admit(u,request,bed,verified_patient,command_key):
    r=get_object_or_404(Request.objects.select_for_update(),pk=request)
    ward_access(u,r.ward)
    check(r.status=="approved" and r.encounter.patient_id==verified_patient,"Verify the approval and patient identity.")
    from emergency.services import check_inpatient_handoff, finish_inpatient_handoff
    emergency_visit = check_inpatient_handoff(r)
    visit=Encounter.objects.select_for_update().get(pk=r.encounter_id)
    check(not visit.signed,"Encounter is already signed.")
    b=get_object_or_404(Bed.objects.select_for_update(),pk=bed)
    check_bed(u,b,r,True)
    check(not Stay.objects.filter(patient_id=verified_patient,departed=None).exists(),"Patient already admitted.")
    stay=Stay.objects.create(request=r,patient_id=verified_patient)
    Assignment.objects.create(stay=stay,bed=b)
    r.status="admitted"
    r.save(update_fields=["status"])
    end_reservations(u,Reservation.objects.filter(request=r),"end-reservation")
    finish_inpatient_handoff(emergency_visit,u,stay,command_key)
    return log(u,"admit",stay,r.ward,"approved","occupied")


def current(stay):
    return get_object_or_404(Assignment.objects.select_related("bed__room__ward__department","stay__request__encounter__doctor"),stay_id=stay,ended=None)


def owner(u,placement):
    if placement.stay.request.encounter.doctor.user_id!=u.pk: raise PermissionDenied(MISSING)


def release_bed(u,assignment):
    assignment.ended=timezone.now()
    assignment.save(update_fields=["ended"])
    NursingAssignment.objects.filter(pk__in=StayNurse.objects.filter(placement=assignment).values("ehr_assignment_id"),revoked=None).update(revoked=assignment.ended)
    bed=assignment.bed
    bed.hygiene="awaiting_cleaning"
    bed.save(update_fields=["hygiene"])
    task=Turnover.objects.create(assignment=assignment)
    log(u,"turnover-created",task,bed.room.ward,"occupied",bed.hygiene)


@action("request-transfer",WARD+("bed_manager",)+DOC,dict(stay="id",destination="id",reason=500))
def transfer(u,stay,destination,reason):
    src=current(stay)
    ward_access(u,src.bed.room.ward)
    if u.effective_role=="doctor": owner(u,src)
    dest=get_object_or_404(Bed,pk=destination,room__ward__department__location__hospital_id=src.bed.room.ward.department.location.hospital_id)
    check(dest.pk!=src.bed_id,"Select another bed.")
    check(not Discharge.objects.filter(stay_id=stay,authorized__isnull=False).exists(),"Discharge already authorized.")
    obj=Transfer.objects.create(source=src,destination=dest,reason=reason)
    return log(u,"request-transfer",obj,src.bed.room.ward,"occupied","requested",reason)


@action("accept-transfer",WARD+("bed_manager",),dict(transfer="id"))
def accept(u,transfer):
    t=get_object_or_404(Transfer,pk=transfer)
    check_bed(u,t.destination,t.source.stay.request)
    check(t.status=="requested","Transfer is not pending.")
    t.status="accepted"
    t.save(update_fields=["status"])
    return log(u,"accept-transfer",t,t.destination.room.ward,"requested","accepted")


@action("handover",WARD+DOC+NURSE,dict(transfer="id",summary=1500,concerns=500,tasks=500,precautions=500))
def handover(u,transfer,**data):
    t=get_object_or_404(Transfer,pk=transfer)
    ward_access(u,t.source.bed.room.ward)
    if u.effective_role=="doctor": owner(u,t.source)
    if u.effective_role=="nurse" and not t.source.stay.request.encounter.nursing_assignments.filter(nurse=u,expires__gt=timezone.now(),revoked=None).exists(): raise PermissionDenied(MISSING)
    check(t.status=="accepted" and not t.sender_id,"Handover requires an accepted transfer.")
    for k,v in data.items(): setattr(t,k,v)
    t.sender=u
    t.save(update_fields=[*data,"sender"])
    return log(u,"handover",t,t.source.bed.room.ward,after="sent")


@action("acknowledge",WARD+NURSE,dict(transfer="id"))
def acknowledge(u,transfer):
    t=get_object_or_404(Transfer,pk=transfer)
    ward_access(u,t.destination.room.ward)
    if u.effective_role=="nurse" and not WardDuty.objects.filter(ward=t.destination.room.ward,nurse=u,expires__gt=timezone.now()).exists(): raise PermissionDenied(MISSING)
    check(t.status=="accepted" and t.sender_id and not t.receiver_id and t.sender_id!=u.pk,"A separate receiving staff member must acknowledge the handover.")
    t.receiver=u
    t.save(update_fields=["receiver"])
    return log(u,"acknowledge",t,t.destination.room.ward,"sent","acknowledged")


@action("complete-transfer",WARD+("bed_manager",),dict(transfer="id"))
def complete(u,transfer):
    t=get_object_or_404(Transfer,pk=transfer)
    check_bed(u,t.destination,t.source.stay.request)
    check(t.status=="accepted" and t.receiver_id and not t.source.ended,"Transfer requires acknowledgement and an active source.")
    release_bed(u,t.source)
    Assignment.objects.create(stay=t.source.stay,bed=t.destination)
    t.status="completed"
    t.completed=timezone.now()
    t.save(update_fields=["status","completed"])
    return log(u,"complete-transfer",t,t.destination.room.ward,"accepted","completed")


@action("cancel-transfer",WARD+("bed_manager",),dict(transfer="id",reason=500))
def cancel_move(u,transfer,reason):
    t=get_object_or_404(Transfer,pk=transfer)
    ward_access(u,t.source.bed.room.ward)
    check(t.status in ("requested","accepted"),"Completed moves require a compensating transfer.")
    before=t.status
    t.status="cancelled"
    t.save(update_fields=["status"])
    return log(u,"cancel-transfer",t,t.source.bed.room.ward,before,t.status,reason)


@action("assign-nurse",WARD+DOC,dict(stay="id",nurse="id",minutes="minutes"))
def assign_nurse(u,stay,nurse,minutes):
    a=current(stay)
    ward_access(u,a.bed.room.ward)
    if u.effective_role=="doctor": owner(u,a)
    visit=a.stay.request.encounter
    check(not visit.signed and visit.campus_id==a.bed.room.ward.department.location_id,"Clinical coverage must match the encounter campus.")
    nurse=get_object_or_404(User,pk=nurse,role="nurse",is_active=True,location_id=visit.campus_id)
    check(not visit.nursing_assignments.filter(nurse=nurse,revoked=None,expires__gt=timezone.now()).exists(),"Nurse already assigned.")
    record=NursingAssignment.objects.create(encounter=visit,nurse=nurse,assigned_by=u,expires=timezone.now()+timedelta(minutes=minutes))
    StayNurse.objects.create(placement=a,ehr_assignment=record)
    return log(u,"assign-nurse",record,a.bed.room.ward,after="assigned")


def discharge_scope(u,a):
    if u.effective_role=="doctor": owner(u,a)
    else: ward_access(u,a.bed.room.ward)


@action("plan-discharge",DOC+WARD,dict(stay="id",expected="date",tasks=500,follow_up=500,medication_review=120,transport=150,instructions=1000))
def plan(u,stay,**fields):
    a=current(stay)
    discharge_scope(u,a)
    check(not Discharge.objects.filter(stay_id=stay,authorized__isnull=False).exists(),"Discharge already authorized.")
    obj,_=Discharge.objects.update_or_create(stay_id=stay,defaults=fields)
    return log(u,"plan-discharge",obj,a.bed.room.ward,after="planned")


@action("authorize-discharge",DOC,dict(stay="id",document="id",disposition=120))
def authorize(u,stay,document,disposition):
    a=current(stay)
    owner(u,a)
    obj=get_object_or_404(Discharge,stay_id=stay)
    check(not obj.authorized,"Already authorized.")
    check(not Transfer.objects.filter(source=a,status__in=["requested","accepted"]).exists(),"Resolve the open transfer first.")
    doc=get_object_or_404(ClinicalDocument,pk=document,encounter=a.stay.request.encounter)
    obj.document=doc
    obj.disposition=disposition
    obj.clinician=u
    obj.authorized=timezone.now()
    obj.save()
    return log(u,"authorize-discharge",obj,a.bed.room.ward,"planned","authorized")


@action("depart",("admissions",),dict(stay="id",verified_patient="id"))
def depart(u,stay,verified_patient):
    a=current(stay)
    ward_access(u,a.bed.room.ward)
    check(a.stay.patient_id==verified_patient and Discharge.objects.filter(stay_id=stay,authorized__isnull=False).exists(),"Verify clinical authorization and patient identity.")
    release_bed(u,a)
    a.stay.departed=a.ended
    a.stay.save(update_fields=["departed"])
    a.stay.request.status="discharged"
    a.stay.request.save(update_fields=["status"])
    return log(u,"depart",a.stay,a.bed.room.ward,"occupied","departed")


@action("turnover-step",CLEAN+("bed_manager",),dict(turnover="id",step=["start","cleaned","inspect","exception"],reason=500))
def cleaning(u,turnover,step,reason):
    t=get_object_or_404(Turnover,pk=turnover)
    bed=t.assignment.bed
    ward_access(u,bed.room.ward)
    before=bed.hygiene
    check(not t.finished,"Task already closed.")
    if step=="inspect":
        if u.effective_role!="bed_manager": raise PermissionDenied(MISSING)
        check(before=="awaiting_inspection","Cleaning must be complete.")
        bed.hygiene="ready"
        t.finished=timezone.now()
    else:
        if u.effective_role!="housekeeping": raise PermissionDenied(MISSING)
        if step=="start":
            check(before=="awaiting_cleaning","Cleaning cannot start.")
            t.cleaner=u
            bed.hygiene="cleaning"
        else:
            check(before=="cleaning" and t.cleaner_id==u.pk,"Only the assigned cleaner can finish the task.")
            bed.hygiene="awaiting_inspection" if step=="cleaned" else "awaiting_cleaning"
    t.save()
    bed.save(update_fields=["hygiene"])
    return log(u,"turnover-step",t,bed.room.ward,before,bed.hygiene,reason)

@action("ward-duty",WARD,dict(ward="id",nurse="id",minutes="minutes"))
def duty(u,ward,nurse,minutes):
    w=get_object_or_404(Ward,pk=ward)
    ward_access(u,w)
    nurse=get_object_or_404(User,pk=nurse,role="nurse",is_active=True,location_id=w.department.location_id)
    duty,_=WardDuty.objects.update_or_create(ward=w,nurse=nurse,defaults={"expires":timezone.now()+timedelta(minutes=minutes)})
    return log(u,"ward-duty",duty,w,after="assigned")


@action("expire-reservation",OPS,dict(reservation="id"))
def expire(u,reservation):
    res=get_object_or_404(Reservation,pk=reservation)
    ward_access(u,res.bed.room.ward)
    check(not res.ended and res.expires<=timezone.now(),"Only an expired reservation can be closed.")
    end_reservations(u,Reservation.objects.filter(pk=res.pk),"expire-reservation")
    return res


@action("set-priority",("admissions",)+DOC,dict(request="id",priority=["routine","urgent","immediate"],reason=500))
def reprioritize(u,request,priority,reason):
    r=get_object_or_404(Request,pk=request)
    ward_access(u,r.ward)
    if u.effective_role=="doctor" and r.encounter.doctor.user_id!=u.pk: raise PermissionDenied(MISSING)
    check(r.status in ("pending","approved","waitlisted"),"Request is already closed.")
    before=r.priority
    r.priority=priority
    r.save(update_fields=["priority"])
    return log(u,"set-priority",r,r.ward,before,priority,reason)


@action("update-ward",ADMIN,dict(ward="id",name=120,kind=60,building=80,floor=32,manager="id",reason=500))
def update_ward(u,ward,manager,reason,**fields):
    w=get_object_or_404(Ward,pk=ward)
    ward_access(u,w)
    manager=get_object_or_404(User,pk=manager,location_id=w.department.location_id,role="ward_manager",is_active=True)
    prior=w.manager_id
    for k,v in fields.items(): setattr(w,k,v)
    w.manager=manager
    w.save(update_fields=[*fields,"manager"])
    return log(u,"update-ward",w,w,str(prior),str(manager.pk),reason)


@action("room-maintenance",ADMIN+WARD,dict(room="id",maintenance="bool",reason=500))
def room_maintenance(u,room,maintenance,reason):
    room=get_object_or_404(Room.objects.select_for_update(),pk=room)
    ward_access(u,room.ward)
    check(room.maintenance!=maintenance,"Room already has that maintenance status.")
    if maintenance:
        check(not Assignment.objects.filter(bed__room=room,ended=None).exists(),
              "Move occupants before starting room maintenance.")
    before=room.maintenance
    room.maintenance=maintenance
    room.save(update_fields=["maintenance"])
    return log(u,"room-maintenance",room,room.ward,str(before),str(maintenance),reason)


@action("update-room",ADMIN+WARD,dict(room="id",kind=60,capacity="id",accessible="bool",restricted="bool",reason=500))
def update_room(u,room,reason,**fields):
    room=get_object_or_404(Room,pk=room)
    ward_access(u,room.ward)
    check(room.bed_set.count()<=fields["capacity"]<=1000,"Capacity must cover the existing beds and be at most 1000.")
    if fields["restricted"] or (room.accessible and not fields["accessible"]):
        check(not Assignment.objects.filter(ended=None,bed__room=room).exists(),"Move occupants before restricting the room.")
    prior=room.capacity
    for k,v in fields.items(): setattr(room,k,v)
    room.save(update_fields=list(fields))
    return log(u,"update-room",room,room.ward,str(prior),str(room.capacity),reason)
