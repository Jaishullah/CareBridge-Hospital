"""Transactional services for synthetic laboratory orders and reports."""
from datetime import timedelta
import hashlib
import json
import uuid
from decimal import Decimal, InvalidOperation
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from care.models import Appointment, Doctor, Notification, User
from care.pharmacy import lock_request
from care.services import Conflict, audit
from .models import (LabOrder, LabOrderItem, LabSpecimen, LabResult, LabTest, LabPanel,
                     LabReport, LabCriticalEvent, LabEvent, LabRequest, LabQualityControl)
from .permissions import require, visible_orders, eligible, ROLE_ACTIONS, TECH, REVIEWER, SUPERVISOR
from .serializers import label


def event(order, user, action, item=None, **fields):
    LabEvent.objects.create(order=order, item=item, actor=user, kind=action, data=fields)
    audit(user, "laboratory."+action, item or order, user.location_id or order.campus_id)


def notice(recipient_id, text):
    Notification.objects.create(user_id=recipient_id, message=text)


def replay(actor, data, route):
    key = data["request_key"]
    lock_request(key)
    raw = json.dumps([route, data], sort_keys=True, default=str, separators=(",", ":"))
    digest = hashlib.sha256(raw.encode()).hexdigest()
    prior = LabRequest.objects.filter(actor=actor, key=key).first()
    if prior and prior.fingerprint != digest:
        raise Conflict("Request key already used for a different operation.")
    return prior, dict(actor=actor, key=key, fingerprint=digest)


@transaction.atomic
def order_tests(user, data, *, ed_visit=None):
    require(user, ("doctor",))
    doctor = get_object_or_404(Doctor, user=user)
    if ed_visit is not None:
        from emergency.services import grants, team
        if (not ed_visit.encounter_id or ed_visit.departed or ed_visit.encounter.signed or
                not team(user,ed_visit) or not grants(user).filter(unit_id=ed_visit.unit_id).exists()):
            raise PermissionDenied("An assigned open emergency encounter is required.")
    prior, record = replay(user, data, "orders" if ed_visit is None else f"emergency/{ed_visit.pk}/orders")
    if prior:
        return get_object_or_404(visible_orders(user), pk=prior.order_id), False
    visits = Appointment.objects.filter(slot__doctor=doctor, status__in=["Confirmed","Completed"])
    visit = None
    if ed_visit is not None:
        patient, origin = ed_visit.patient_id, ed_visit.encounter.campus
    elif "appointment" in data:
        visit = get_object_or_404(visits.select_for_update(of=("self",)).select_related("slot"), pk=data["appointment"])
        if "patient" in data and visit.patient_id != data["patient"]:
            raise ValidationError("The selected patient does not match the visit.")
        patient, origin = visit.patient_id, visit.slot.location
    else:
        patient, origin = data["patient"], doctor.location
        if not visits.filter(patient_id=patient, slot__location=origin).exists():
            raise PermissionDenied("A treating relationship at this campus is required.")
    ids = set(data["tests"])
    panels = list(LabPanel.objects.select_for_update().filter(pk__in=data["panels"],active=True).prefetch_related("tests"))
    if len(panels) != len(set(data["panels"])):
        raise ValidationError("Select an active panel.")
    for panel in panels:
        members=list(panel.tests.all())
        if not members:
            raise ValidationError("The panel contains no tests.")
        ids.update(t.pk for t in members)
    tests = list(LabTest.objects.select_for_update(of=("self",)).filter(pk__in=ids,active=True).select_related("campus").order_by("pk"))
    if not tests or len(tests)!=len(ids) or len(tests)>50:
        raise ValidationError("Select up to 50 active tests.")
    campus=tests[0].campus
    if (campus.hospital_id!=origin.hospital_id or any(t.campus_id!=campus.pk for t in (*tests,*panels))
            or data.get("campus",campus.pk)!=campus.pk):
        raise ValidationError("Select tests at one performing campus within this hospital.")
    order=LabOrder.objects.create(encounter=ed_visit.encounter if ed_visit else None,patient_id=patient,doctor=user,appointment=visit,origin=origin,campus=campus,notes=data["notes"])
    for t in tests:
        fields={k:getattr(t,k) for k in ("name","code","method","unit","reference_interval","requires_specimen","requires_qc","specimen_type","result_type","choices")}
        LabOrderItem.objects.create(order=order,test=t,due_at=order.created+timedelta(minutes=t.turnaround_minutes),**fields)
    event(order,user,"ordered")
    LabRequest.objects.create(order=order,**record)
    return order,True


def locked_order(user, pk):
    return get_object_or_404(visible_orders(user).select_for_update(of=("self",)).select_related(
        "campus__hospital","origin","patient","doctor"),pk=pk)


