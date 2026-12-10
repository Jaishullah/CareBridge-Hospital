"""Transactional RIS commands for synthetic workflow acceptance."""
import hashlib
import json
import re
from django.db import connection, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, NotFound
from care.models import Department, User
from care.services import Conflict
from ehr.models import Encounter
from nursing.views import ExplicitTime
from .models import Procedure, Equipment, Credential, ImagingOrder, Screening, Report, Communication, Event

from datetime import timedelta
from .models import OperationalPolicy, StaffAppointment, StaffAbsence, MaintenanceWindow, OrderMessage, QualityIssue, IssueReview

MODALITIES=["DX","CT","MR","US"]
ADMIN=["admin"]
BOOK=["rad_scheduler"]
TECH=["rad_tech"]
READ=["radiologist"]
DOCTOR=["doctor"]
ACTIONS={}


def action(command_name,roles,**fields):
    def register(fn):
        ACTIONS[command_name]=(roles,fields,fn)
        return fn
    return register


def ensure(condition,message):
    if not condition:
        raise Conflict(message)


def credential(user,modality):
    return Credential.objects.filter(staff=user,campus_id=user.location_id,active=True,
                                     modality=modality,expires__gt=timezone.now()).exists()


def scoped(u):
    qs=ImagingOrder.objects.select_related("procedure","encounter").filter(procedure__campus_id=u.location_id)
    role=u.effective_role
    if role=="rad_scheduler": return qs
    if role=="doctor": return qs.filter(requester=u)
    if role in ("rad_tech","radiologist"):
        modes=Credential.objects.filter(staff=u,campus_id=u.location_id,active=True,expires__gt=timezone.now()).values("modality")
        return qs.filter(procedure__modality__in=modes,**{"reader" if role=="radiologist" else "technologist":u})
    return qs.none()


def current(u,order,revision,states):
    item=get_object_or_404(scoped(u),pk=order)
    ensure(item.revision==revision and item.state in states,"Stale revision or invalid workflow state.")
    return item


def change(item,state=None):
    if state: item.state=state
    item.revision+=1
    item.save()
    return item


@action("procedure",ADMIN,code=32,name=100,modality=MODALITIES,contrast="bool")
def procedure(u,**args):
    return Procedure.objects.create(campus_id=u.location_id,**args)


@action("equipment",ADMIN,department="id",room=60,name=80,modality=MODALITIES)
def equipment(u,department,**args):
    dept=get_object_or_404(Department,pk=department,location_id=u.location_id)
    return Equipment.objects.create(department=dept,**args)


@action("availability",ADMIN,equipment="id",available="bool",reason=300)
def availability(u,equipment,available,reason):
    unit=get_object_or_404(Equipment,pk=equipment,department__location_id=u.location_id)
    unit.available=available
    unit.save(update_fields=["available"])
    return unit


@action("credential",ADMIN,staff="id",modality=MODALITIES,expires="time")
def grant(u,staff,modality,expires):
    member=get_object_or_404(User,pk=staff,is_active=True,role__in=TECH+READ,location_id=u.location_id)
    ensure(expires>timezone.now(),"Future expiry required.")
    return Credential.objects.create(staff=member,campus_id=u.location_id,modality=modality,expires=expires,issuer=u)


@action("revoke",ADMIN,credential="id",reason=300)
def revoke(u,credential,reason):
    c=get_object_or_404(Credential,pk=credential,campus_id=u.location_id)
    c.active=False
    c.save(update_fields=["active"])
    return c


@action("request",DOCTOR,encounter="uuid",procedure="id",indication=2000,priority=["routine","urgent"])
def request_order(u,encounter,procedure,**args):
    from emergency.services import orderable_encounters
    visit=get_object_or_404(orderable_encounters(u).select_for_update(of=("self",)),pk=encounter)
    proc=get_object_or_404(Procedure,pk=procedure,campus_id=u.location_id,active=True)
    return ImagingOrder.objects.create(encounter=visit,procedure=proc,requester=u,**args)


