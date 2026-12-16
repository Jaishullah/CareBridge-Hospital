"""Nursing commands run inside the shared ADT transaction boundary in views.py."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID
from django.conf import settings
from .models import CourseRevision
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from care.models import EMAR_TRAINING_MEDICINE_CODE, User, Prescription, PharmacyEvent, PharmacyLot
from care.services import Conflict
from inpatient.models import Ward, Assignment, StayNurse
from ehr.models import Entry, Encounter, NursingAssignment
from ehr.inputs import Vital
from .models import (Profile, Credential, Shift, Leave, Duty, Activity, ActivityEvent,
                     Order, Occurrence, Verification, Administration, Correction, OrderRevision,
                     EDMedicationChecker, IndependentCheck)

ACTIONS = {}
N = ["nurse"]
M = ["ward_manager"]
D = ["doctor"]
P = ["pharmacist"]
COMPETENCIES = ["assignment","observation","note","care_plan","assessment","handover","task","emar","incident","double_check"]

def action(command,roles,**fields):
    def register(fn):
        ACTIONS[command]=(roles,fields,fn)
        return fn
    return register

def check(condition,message):
    if not condition:
        raise Conflict(message)

def ward_for(user,ward):
    return get_object_or_404(Ward,pk=ward,manager=user,active=True,department__location_id=user.location_id)

def nurse_at(user,nurse):
    return get_object_or_404(User,pk=nurse,role="nurse",is_active=True,location_id=user.location_id)

def credentialed(user,skill,end=None):
    return Credential.objects.filter(profile__user=user,profile__enabled=True,competency=skill,
                                     revoked=False,expires__gt=end or timezone.now()).exists()

def active(user):
    now=timezone.now()
    if not user.is_active or user.effective_role!="nurse" or not credentialed(user,"assignment"):
        return Assignment.objects.none()
    duties=Duty.objects.filter(shift__nurse=user,shift__status="published",shift__attended__isnull=False,
        shift__left=None,shift__starts__lte=now,shift__ends__gt=now,link__ehr_assignment__nurse=user,
        link__ehr_assignment__revoked=None,link__ehr_assignment__expires__gt=now)
    return Assignment.objects.filter(pk__in=duties.values("link__placement_id"),ended=None,stay__departed=None,
        stay__request__encounter__signed=None,bed__room__ward__department__location_id=user.location_id)

def assigned(user,placement,skill):
    if not credentialed(user,skill):
        raise PermissionDenied("Current competency required.")
    return get_object_or_404(active(user),pk=placement)

@action("profile",["admin"],nurse="id",staff_code=80,title=80,qualification=160,supervisor="id",enabled="bool")
def profile(u,nurse,supervisor,**values):
    nurse=nurse_at(u,nurse)
    supervisor=get_object_or_404(User,pk=supervisor,role="ward_manager",location_id=u.location_id,is_active=True)
    return Profile.objects.update_or_create(user=nurse,defaults={**values,"supervisor":supervisor})[0]

@action("credential",["admin"],nurse="id",competency=COMPETENCIES,reference=160,expires="time")
def credential(u,nurse,**values):
    profile=get_object_or_404(Profile,user=nurse_at(u,nurse))
    check(values["expires"]>timezone.now(),"Credential has expired.")
    return Credential.objects.create(profile=profile,verifier=u,**values)

@action("revoke-credential",["admin"],credential="id")
def revoke(u,credential):
    c=get_object_or_404(Credential,pk=credential,profile__user__location_id=u.location_id)
    c.revoked=True
    c.save(update_fields=["revoked"])
    return c

def schedule_check(nurse,starts,ends,exclude=None):
    check(ends>starts and ends>timezone.now(),"Invalid shift interval.")
    check(credentialed(nurse,"assignment",ends),"A credential covering the shift is required.")
    check(not Shift.objects.filter(nurse=nurse,starts__lt=ends,ends__gt=starts).exclude(status="cancelled").exclude(pk=exclude).exists(),"Overlapping shift.")
    check(not Leave.objects.filter(nurse=nurse,starts__lt=ends,ends__gt=starts).exists(),"Approved absence.")

@action("schedule",M,ward="id",nurse="id",starts="time",ends="time",category=["day","evening","night","on_call","relief"])
def schedule(u,ward,nurse,starts,ends,category):
    w=ward_for(u,ward)
    n=nurse_at(u,nurse)
    schedule_check(n,starts,ends)
    staffing_check(w,n,starts,ends)
    return Shift.objects.create(ward=w,nurse=n,starts=starts,ends=ends,category=category)

@action("approve-leave",["admin"],nurse="id",starts="time",ends="time",reason=200)
def leave(u,nurse,starts,ends,reason):
    n=nurse_at(u,nurse)
    check(ends>starts and not Shift.objects.filter(nurse=n,starts__lt=ends,ends__gt=starts).exclude(status="cancelled").exists(),"Resolve scheduled shifts before leave.")
    return Leave.objects.create(nurse=n,starts=starts,ends=ends,reason=reason,approver=u)

@action("shift-state",M,shift="id",revision="id",state=["approved","published","cancelled"])
def shift_state(u,shift,revision,state):
    s=get_object_or_404(Shift,pk=shift)
    ward_for(u,s.ward_id)
    check(s.revision==revision and not s.attended and s.status in {"approved":["draft"],"published":["approved"],"cancelled":["draft","approved","published"]}[state],"Shift changed or transition unavailable.")
    if state!="cancelled":
        schedule_check(s.nurse,s.starts,s.ends,s.pk)
        staffing_check(s.ward,s.nurse,s.starts,s.ends,s.pk)
    s.status=state
    s.revision+=1
    s.save()
    return s

@action("attendance",N,shift="id",state=["arrived","left"])
def attendance(u,shift,state):
    s=get_object_or_404(Shift,pk=shift,nurse=u,status="published")
    now=timezone.now()
    if state=="arrived":
        check(not s.attended and s.starts<=now<s.ends and credentialed(u,"assignment"),"Shift unavailable.")
        s.attended=now
    else:
        check(s.attended and not s.left,"No open attendance.")
        s.left=now
        NursingAssignment.objects.filter(pk__in=Duty.objects.filter(shift=s).values("link__ehr_assignment_id"),revoked=None).update(revoked=now)
    s.save()
    return s

@action("assign-patient",M,shift="id",placement="id",function=["primary","covering","relief"])
def assign(u,shift,placement,function):
    s=get_object_or_404(Shift,pk=shift,status="published")
    ward_for(u,s.ward_id)
    p=get_object_or_404(Assignment,pk=placement,ended=None,bed__room__ward=s.ward,stay__departed=None)
    v=p.stay.request.encounter
    now=timezone.now()
    check(s.starts<=now<s.ends and s.attended and not s.left and s.nurse.is_active and credentialed(s.nurse,"assignment",s.ends),"Nurse must be present on an eligible shift.")
    check(v.signed is None and v.campus_id==u.location_id,"Encounter campus or status prevents assignment.")
    existing=Duty.objects.filter(link__placement=p,link__ehr_assignment__revoked=None,link__ehr_assignment__expires__gt=now)
    check(not existing.filter(shift__nurse=s.nurse).exists() and (function!="primary" or not existing.filter(function="primary").exists()),"Conflicting patient assignment.")
    a=NursingAssignment.objects.create(encounter=v,nurse=s.nurse,assigned_by=u,expires=s.ends)
    return Duty.objects.create(shift=s,link=StayNurse.objects.create(placement=p,ehr_assignment=a),function=function)

@action("end-duty",M,duty="id")
def end_duty(u,duty):
    d=get_object_or_404(Duty,pk=duty)
    ward_for(u,d.shift.ward_id)
    a=d.link.ehr_assignment
    a.revoked=timezone.now()
    a.save(update_fields=["revoked"])
    return d

def entry(u,p,kind,fields,**extra):
    v=Encounter.objects.select_for_update().get(pk=p.stay.request.encounter_id)
    check(not v.signed,"Encounter signed.")
    e=Entry.objects.create(encounter=v,author=u,kind=kind,fields=fields,**extra)
    v.revision+=1
    v.save(update_fields=["revision"])
    return e

@action("observation",N,placement="id",measurement=list(Vital().fields["measurement"].choices),value="decimal",observed_at="time",source=80)
def observe(u,placement,source,**values):
    p=assigned(u,placement,"observation")
    values["value"]=format(values["value"].normalize(),"f")
    form=Vital(data=values)
    form.is_valid(raise_exception=True)
    from ehr.inputs import VITALS
    e=entry(u,p,"vital",{**form.validated_data,"unit":VITALS[values["measurement"]][1],"source":source,"verification":"nurse recorded"})
    for rule in AlertRule.objects.filter(campus_id=u.location_id,measurement=values["measurement"],source_tag=source):
        ObservationAlert.objects.create(rule=rule,observation=e,physician=p.stay.request.encounter.doctor.user)
    return e

def history(a,u,detail):
    ActivityEvent.objects.create(activity=a,actor=u,state=a.status,detail=detail)
    return a

@action("start-activity",N,placement="id",kind=["note","assessment","care_plan","task","incident"],detail=2000,due="time")
def start(u,placement,kind,detail,due):
    p=assigned(u,placement,kind)
    a=Activity.objects.create(placement=p,nurse=u,kind=kind,detail=detail,due=due)
    return history(a,u,detail)

@action("update-activity",N,activity="id",revision="id",detail=2000,state=["pending","completed","cancelled"])
def update(u,activity,revision,detail,state):
    a=get_object_or_404(Activity,pk=activity,nurse=u)
    p=assigned(u,a.placement_id,a.kind)
    check(a.status=="pending" and a.revision==revision and a.kind not in ("handover","incident"),"Activity changed or finalized.")
    if state=="completed" and a.kind in ("note","assessment","care_plan"):
        if a.kind=="care_plan":
            a.entry=entry(u,p,"plan",{"goal":a.detail,"action":detail,"follow_up":a.due.isoformat(),"status":"active"})
        else:
            record=AssessmentRecord.objects.filter(activity=a).select_related("template").first()
            fields={"subject":a.kind,"detail":detail}
            if record:
                fields.update(template=record.template.name,template_version=record.template.version,answers=record.answers,observed_at=record.observed.isoformat())
            a.entry=entry(u,p,"nursing_note",fields)
    a.detail=detail
    a.status=state
    a.revision+=1
    a.save()
    return history(a,u,detail)

@action("correct-note",N,placement="id",original="id",detail=2000,reason=300)
def correct_note(u,placement,original,detail,reason):
    p=assigned(u,placement,"note")
    prior=get_object_or_404(Entry,pk=original,encounter=p.stay.request.encounter,author=u,kind="nursing_note",correction=None,withdrawal=None)
    return entry(u,p,"nursing_note",{"subject":prior.fields["subject"],"detail":detail},corrects=prior,reason=reason)

@action("present-handover",N,placement="id",recipient="id",summary=1500,outstanding=500,concerns=500,follow_up=500)
def present(u,placement,recipient,summary,outstanding,concerns,follow_up):
    p=assigned(u,placement,"handover")
    n=nurse_at(u,recipient)
    check(n!=u,"Select a distinct receiving nurse.")
    assigned(n,placement,"handover")
    detail="\n".join([summary,outstanding,concerns,follow_up])
    a=Activity.objects.create(placement=p,nurse=u,recipient=n,kind="handover",detail=detail,due=timezone.now(),status="presented")
    return history(a,u,detail)

@action("acknowledge-handover",N,activity="id")
def acknowledge(u,activity):
    a=get_object_or_404(Activity,pk=activity,kind="handover",recipient=u,status="presented")
    assigned(u,a.placement_id,"handover")
    a.status="acknowledged"
    a.acknowledged=timezone.now()
    a.save()
    return history(a,u,"Acknowledged by receiving nurse")

def demonstration():
    if not settings.NURSING_EMAR_DEMO:
        raise PermissionDenied("Medication recording is disabled. Synthetic training requires explicit site opt-in.")

def ed_medication_visit(user, visit_id, *, lock=True):
    from emergency.models import Visit

    visits = Visit.objects.select_related("encounter", "nursing_assignment")
    if lock:
        visits = visits.select_for_update(of=("self",))
    return get_object_or_404(
        visits, pk=visit_id, departed=None, unit__department__location_id=user.location_id,
        encounter__isnull=False, encounter__campus_id=user.location_id,
        encounter__signed=None, encounter__patient_id=F("patient_id"),
    )


def require_ed_assignment(user, visit, skill):
    from emergency.services import grants, team

    if (
        user.effective_role != "nurse" or not credentialed(user, "assignment")
        or not credentialed(user, skill)
        or not grants(user).filter(unit_id=visit.unit_id).exists()
        or not team(user, visit)
    ):
        raise PermissionDenied("A current ED assignment and competency are required.")


def require_ed_manager(user, visit):
    from emergency.services import grants

    if user.effective_role != "ward_manager" or not grants(user).filter(unit_id=visit.unit_id).exists():
        raise PermissionDenied("An active manager appointment for this ED unit is required.")


def current_order(u, order):
    demonstration()
    initial = get_object_or_404(Order.objects.only("ed_visit_id"), pk=order)
    orders = Order.objects.select_for_update(of=("self",))
    if initial.ed_visit_id:
        visit = ed_medication_visit(u, initial.ed_visit_id)
        if u.effective_role == "doctor":
            from emergency.services import grants, team

            if not grants(u).filter(unit_id=visit.unit_id).exists() or not team(u, visit):
                raise PermissionDenied("The current ED prescriber is required.")
        o = get_object_or_404(orders, pk=order, ed_visit=visit)
    else:
        o = get_object_or_404(
            orders, pk=order, stay__isnull=False, stay__departed=None, stay__request__encounter__signed=None
        )
    check(o.prescription.medicine.code == EMAR_TRAINING_MEDICINE_CODE,
          "Only the fictional training product is enabled.")
    return o

def snapshot(order, actor, reason):
    OrderRevision.objects.create(order=order, version=order.revision, actor=actor, state=order.state,
        amount=order.amount, unit=order.unit, route=order.route, scheduled=order.scheduled, reason=reason)
    return order

@action("change-order",D,order="id",revision="id",amount="decimal",unit=40,route=80,scheduled="time",reason=300)
def change_order(u,order,revision,amount,unit,route,scheduled,reason):
    o=current_order(u,order)
    if o.author_id!=u.pk or o.prescription.location_id!=u.location_id:
        raise PermissionDenied()
    check(o.revision==revision and o.state!="discontinued" and amount>0,"Order changed or unavailable.")
    check(not Administration.objects.filter(occurrence__order=o).exists(),"One-time occurrence already documented.")
    o.amount,o.unit,o.route,o.scheduled=amount,unit,route,scheduled
    o.reviewer=None
    o.state="clarified"
    o.revision+=1
    o.save()
    return snapshot(o,u,reason)

@action("clarify-order",D,placement="id",prescription="id",amount="decimal",unit=40,route=80,scheduled="time")
def clarify(u,placement,prescription,amount,unit,route,scheduled):
    demonstration()
    p=get_object_or_404(Assignment,pk=placement,ended=None,bed__room__ward__department__location_id=u.location_id)
    v=p.stay.request.encounter
    check(not v.signed and v.doctor.user_id==u.pk and v.appointment_id and amount>0,"A linked current appointment and prescribing clinician are required.")
    rx=get_object_or_404(Prescription,pk=prescription,appointment_id=v.appointment_id,location_id=u.location_id,prescriber=u,medicine__code=EMAR_TRAINING_MEDICINE_CODE)
    order=Order.objects.create(stay=p.stay,prescription=rx,amount=amount,unit=unit,route=route,scheduled=scheduled,author=u)
    return snapshot(order,u,"Structured clarification")

@action(
    "clarify-ed-order", D, ed_visit="uuid", prescription="id", amount="decimal",
    unit=40, route=80, scheduled="time",
)
def clarify_ed_order(u, ed_visit, prescription, amount, unit, route, scheduled):
    from emergency.services import grants, team

    demonstration()
    visit = ed_medication_visit(u, ed_visit)
    if not grants(u).filter(unit_id=visit.unit_id).exists() or not team(u, visit):
        raise PermissionDenied("The current ED prescriber is required.")
    check(amount > 0, "Enter a positive documented amount.")
    rx = get_object_or_404(
        Prescription, pk=prescription, ed_visit=visit, location_id=u.location_id,
        prescriber=u, medicine__code=EMAR_TRAINING_MEDICINE_CODE,
    )
    order = Order.objects.create(
        ed_visit=visit, prescription=rx, amount=amount, unit=unit, route=route,
        scheduled=scheduled, author=u,
    )
    return snapshot(order, u, "Structured ED clarification")


@action("set-course",D,order="id",revision="id",count="id",interval_minutes="id")
def set_course(u,order,revision,count,interval_minutes):
    o=current_order(u,order)
    if o.author_id!=u.pk or o.prescription.location_id!=u.location_id:
        raise PermissionDenied()
    check(o.state=="clarified" and o.revision==revision,"Change requires a current clarification.")
    check(o.amount==1 and o.unit==o.prescription.medicine.unit,"Training course requires one exact inventory unit per occurrence.")
    check(2<=count<=min(32,o.prescription.quantity) and interval_minutes<=43200,"Unsupported training course size or interval.")
    try:
        o.scheduled+timedelta(minutes=(count-1)*interval_minutes)
    except OverflowError:
        raise ValidationError("Course end exceeds the supported date range.") from None
    o.revision+=1
    o.save(update_fields=["revision"])
    CourseRevision.objects.create(order=o,revision=o.revision,count=count,interval_minutes=interval_minutes,author=u)
    return snapshot(o,u,"Finite training course")

@action("review-order",P,order="id",revision="id",confirm_routine_synthetic="bool")
def review(u,order,revision,confirm_routine_synthetic):
    o=current_order(u,order)
    rx = Prescription.objects.select_for_update().get(pk=o.prescription_id)
    check(rx.location_id==u.location_id and o.revision==revision and o.state=="clarified","Order scope or revision mismatch.")
    check(confirm_routine_synthetic and rx.reviewer_id and rx.status in ("Partial","Verified","Dispensed"),"Pharmacy verification and routine synthetic eligibility are required.")
    course=CourseRevision.objects.filter(order=o,revision=o.revision).first()
    o.reviewer=u
    o.state="active"
    o.revision+=1
    o.save()
    snapshot(o,u,"Routine training order reviewed")
    first=Occurrence.objects.create(order=o,version=o.revision,due=o.scheduled)
    if course:
        Occurrence.objects.bulk_create([Occurrence(order=o,version=o.revision,
            due=o.scheduled+timedelta(minutes=i*course.interval_minutes)) for i in range(1,course.count)])
    return first

@action("stop-order",D,order="id",revision="id",state=["held","discontinued"])
def stop(u,order,revision,state):
    o=current_order(u,order)
    if o.author_id!=u.pk or o.prescription.location_id!=u.location_id:
        raise PermissionDenied()
    check(o.revision==revision and o.state!="discontinued","Order has changed.")
    o.state=state
    o.revision+=1
    o.save()
    return snapshot(o,u,state)

@dataclass(frozen=True)
class DoseContext:
    patient_id: int
    encounter_id: UUID
    started: datetime
    provenance: dict


def dose_context(u, occurrence, placement=None, ed_visit=None):
    demonstration()
    if ed_visit is None:
        p = assigned(u, placement, "emar")
        scope = {"order__stay_id": p.stay_id}
        context = DoseContext(
            p.stay.patient_id, p.stay.request.encounter_id, p.started, {"placement": p}
        )
    else:
        visit = ed_medication_visit(u, ed_visit)
        require_ed_assignment(u, visit, "emar")
        scope = {"order__ed_visit_id": visit.pk}
        context = DoseContext(
            visit.patient_id, visit.encounter_id,
            max(visit.arrived, visit.nursing_assignment.created),
            {"ed_assignment": visit.nursing_assignment},
        )
    dose = get_object_or_404(Occurrence, pk=occurrence, **scope)
    o = current_order(u, dose.order_id)
    check(
        o.prescription.location_id == u.location_id and o.state == "active"
        and dose.version == o.revision and o.reviewer_id,
        "Order requires clarification.",
    )
    check(not Administration.objects.filter(occurrence=dose).exists(), "Occurrence already documented.")
    return context, dose, o


VERIFY_FIELDS = {
    "occurrence": "id", "patient_identifier": 80, "package_identifier": 80,
    "method": ["manual", "simulated"],
}
CHECK_FIELDS = {
    "occurrence": "id", "verification": "id", "patient_identifier": 80,
    "package_identifier": 80, "amount": "decimal", "unit": 40, "route": 80,
    "scheduled_time": "time",
}
ADMINISTRATION_FIELDS = {
    "occurrence": "id", "verification": "id", "supply": "id", "amount": "decimal",
    "unit": 40, "route": 80, "scheduled_time": "time", "occurred": "time",
    "confirm": "bool", "allergy_reviewed": "bool",
}
NOT_GIVEN_FIELDS = {
    "occurrence": "id", "status": ["refused", "held", "omitted", "delayed", "unavailable"],
    "reason": 500, "occurred": "time",
}


@action("verify-dose", N, placement="id", **VERIFY_FIELDS)
@action("verify-ed-dose", N, ed_visit="uuid", **VERIFY_FIELDS)
def verify(u, occurrence, patient_identifier, package_identifier, method, placement=None, ed_visit=None):
    context, dose, o = dose_context(u, occurrence, placement, ed_visit)
    barcode = o.prescription.medicine.barcode
    matched = bool(
        barcode and package_identifier == barcode and patient_identifier == f"CB-{context.patient_id:08d}"
    )
    return Verification.objects.create(
        occurrence=dose, actor=u, version=o.revision, matched=matched, method=method,
        **context.provenance,
    )


def require_ed_checker(user, visit):
    from emergency.services import grants

    if (
        user.effective_role != "nurse"
        or not grants(user).filter(unit_id=visit.unit_id).exists()
        or not all(credentialed(user, skill) for skill in ("assignment", "double_check", "emar"))
    ):
        raise PermissionDenied("An eligible ED second checker is required.")


@action("assign-ed-dose-checker", M, verification="id", nurse="id")
def assign_ed_dose_checker(u, verification, nurse):
    initial = get_object_or_404(
        Verification.objects.select_related("actor", "occurrence__order"),
        pk=verification, ed_assignment__isnull=False, matched=True,
        occurrence__order__prescription__location_id=u.location_id,
    )
    visit = ed_medication_visit(u, initial.occurrence.order.ed_visit_id)
    require_ed_manager(u, visit)
    context, dose, order = dose_context(initial.actor, initial.occurrence_id, ed_visit=visit.pk)
    current = get_object_or_404(
        Verification, pk=verification, occurrence=dose, version=order.revision, **context.provenance
    )
    check(not Verification.objects.filter(occurrence=dose, actor=current.actor, pk__gt=current.pk).exists(),
          "Assign the checker to the latest verification.")
    checker = nurse_at(u, nurse)
    check(checker.pk != current.actor_id, "Select a distinct nurse for the independent check.")
    require_ed_checker(checker, visit)
    check(not EDMedicationChecker.objects.filter(verification=current).exists(),
          "A checker is already assigned for this verification. Repeat verification to reassign.")
    return EDMedicationChecker.objects.create(verification=current, nurse=checker, assigned_by=u)


@action("second-check", N, placement="id", **CHECK_FIELDS)
@action("second-check-ed-dose", N, ed_visit="uuid", **CHECK_FIELDS)
def independent_check(u, occurrence, verification, patient_identifier, package_identifier,
                      amount, unit, route, scheduled_time, placement=None, ed_visit=None):
    if ed_visit is None:
        context, dose, o = dose_context(u, occurrence, placement)
        assigned(u, placement, "double_check")
    else:
        visit = ed_medication_visit(u, ed_visit)
        require_ed_checker(u, visit)
        invitation = get_object_or_404(
            EDMedicationChecker.objects.select_related("verification__actor"), nurse=u,
            verification_id=verification, verification__occurrence_id=occurrence,
            verification__occurrence__order__ed_visit=visit,
        )
        context, dose, o = dose_context(invitation.verification.actor, occurrence, ed_visit=visit.pk)
    v = get_object_or_404(
        Verification, pk=verification, matched=True, occurrence=dose, version=o.revision,
        **context.provenance,
    )
    check(v.actor_id != u.pk, "A distinct credentialed nurse must check the occurrence.")
    check(
        patient_identifier == f"CB-{context.patient_id:08d}"
        and package_identifier == o.prescription.medicine.barcode
        and (amount, unit, route, scheduled_time) == (o.amount, o.unit, o.route, dose.due),
        "Independent check did not match.",
    )
    return IndependentCheck.objects.create(verification=v, reviewer=u)


@action("record-administration", N, placement="id", **ADMINISTRATION_FIELDS)
@action("record-ed-administration", N, ed_visit="uuid", **ADMINISTRATION_FIELDS)
def administer(u, occurrence, verification, supply, amount, unit, route, scheduled_time,
               occurred, confirm, allergy_reviewed, placement=None, ed_visit=None):
    context, dose, o = dose_context(u, occurrence, placement, ed_visit)
    rx = Prescription.objects.select_for_update().get(pk=o.prescription_id)
    check(rx.reviewer_id and rx.status in ("Partial", "Dispensed"), "Active dispensed prescription required.")
    check(scheduled_time == dose.due, "Confirm the exact scheduled occurrence time.")
    check(
        confirm and allergy_reviewed and (amount, unit, route) == (o.amount, o.unit, o.route),
        "Confirm the documented order, route, dose and allergy review.",
    )
    review = Entry.objects.filter(
        encounter_id=context.encounter_id, kind="allergy_review", correction=None, withdrawal=None
    ).order_by("-created", "-pk").first()
    active_allergy = Entry.objects.filter(
        encounter__patient_id=context.patient_id, kind="allergy", fields__status="active",
        correction=None, withdrawal=None,
    ).exists()
    check(
        review and review.fields.get("assessment") == "none reported during review" and not active_allergy,
        "Allergy information requires authorized review.",
    )
    v = get_object_or_404(
        Verification, pk=verification, actor=u, matched=True, occurrence=dose, version=o.revision,
        **context.provenance,
    )
    if settings.NURSING_EMAR_SECOND_CHECK:
        second = get_object_or_404(IndependentCheck.objects.select_related("reviewer"), verification=v)
        if ed_visit is None:
            assigned(second.reviewer, placement, "double_check")
            assigned(second.reviewer, placement, "emar")
        else:
            get_object_or_404(EDMedicationChecker, verification=v, nurse=second.reviewer)
            require_ed_checker(second.reviewer, o.ed_visit)
        check(second.created <= occurred, "Occurrence time must follow the independent check.")
    check(not Verification.objects.filter(occurrence=dose, actor=u, pk__gt=v.pk).exists(),
          "Repeat the latest verification.")
    check(context.started <= occurred <= timezone.now() and v.created <= occurred,
          "Occurrence time must follow verification and the care assignment.")
    event = get_object_or_404(PharmacyEvent, pk=supply, prescription=rx, kind="Dispensed", reversal=None)
    lot = PharmacyLot.objects.select_for_update().get(pk=event.lot_id)
    check(
        lot.location_id == u.location_id and lot.medicine_id == rx.medicine_id
        and not lot.held and not lot.recalled and lot.expiry >= timezone.localdate(),
        "Supply is restricted or expired.",
    )
    check(Administration.objects.filter(supply=event).count() < -event.delta,
          "Dispensed training packages exhausted.")
    if CourseRevision.objects.filter(order=o, revision=o.revision-1).exists():
        check(occurred >= dose.due, "Future training course occurrence.")
    return Administration.objects.create(
        occurrence=dose, actor=u, verification=v, version=o.revision, status="administered",
        amount=amount, unit=unit, route=route, reason="", supply=event, occurred=occurred,
        **context.provenance,
    )


@action("record-not-given", N, placement="id", **NOT_GIVEN_FIELDS)
@action("record-ed-not-given", N, ed_visit="uuid", **NOT_GIVEN_FIELDS)
def not_given(u, occurrence, status, reason, occurred, placement=None, ed_visit=None):
    context, dose, o = dose_context(u, occurrence, placement, ed_visit)
    check(context.started <= occurred <= timezone.now(), "Invalid documentation time.")
    return Administration.objects.create(
        occurrence=dose, actor=u, version=o.revision, status=status, reason=reason,
        occurred=occurred, unit=o.unit, route=o.route, **context.provenance,
    )


@action("request-correction", N, administration="id", kind=["addendum", "entered_in_error"], reason=500)
def correction(u, administration, kind, reason):
    a = get_object_or_404(Administration, pk=administration, actor=u)
    if a.ed_assignment_id:
        visit = ed_medication_visit(u, a.occurrence.order.ed_visit_id)
        require_ed_assignment(u, visit, "emar")
    else:
        assigned(u, a.placement_id, "emar")
    check(not Correction.objects.filter(original=a, reviewed=None).exists(), "Correction already pending.")
    return Correction.objects.create(original=a, author=u, kind=kind, reason=reason)


@action("approve-correction", M, correction="id")
def approve(u, correction):
    c = get_object_or_404(Correction, pk=correction, reviewed=None)
    if c.original.ed_assignment_id:
        visit = ed_medication_visit(u, c.original.occurrence.order.ed_visit_id)
        require_ed_manager(u, visit)
    else:
        ward_for(u, c.original.placement.bed.room.ward_id)
    check(c.author_id != u.pk, "Independent reviewer required.")
    c.reviewer = u
    c.reviewed = timezone.now()
    c.save()
    return c

from .models import StaffingPolicy,ShiftTemplate,AssessmentTemplate,AssessmentRecord,AlertRule,ObservationAlert,AlertStep

@action("staffing-policy",["admin"],ward="id",reference=160,minimum_rest_minutes="number",maximum_shift_minutes="id",required_staff="number",assessment=500)
def policy(u,ward,**values):
    w=get_object_or_404(Ward,pk=ward,department__location_id=u.location_id)
    return StaffingPolicy.objects.update_or_create(ward=w,defaults=values)[0]

def staffing_check(ward,nurse,starts,ends,exclude=None):
    from datetime import timedelta
    policy=StaffingPolicy.objects.filter(ward=ward).first()
    if policy:
        check((ends-starts).total_seconds()<=policy.maximum_shift_minutes*60,"Configured shift duration exceeded.")
        rest=timedelta(minutes=policy.minimum_rest_minutes)
        check(not Shift.objects.filter(nurse=nurse,starts__lt=ends+rest,ends__gt=starts-rest).exclude(pk=exclude).exclude(status="cancelled").exists(),"Configured rest interval required.")

@action("shift-template",M,ward="id",name=100,zone=80,category=["day","evening","night","on_call","rotating"])
def template_shift(u,ward,name,zone,category):
    from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
    try: ZoneInfo(zone)
    except (ZoneInfoNotFoundError,ValueError): raise ValidationError("Unknown timezone.")
    return ShiftTemplate.objects.create(ward=ward_for(u,ward),name=name,zone=zone,category=category)

@action("schedule-template",M,template="id",nurse="id",starts="time",ends="time")
def from_template(u,template,nurse,starts,ends):
    t=get_object_or_404(ShiftTemplate,pk=template)
    return schedule(u,t.ward_id,nurse,starts,ends,t.category)

@action("change-shift",M,shift="id",revision="id",nurse="id",starts="time",ends="time",reason=200)
def change_shift(u,shift,revision,nurse,starts,ends,reason):
    s=get_object_or_404(Shift,pk=shift)
    ward_for(u,s.ward_id)
    check(s.revision==revision and not s.attended and s.status!="cancelled","Shift no longer editable.")
    n=nurse_at(u,nurse)
    schedule_check(n,starts,ends,s.pk)
    staffing_check(s.ward,n,starts,ends,s.pk)
    s.nurse=n;s.starts=starts;s.ends=ends;s.status="draft";s.revision+=1;s.save()
    return s

@action("assessment-template",["admin"],name=80,version="id",prompts=1500,policy=160)
def template(u,name,version,prompts,policy):
    labels=[x.strip() for x in prompts.splitlines() if x.strip()]
    if not labels or len(labels)>20 or len(set(labels))!=len(labels): raise ValidationError("Use one distinct field per line, up to twenty fields.")
    return AssessmentTemplate.objects.create(campus_id=u.location_id,name=name,version=version,prompts=labels,policy=policy)

@action("assess",N,placement="id",template="id",answers=3500,observed="time")
def assess(u,placement,template,answers,observed):
    import json
    p=assigned(u,placement,"assessment")
    t=get_object_or_404(AssessmentTemplate,pk=template,campus_id=u.location_id)
    try: data=json.loads(answers)
    except ValueError: raise ValidationError("Expected a JSON object keyed by template labels.") from None
    if not isinstance(data,dict) or set(data)!=set(t.prompts) or not all(isinstance(s,str) and s.strip() for s in data.values()):
        raise ValidationError("Each template field requires a text answer.")
    check(p.started<=observed<=timezone.now(),"Invalid assessment time.")
    a=Activity.objects.create(placement=p,nurse=u,kind="assessment",detail=t.name,due=observed)
    AssessmentRecord.objects.create(activity=a,template=t,answers=data,observed=observed)
    return history(a,u,t.name)

@action("review-incident",M,activity="id",revision="id",state=["reviewing","closed"],detail=1000)
def incident_review(u,activity,revision,state,detail):
    a=get_object_or_404(Activity,pk=activity,kind="incident")
    ward_for(u,a.placement.bed.room.ward_id)
    check(revision==a.revision and a.status=={"reviewing":"pending","closed":"reviewing"}[state],"Incident state conflict.")
    a.recipient=u;a.revision+=1;a.status=state;a.save()
    return history(a,u,detail)

@action("demo-alert-rule",["admin"],measurement=list(Vital().fields["measurement"].choices),source_tag=80,reference=120)
def alert_rule(u,**values):
    if not values["source_tag"].startswith("SIM-"): raise ValidationError("Synthetic rules require a SIM- source tag.")
    return AlertRule.objects.create(campus_id=u.location_id,**values)

@action("alert-step",D,alert="id",step=["notification_attempt","escalated","acknowledged"],note=500)
def alert_step(u,alert,step,note):
    a=get_object_or_404(ObservationAlert,pk=alert,physician=u,rule__campus_id=u.location_id)
    check(a.status!="acknowledged","Alert already acknowledged.")
    if step=="acknowledged": a.acknowledged=timezone.now()
    a.status=step
    a.save()
    AlertStep.objects.create(alert=a,actor=u,action=step,note=note)
    return a

@action("plan-task",N,placement="id",plan="id",detail=2000,due="time")
def plan_task(u,placement,plan,detail,due):
    p=assigned(u,placement,"care_plan")
    assigned(u,placement,"task")
    source=get_object_or_404(Entry,pk=plan,encounter=p.stay.request.encounter,kind="plan",withdrawal=None,correction=None)
    a=Activity.objects.create(placement=p,nurse=u,kind="task",detail=detail,due=due,entry=source)
    return history(a,u,detail)


@action("correct-assessment",N,activity="id",answers=3500,reason=300)
def correct_assessment(u,activity,answers,reason):
    import json
    prior=get_object_or_404(AssessmentRecord,activity_id=activity,activity__nurse=u,activity__status="completed")
    p=assigned(u,prior.activity.placement_id,"assessment")
    original=get_object_or_404(Entry,pk=prior.activity.entry_id,correction=None,withdrawal=None)
    try:
        values=json.loads(answers)
    except ValueError:
        raise ValidationError("Expected an object with template responses.") from None
    check(isinstance(values,dict) and set(values)==set(prior.template.prompts) and
          all(isinstance(v,str) and v.strip() for v in values.values()),"Supply every template response.")
    amended=entry(u,p,"nursing_note",{**original.fields,"answers":values},corrects=original,reason=reason)
    a=Activity.objects.create(placement=p,nurse=u,kind="assessment",detail=prior.activity.detail,
                              due=prior.activity.due,status="completed",entry=amended)
    AssessmentRecord.objects.create(activity=a,template=prior.template,answers=values,observed=prior.observed,
                                    corrects=prior,reason=reason)
    return history(a,u,reason)