@transaction.atomic
def cancel(user, pk, data):
    require(user,("doctor",))
    prior,record=replay(user,data,f"orders/{pk}/cancel")
    order=locked_order(user,pk)
    if prior:
        return order
    if order.status=="cancelled" or order.items.exclude(status="ordered").exists() or order.events.filter(kind="collect").exists():
        raise Conflict("Only an unprocessed order can be cancelled.")
    order.items.update(status="cancelled",updated=timezone.now())
    order.status="cancelled"
    order.save(update_fields=["status","updated"])
    event(order,user,"cancelled")
    LabRequest.objects.create(order=order,**record)
    return order


def sync(order):
    states=set(order.items.values_list("status",flat=True))
    order.status="completed" if states=={"released"} else "in_progress"
    order.save(update_fields=["status","updated"])


def entry(item,user,data):
    value=data.get("value","")
    unavailable = data.get("flag")=="unavailable"
    if unavailable and value:
        raise ValidationError({"value":"Leave the value empty when the result is unavailable."})
    if not unavailable and not value:
        raise ValidationError({"value":"Enter a result or document why it is unavailable."})
    if not unavailable and item.result_type=="numeric":
        try:
            number=Decimal(value)
            if not number.is_finite() or len(number.as_tuple().digits)>30 or abs(number.as_tuple().exponent)>30:
                raise InvalidOperation
            value=format(number,"f")
        except InvalidOperation:
            raise ValidationError({"value":"Enter a finite decimal with at most 30 digits and an exponent within ±30."})
    elif not unavailable and item.result_type=="categorical" and value not in item.choices:
        raise ValidationError({"value":"Select a configured category."})
    flag=data.get("flag","unflagged")
    basis=data.get("basis","")
    if flag!="unflagged" and not basis:
        raise ValidationError({"basis":"Document the basis for the selected flag."})
    if flag=="critical" and not item.test.permits_critical:
        raise ValidationError("This test has no configured manual critical flag policy.")
    LabResult.objects.update_or_create(item=item,defaults=dict(value=value,flag=flag,basis=basis,
                                                              comment=data.get("comment",""),entered_by=user))
    item.status="draft"


def quality_gate(item):
    catalog=LabTest.objects.select_for_update().get(pk=item.test_id)
    if catalog.requires_qc or item.requires_qc:
        qc=LabQualityControl.objects.filter(test=catalog,campus_id=item.order.campus_id).order_by("-pk").first()
        if qc is None or qc.status!="pass":
            raise Conflict("A passing quality-control review is required for this test.")
        if catalog.qc_valid_minutes and qc.created + timedelta(minutes=catalog.qc_valid_minutes) <= timezone.now():
            raise Conflict("The configured quality-control review period has expired.")


def approve(item,user):
    quality_gate(item)
    result=item.draft
    if result.entered_by_id==user.pk:
        raise PermissionDenied("Independent review is required.")
    if result.flag=="critical" and not item.test.permits_critical:
        raise Conflict("The critical policy has changed. Request a correction.")
    order=item.order
    previous=item.reports.order_by("-version").first()
    version=previous.version+1 if previous else 1
    sid=uuid.uuid4()
    now=timezone.now()
    tube=item.specimens.filter(status="received").first()
    if item.requires_specimen and not tube:
        raise Conflict("A received specimen is required.")
    snap=dict(reference=str(order.reference),report_reference=str(sid),version=version,hospital=order.campus.hospital.name,
              campus=order.campus.name,patient=order.patient_id,patient_name=label(order.patient),doctor=order.doctor_id,
              doctor_name=label(order.doctor),department=item.test.department.name if item.test.department_id else "",
              code=item.code,name=item.name,specimen_type=item.specimen_type,accession=str(tube.accession) if tube else None,
              collected_at=tube.collected_at.isoformat() if tube else None,unit=item.unit,method=item.method,
              reference_interval=item.reference_interval,value=result.value,flag=result.flag,basis=result.basis,comment=result.comment,
              reviewer=label(user),reviewer_id=user.pk,approved_at=now.isoformat(),amendment_reason=item.amendment_reason)
    report=LabReport.objects.create(reference=sid,item=item,version=version,reviewer=user,snapshot=snap,approved_at=now)
    item.status="approved"
    if result.flag=="critical":
        minutes = item.test.critical_ack_minutes
        deadline = now + timedelta(minutes=minutes) if minutes else None
        critical=LabCriticalEvent.objects.create(item=item,report=report,recipient_id=order.doctor_id,
                                                 acknowledgement_due=deadline)
        notice(order.doctor_id,"Laboratory communication requires your acknowledgement in the laboratory workspace.")
        event(order,user,"critical_opened",item,critical=critical.pk,channel="in_app",report=report.pk)
    else:
        notice(order.doctor_id,"A reviewed laboratory report is available in the laboratory workspace.")
    return report