@action("schedule",BOOK,order="id",revision="id",equipment="id",technologist="id",reader="id",starts="time",ends="time")
def schedule(u,order,revision,equipment,technologist,reader,starts,ends):
    item=current(u,order,revision,["requested","waitlisted","scheduled"])
    unit=get_object_or_404(Equipment,pk=equipment,available=True,modality=item.procedure.modality,department__location_id=u.location_id)
    tech=get_object_or_404(User,pk=technologist,is_active=True,role="rad_tech",location_id=u.location_id)
    reader=get_object_or_404(User,pk=reader,is_active=True,role="radiologist",location_id=u.location_id)
    ensure(ends>starts and ends>timezone.now(),"Invalid appointment interval.")
    ensure(not StaffAbsence.objects.filter(staff__in=[tech,reader],starts__lt=ends,ends__gt=starts).exists(),"Assigned staff unavailable.")
    for staff in [tech,reader]:
        ensure(Credential.objects.filter(staff=staff,campus_id=u.location_id,active=True,modality=item.procedure.modality,expires__gt=ends).exists(),"Credentials must cover the examination.")
    ensure(not MaintenanceWindow.objects.filter(equipment=unit,starts__lt=ends,ends__gt=starts).exists(),"Equipment maintenance overlaps the appointment.")
    overlaps=ImagingOrder.objects.filter(starts__lt=ends,ends__gt=starts,state__in=["scheduled","arrived","in_progress"]).exclude(pk=item.pk)
    ensure(not overlaps.filter(Q(equipment=unit)|Q(equipment__department=unit.department,equipment__room=unit.room)|
          Q(technologist=tech)|Q(encounter__patient_id=item.encounter.patient_id)).exists(),"Resource or patient already booked.")
    item.equipment,item.technologist,item.reader,item.starts,item.ends=unit,tech,reader,starts,ends
    return change(item,"scheduled")


@action("cancel",BOOK+DOCTOR,order="id",revision="id",reason=300)
def cancel(u,order,revision,reason):
    return change(current(u,order,revision,["requested","scheduled","arrived"]),"cancelled")


@action("arrive",TECH,order="id",revision="id",patient_identifier=80)
def arrive(u,order,revision,patient_identifier):
    item=current(u,order,revision,["scheduled"])
    ensure(patient_identifier==f"CB-{item.encounter.patient_id:08d}","Identifier mismatch.")
    return change(item,"arrived")


@action("screen",TECH,order="id",revision="id",policy=120,preparation=1500,mri=1500,contrast=1500,decision=["hold","reviewed"])
def screen(u,order,revision,**values):
    item=current(u,order,revision,["arrived"])
    from .models import ScreeningTemplate
    ensure(not ScreeningTemplate.objects.filter(procedure=item.procedure).exists(),"Complete the configured questionnaire.")
    Screening.objects.create(order=item,reviewer=u,**values)
    return change(item)


@action("authorize-screening",READ,order="id",revision="id",policy=120,decision=["hold","reviewed"])
def authorize_screening(u,order,revision,policy,decision):
    item=current(u,order,revision,["arrived"])
    prior=item.screening_set.order_by("-pk").first()
    ensure(prior and prior.reviewer_id==item.technologist_id and prior.decision=="reviewed","Current technologist documentation required.")
    Screening.objects.create(order=item,reviewer=u,policy=policy,preparation=prior.preparation,mri=prior.mri,
                             contrast=prior.contrast,decision=decision)
    return change(item)


@action("start",TECH,order="id",revision="id")
def start(u,order,revision):
    item=current(u,order,revision,["arrived"])
    ensure(not MaintenanceWindow.objects.filter(equipment=item.equipment,starts__lte=timezone.now(),ends__gt=timezone.now()).exists(),"Equipment under maintenance.")
    last=item.screening_set.order_by("-pk").first()
    ensure(last and last.decision=="reviewed" and item.equipment.available,"Screening or equipment review pending.")
    from .models import ScreeningAnswers,ScreeningTemplate
    template=ScreeningTemplate.objects.filter(procedure=item.procedure).order_by("-version").first()
    if template:
        tech_record=item.screening_set.filter(reviewer=item.technologist).order_by("-pk").first()
        ensure(ScreeningAnswers.objects.filter(screening=tech_record,template=template).exists(),"Updated questionnaire required.")
    if item.procedure.modality=="MR" or item.procedure.contrast:
        ensure(last.reviewer_id==item.reader_id and credential(item.reader,item.procedure.modality)
               and item.reader.is_active and item.reader.effective_role=="radiologist","Assigned radiologist review required.")
    return change(item,"in_progress")