@transaction.atomic
def transition(user,item_id,action,data):
    require(user,ROLE_ACTIONS[action])
    prior,record=replay(user,data,f"items/{item_id}/{action}")
    parent=get_object_or_404(LabOrderItem.objects.filter(order__in=visible_orders(user)).only("order_id"),pk=item_id)
    order=locked_order(user,parent.order_id)
    item=LabOrderItem.objects.select_for_update(of=("self",)).select_related("test").get(pk=item_id)
    item.order=order
    if prior:
        return item
    if action=="approve" and hasattr(item,"draft") and item.draft.entered_by_id==user.pk:
        raise PermissionDenied("Independent review is required.")
    if not eligible(item,user,action):
        raise Conflict("This work item is no longer eligible for the selected action.")
    details={}
    if action=="collect":
        if data["patient"]!=order.patient_id:
            raise ValidationError({"patient":"The verified patient must match the order."})
        specimen=LabSpecimen.objects.create(item=item,campus_id=order.origin_id,collected_by=user,notes=data.get("notes",""))
        item.status="collected"
        details.update(accession=str(specimen.accession),campus=order.origin_id,notes=specimen.notes)
    elif action in ("transfer","receive","reject"):
        specimen=get_object_or_404(LabSpecimen.objects.select_for_update().exclude(status="rejected"),item=item,accession=data["accession"])
        details["accession"]=str(specimen.accession)
        if action=="transfer":
            if data["destination"]!=order.campus_id:
                raise ValidationError({"destination":"Choose the performing campus on this order."})
            specimen.destination_id=data["destination"]
            details.update(origin=order.origin_id,destination=order.campus_id)
            specimen.status=item.status="in_transit"
        elif action=="receive":
            details["campus"]=order.campus_id
            specimen.received_by=user
            specimen.received_at=timezone.now()
            specimen.status=item.status="received"
        else:
            if data["reason"]=="other" and not data.get("notes"):
                raise ValidationError({"notes":"Record the reason."})
            specimen.status="rejected"
            specimen.rejection_reason=data["reason"]
            details.update(reason=data["reason"],notes=data.get("notes",""))
            item.status="ordered"
            notice(order.doctor_id,"A specimen requires recollection. Review the laboratory order.")
        specimen.save()
    elif action=="assign":
        member=get_object_or_404(User,pk=data["staff"],role=TECH,location_id=order.campus_id,is_active=True)
        item.assigned_to=member
        details["staff"]=member.pk
    elif action=="enter":
        entry(item,user,data)
        details.update(value=item.draft.value,flag=item.draft.flag,basis=item.draft.basis,comment=item.draft.comment)
    elif action=="submit":
        if item.draft.entered_by_id!=user.pk:
            raise PermissionDenied("Only the result entry author can submit this draft.")
        item.status="submitted"
    elif action in ("amend","correction"):
        item.status="correction"
        details["reason"]=data["reason"]
        if action=="amend":
            item.amendment_reason=data["reason"]
    elif action=="approve":
        details["report"]=approve(item,user).pk
    elif action=="release":
        quality_gate(item)
        report=item.reports.get(released_at__isnull=True)
        report.released_at=timezone.now()
        report.released_by=user
        report.save(update_fields=["released_at","released_by"])
        item.status="released"
        details["report"]=report.pk
        notice(order.patient_id,"A laboratory report is available in your patient portal.")
    item.save(update_fields=["status","updated","assigned_to","amendment_reason"])
    event(order,user,action,item,**details)
    sync(order)
    LabRequest.objects.create(order=order,**record)
    return item


@transaction.atomic
def communicate(user,pk,action,data):
    require(user,("doctor",) if action=="acknowledge" else (REVIEWER,SUPERVISOR))
    prior,record=replay(user,data,f"critical-events/{pk}/{action}")
    alarm=get_object_or_404(LabCriticalEvent.objects.select_for_update(of=("self",)).select_related("item__order"),
                            pk=pk,item__order__in=visible_orders(user))
    order=alarm.item.order
    if prior:
        return alarm
    if alarm.acknowledged_at:
        raise Conflict("This event has already been acknowledged.")
    if action=="acknowledge":
        if alarm.recipient_id!=user.pk:
            raise PermissionDenied()
        alarm.acknowledged_at=timezone.now()
        alarm.save(update_fields=["acknowledged_at"])
    elif action=="escalate":
        supervisors = list(User.objects.filter(is_active=True, role=SUPERVISOR,
                                               location_id=order.campus_id).values_list("pk", flat=True))
        if not supervisors:
            raise Conflict("No active supervisor is assigned to the performing campus.")
        for supervisor_id in supervisors:
            notice(supervisor_id, "An unresolved laboratory communication requires supervisor follow-up.")
        event(order,user,"critical_escalation_recipients",alarm.item,critical=alarm.pk,recipients=supervisors)
    else:
        notice(alarm.recipient_id,"A laboratory communication awaits acknowledgement.")
    event(order,user,"critical_"+action,alarm.item,critical=alarm.pk,note=data.get("note",""))
    LabRequest.objects.create(order=order,**record)
    return alarm