@action("complete",TECH,order="id",revision="id",study_uid=64)
def complete(u,order,revision,study_uid):
    item=current(u,order,revision,["in_progress"])
    ensure(re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*))+",study_uid) is not None,"Invalid study UID syntax.")
    item.study_uid=study_uid
    return change(item,"completed")


@action("draft",READ,order="id",revision="id",findings=6000,impression=3000)
def draft(u,order,revision,**values):
    item=current(u,order,revision,["completed","draft"])
    latest=item.report_set.order_by("-version").first()
    Report.objects.create(order=item,version=latest.version+1 if latest else 1,author=u,reason=latest.reason if latest else "",**values)
    return change(item,"draft")


@action("finalize",READ,order="id",revision="id",confirm="bool")
def finalize(u,order,revision,confirm):
    item=current(u,order,revision,["draft"])
    ensure(confirm,"Explicit confirmation required.")
    report=item.report_set.latest("version")
    report.signed=timezone.now()
    report.save(update_fields=["signed"])
    return change(item,"final")


@action("release",READ,order="id",revision="id")
def release(u,order,revision):
    item=current(u,order,revision,["final"])
    r=item.report_set.latest("version")
    r.released=timezone.now()
    r.save(update_fields=["released"])
    return change(item,"released")


@action("amend",READ,order="id",revision="id",findings=6000,impression=3000,reason=300)
def amend(u,order,revision,**values):
    item=current(u,order,revision,["final","released"])
    r=item.report_set.latest("version")
    Report.objects.create(order=item,author=u,version=r.version+1,**values)
    return change(item,"draft")


@action("notify",READ,order="id",revision="id",message=1500)
def notify(u,order,revision,message):
    item=current(u,order,revision,["final","released"])
    policy=OperationalPolicy.objects.filter(campus_id=u.location_id).first()
    c=Communication.objects.create(report=item.report_set.latest("version"),sender=u,recipient=item.requester,message=message,
            deadline=timezone.now()+timedelta(minutes=policy.acknowledge_minutes) if policy else None,
            policy_reference=policy.reference if policy else "")
    change(item)
    return c


@action("acknowledge",DOCTOR,communication="id")
def acknowledge(u,communication):
    c=get_object_or_404(Communication,pk=communication,recipient=u,report__order__in=scoped(u))
    ensure(not c.acknowledged,"Already acknowledged.")
    c.acknowledged=timezone.now()
    c.save(update_fields=["acknowledged"])
    return c


def field(spec):
    if isinstance(spec,int): return serializers.CharField(max_length=spec)
    if isinstance(spec,list): return serializers.ChoiceField(choices=spec)
    return {"bool":serializers.BooleanField,"uuid":serializers.UUIDField,"time":ExplicitTime,
            "id":lambda:serializers.IntegerField(min_value=1,max_value=2**63-1)}[spec]()


@transaction.atomic
def execute(user,name,data):
    if name not in ACTIONS: raise NotFound()
    roles,fields,command=ACTIONS[name]
    form=serializers.Serializer(data=data)
    form.fields.update({k:field(spec) for k,spec in fields.items()},request_key=serializers.UUIDField())
    if not isinstance(data,dict) or set(data)-set(form.fields): raise serializers.ValidationError("Unexpected fields.")
    form.is_valid(raise_exception=True)
    args=dict(form.validated_data)
    key=args.pop("request_key")
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(119802,15)")
    u=User.objects.select_for_update().get(pk=user.pk)
    if not u.is_active or not u.location_id or u.effective_role not in roles: raise PermissionDenied()
    fingerprint=hashlib.sha256(json.dumps([name,u.location_id,args],sort_keys=True,default=str).encode()).hexdigest()
    existing=Event.objects.filter(actor=u,key=key).first()
    if existing:
        ensure(fingerprint==existing.fingerprint,"Request key already used.")
        return existing,False
    obj=command(u,**args)
    order=obj if isinstance(obj,ImagingOrder) else obj.report.order if isinstance(obj,Communication) else None
    if order is None and "order" in args:
        order=ImagingOrder.objects.get(pk=args["order"])
    if order is None and "communication" in args:
        order=Communication.objects.get(pk=args["communication"]).report.order
    return Event.objects.create(actor=u,campus_id=u.location_id,order=order,action=name,key=key,result=obj.pk,
        revision=order.revision if order else None,fingerprint=fingerprint,note=args.get("reason","")),True


@action("communication-step",READ,communication="id",kind=["attempt","escalation","closed"],detail=500)
def communication_step(u,communication,kind,detail):
    from .models import CommunicationStep
    c=get_object_or_404(Communication,pk=communication,report__order__in=scoped(u))
    ensure(not c.communicationstep_set.filter(kind="closed").exists(),"Communication already closed.")
    ensure(kind!="closed" or c.acknowledged,"Acknowledgement required before closure.")
    return CommunicationStep.objects.create(communication=c,actor=u,kind=kind,detail=detail)


@action("quality-issue",TECH+READ,order="id",revision="id",category=["identity","equipment","images","workflow","other"],description=1500)
def quality_issue(u,order,revision,category,description):
    from .models import QualityIssue
    item=current(u,order,revision,["scheduled","arrived","in_progress","completed","draft","final","released"])
    issue=QualityIssue.objects.create(order=item,reporter=u,category=category,description=description)
    change(item)
    return issue


@action("procedure-details",ADMIN,procedure="id",body_region=80,laterality=["left","right","bilateral","unspecified","not_applicable"],duration_minutes="id",preparation=1500)
def procedure_details(u,procedure,**values):
    item=get_object_or_404(Procedure,pk=procedure,campus_id=u.location_id)
    ensure(values["duration_minutes"]<=1440,"Duration exceeds a day.")
    for key,value in values.items(): setattr(item,key,value)
    item.save(update_fields=list(values))
    return item


@action("request-with-question",DOCTOR,encounter="uuid",procedure="id",indication=2000,priority=["routine","urgent"],clinical_question=1500)
def question_order(u,**values):
    return request_order(u,**values)


@action("triage",BOOK,order="id",revision="id",decision=["clarification","rejected","waitlisted"],reason=500)
def triage(u,order,revision,decision,reason):
    item=current(u,order,revision,["requested","waitlisted"])
    OrderMessage.objects.create(order=item,actor=u,kind=decision,text=reason)
    return change(item,decision)


@action("respond",DOCTOR,order="id",revision="id",answer=1500)
def respond(u,order,revision,answer):
    item=current(u,order,revision,["clarification"])
    OrderMessage.objects.create(order=item,actor=u,kind="clarification response",text=answer)
    return change(item,"requested")


@action("maintenance",ADMIN,equipment="id",starts="time",ends="time",reason=300)
def maintenance(u,equipment,starts,ends,reason):
    unit=get_object_or_404(Equipment,pk=equipment,department__location_id=u.location_id)
    ensure(starts<ends and ends>timezone.now(),"Invalid maintenance interval.")
    ensure(not ImagingOrder.objects.filter(equipment=unit,starts__lt=ends,ends__gt=starts,
          state__in=["scheduled","arrived","in_progress"]).exists(),"Reschedule conflicting examinations first.")
    return MaintenanceWindow.objects.create(equipment=unit,actor=u,starts=starts,ends=ends,reason=reason)


@action("structured-draft",READ,order="id",revision="id",findings=6000,impression=3000,technique=1500,comparison=1500,limitations=1500)
def structured_draft(u,**values):
    return draft(u,**values)


@action("issue-review",READ,issue="id",stage=["investigating","corrective_action","closed"],detail=1500)
def issue_review(u,issue,stage,detail):
    item=get_object_or_404(QualityIssue,pk=issue,order__in=scoped(u))
    last=item.issuereview_set.order_by("-id").first()
    previous=last.stage if last else "open"
    ensure(stage in {"open":["investigating"],"investigating":["corrective_action"],"corrective_action":["corrective_action","closed"]}.get(previous,[]),"Invalid issue transition.")
    return IssueReview.objects.create(issue=item,actor=u,stage=stage,detail=detail)


@action("screening-template",ADMIN,procedure="id",policy=120,prompts=2000)
def screening_template(u,procedure,policy,prompts):
    from .models import ScreeningTemplate
    proc=get_object_or_404(Procedure,pk=procedure,campus_id=u.location_id)
    labels=[v.strip() for v in prompts.splitlines() if v.strip()]
    ensure(0<len(labels)<=25 and len(set(labels))==len(labels),"Provide one unique prompt per line.")
    last=ScreeningTemplate.objects.filter(procedure=proc).order_by("-version").first()
    return ScreeningTemplate.objects.create(procedure=proc,version=last.version+1 if last else 1,policy=policy,prompts=labels,author=u)


@action("screen-with-template",TECH,order="id",revision="id",template="id",answers=4000,preparation=1500,mri=1500,contrast=1500,decision=["hold","reviewed"])
def screen_structured(u,order,revision,template,answers,**values):
    from .models import ScreeningAnswers,ScreeningTemplate
    item=current(u,order,revision,["arrived"])
    current_template=ScreeningTemplate.objects.filter(procedure=item.procedure).order_by("-version").first()
    ensure(current_template and current_template.pk==template,"Use the current procedure template.")
    try: data=json.loads(answers)
    except ValueError: raise serializers.ValidationError("Expected a JSON object.") from None
    ensure(isinstance(data,dict) and set(data)==set(current_template.prompts) and all(isinstance(v,str) and v.strip() for v in data.values()),
           "Answer each configured prompt.")
    entry=Screening.objects.create(order=item,reviewer=u,policy=current_template.policy,**values)
    ScreeningAnswers.objects.create(screening=entry,template=current_template,answers=data)
    return change(item)


@action("no-show",BOOK,order="id",revision="id",reason=500)
def no_show(u,order,revision,reason):
    item=current(u,order,revision,["scheduled"])
    ensure(timezone.now()>=item.ends,"The appointment interval has not ended.")
    OrderMessage.objects.create(order=item,actor=u,kind="no_show",text=reason)
    return change(item,"no_show")


@action("acknowledgement-policy",ADMIN,reference=120,minutes="id")
def acknowledgement_policy(u,reference,minutes):
    ensure(minutes<=43200,"Unsupported interval.")
    return OperationalPolicy.objects.update_or_create(campus_id=u.location_id,defaults={
        "reference":reference,"acknowledge_minutes":minutes,"updated_by":u})[0]


@action("staff-appointment",ADMIN,staff="id",department="id",supervisor="id",qualifications=1500)
def staff_appointment(u,staff,department,supervisor,qualifications):
    member=get_object_or_404(User,pk=staff,role__in=TECH+READ,location_id=u.location_id,is_active=True)
    manager=get_object_or_404(User,pk=supervisor,role__in=ADMIN+READ,location_id=u.location_id,is_active=True)
    ensure(member!=manager,"Select another supervisor.")
    dept=get_object_or_404(Department,pk=department,location_id=u.location_id)
    return StaffAppointment.objects.update_or_create(staff=member,defaults={"department":dept,"supervisor":manager,"qualifications":qualifications})[0]


@action("staff-absence",ADMIN,staff="id",starts="time",ends="time")
def absence(u,staff,starts,ends):
    member=get_object_or_404(User,pk=staff,role__in=TECH+READ,is_active=True,location_id=u.location_id)
    ensure(starts<ends and ends>timezone.now(),"Invalid absence interval.")
    bookings=ImagingOrder.objects.filter(state__in=["scheduled","arrived","in_progress"],starts__lt=ends,ends__gt=starts)
    ensure(not bookings.filter(Q(reader=member)|Q(technologist=member)).exists(),"Resolve existing bookings first.")
    return StaffAbsence.objects.create(staff=member,starts=starts,ends=ends,actor=u)
