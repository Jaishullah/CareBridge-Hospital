from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.db import close_old_connections,connections
from django.utils import timezone
from care.models import User,Medicine,PharmacyLot,PharmacyEvent,Appointment
from ehr.models import Entry
from inpatient.models import Assignment
from nursing.models import Administration,Correction,Verification,Occurrence
from .test_inpatient import ip,api,approved,do as inpatient

pytestmark=pytest.mark.django_db
BASE="/api/v1/nursing/"
def post(u,name,key=None,**args):
    return api(u).post(BASE+"actions/"+name+"/",{"request_key":str(key or uuid4()),**args},format="json")
def do(u,name,**args):
    response=post(u,name,**args)
    assert response.status_code in [200,201],response.content
    return response.json()["id"]

@pytest.fixture
def shift(ip):
    now=timezone.now()
    do(ip.admin,"profile",nurse=ip.nurse.pk,staff_code="TRAIN-N",title="Training RN",qualification="Synthetic qualification",supervisor=ip.manager.pk,enabled=True)
    for c in ["assignment","emar","note","observation","care_plan","task","handover","assessment","incident"]:
        do(ip.admin,"credential",nurse=ip.nurse.pk,competency=c,reference="Synthetic training only",expires=now+timedelta(days=2))
    spec=dict(ward=ip.ward,nurse=ip.nurse.pk,starts=now-timedelta(hours=1),ends=now+timedelta(hours=7),category="night")
    shift=do(ip.manager,"schedule",**spec)
    assert post(ip.manager,"schedule",**spec).status_code==409
    do(ip.manager,"shift-state",shift=shift,revision=1,state="approved")
    assert post(ip.manager,"shift-state",shift=shift,revision=1,state="published").status_code==409
    do(ip.manager,"shift-state",shift=shift,revision=2,state="published")
    do(ip.nurse,"attendance",shift=shift,state="arrived")
    ip.shift=shift
    return ip

@pytest.fixture
def duty(shift):
    ip=shift
    stay=inpatient(ip.desk,"admit",request=approved(ip),bed=ip.a,verified_patient=ip.s.patient.pk)
    ip.placement=Assignment.objects.get(stay_id=stay).pk
    ip.duty=do(ip.manager,"assign-patient",shift=ip.shift,placement=ip.placement,function="primary")
    return ip

def test_chart_tasks_and_revocation(duty):
    ip=duty
    p=ip.placement
    user=ip.nurse
    assert api(user).get(BASE+f"chart/{p}/").json()["allergy_status"]=="unknown"
    assert api(ip.admin).get(BASE+f"chart/{p}/").status_code in (403,404)
    key=uuid4()
    obs=dict(placement=p,measurement="temperature",value="36.5",observed_at=timezone.now(),source="Synthetic input")
    o=do(user,"observation",key=key,**obs)
    assert do(user,"observation",key=key,**obs)==o
    assert Entry.objects.get(pk=o).kind=="vital"
    a=do(user,"start-activity",kind="note",placement=p,detail="Training note",due=timezone.now())
    do(user,"update-activity",activity=a,revision=1,detail="Signed fictional note",state="completed")
    assert post(user,"update-activity",activity=a,revision=2,detail="Overwrite",state="completed").status_code==409
    original=Entry.objects.get(kind="nursing_note")
    do(user,"correct-note",placement=p,original=original.pk,detail="Corrected synthetic text",reason="Training correction")
    assert Entry.objects.get(pk=original.pk).fields["detail"]=="Signed fictional note"
    do(ip.manager,"end-duty",duty=ip.duty)
    assert api(user).get(BASE+f"chart/{p}/").status_code==404
    assert post(user,"observation",**obs).status_code==404

@pytest.fixture
def med(duty,settings):
    settings.NURSING_EMAR_DEMO=True
    ip=duty
    s=ip.s
    ap=Appointment.objects.create(patient=s.patient,slot=s.first,status="Confirmed",phone="000")
    ip.enc.appointment=ap;ip.enc.save()
    m=Medicine.objects.create(code="TRAIN-EMAR-01",name="Fictional training item",unit="training unit",barcode="SIMULATED-A")
    ip.pharm=User.objects.create_user(username="training-pharm",role="pharmacist",location=s.campus)
    lot=PharmacyLot.objects.create(location=s.campus,medicine=m,lot="TRAIN",expiry=timezone.localdate()+timedelta(days=30),balance=4)
    base="/api/v1/pharmacy/orders/"
    rx=api(s.physician).post(base,{"request_key":str(uuid4()),"code":m.code,"quantity":1,"appointment":ap.pk,"directions":"Training text. No generated instructions."},format="json")
    assert rx.status_code==201,rx.content
    rxid=rx.json()["id"]
    for args in ({"decision":"Verify"},{"decision":"Dispense","lot":lot.pk,"barcode":m.barcode}):
        assert api(ip.pharm).post(base+f"{rxid}/process/",args,format="json").status_code==200
    ip.order=do(s.physician,"clarify-order",placement=ip.placement,prescription=rxid,amount="1",unit="training unit",route="simulation",scheduled=timezone.now())
    ip.dose=do(ip.pharm,"review-order",order=ip.order,revision=1,confirm_routine_synthetic=True)
    ip.supply=PharmacyEvent.objects.get(prescription_id=rxid,kind="Dispensed").pk
    ip.lot=lot
    return ip

def verify(ip,patient="correct"):
    return do(ip.nurse,"verify-dose",placement=ip.placement,occurrence=ip.dose,
              patient_identifier=f"CB-{ip.s.patient.pk:08d}" if patient=="correct" else "WRONG",
              package_identifier="SIMULATED-A",method="manual")

def values(ip,verification):
    return dict(placement=ip.placement,occurrence=ip.dose,verification=verification,supply=ip.supply,
        scheduled_time=Occurrence.objects.get(pk=ip.dose).due,amount="1",unit="training unit",route="simulation",occurred=timezone.now(),confirm=True,allergy_reviewed=True)
def allergies(ip):
    Entry.objects.create(encounter=ip.enc,kind="allergy_review",author=ip.s.physician,fields={"assessment":"none reported during review"})

def test_administer_and_correct(med):
    ip=med
    bad=verify(ip,"bad")
    assert not Verification.objects.get(pk=bad).matched
    good=verify(ip)
    args=values(ip,good); key=uuid4()
    assert post(ip.nurse,"record-administration",**args).status_code==409
    allergies(ip)
    assert post(ip.nurse,"record-administration",**values(ip,bad)).status_code==404
    event=do(ip.nurse,"record-administration",key=key,**args)
    assert do(ip.nurse,"record-administration",key=key,**args)==event
    assert post(ip.nurse,"record-administration",**args).status_code==409
    ip.lot.refresh_from_db()
    assert ip.lot.balance==3 and Administration.objects.count()==1
    c=do(ip.nurse,"request-correction",administration=event,kind="entered_in_error",reason="Synthetic error")
    assert post(ip.nurse,"approve-correction",correction=c).status_code==403
    do(ip.manager,"approve-correction",correction=c)
    assert Correction.objects.get(pk=c).reviewed and Administration.objects.filter(pk=event).exists()

def test_discontinued_dose(med):
    ip=med
    v=verify(ip)
    do(ip.s.physician,"stop-order",order=ip.order,revision=2,state="discontinued")
    assert post(ip.nurse,"record-administration",**values(ip,v)).status_code==409
    assert not Administration.objects.exists()

@pytest.mark.django_db(transaction=True)
def test_racing_nonadministration(med):
    ip=med
    gate=Barrier(2)
    def run(i):
        close_old_connections()
        try:
            nurse=User.objects.get(pk=ip.nurse.pk)
            gate.wait(timeout=10)
            return post(nurse,"record-not-given",placement=ip.placement,occurrence=ip.dose,status="refused",reason="Synthetic refusal",occurred=timezone.now()).status_code
        finally: connections.close_all()
    with ThreadPoolExecutor(2) as pool: assert sorted(pool.map(run,range(2)))==[201,409]
    assert Administration.objects.get().amount is None

def test_changed_role_loses_assignment(duty):
    ip = duty
    ip.nurse.role = "admin"
    ip.nurse.save(update_fields=["role"])
    from nursing.services import active
    assert not active(ip.nurse).exists()


@pytest.mark.django_db(transaction=True)
def test_same_administration_key_race(med):
    ip = med
    allergies(ip)
    args = values(ip, verify(ip))
    wrong_time = dict(args, scheduled_time=args["scheduled_time"] + timedelta(hours=1))
    assert post(ip.nurse, "record-administration", **wrong_time).status_code == 409
    key = uuid4()
    gate = Barrier(2)
    def submit():
        close_old_connections()
        try:
            actor = User.objects.get(pk=ip.nurse.pk)
            gate.wait(timeout=10)
            return do(actor, "record-administration", key=key, **args)
        finally:
            connections.close_all()
    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(submit) for _ in range(2)]
        event_ids = [future.result() for future in futures]
    assert event_ids == [Administration.objects.get().pk] * 2

def test_changed_order_invalidates_verification(med):
    from nursing.models import OrderRevision
    ip = med
    v = verify(ip)
    do(ip.s.physician, "change-order", order=ip.order, revision=2, amount="2",
       unit="training unit", route="simulation", scheduled=timezone.now(), reason="Training revision")
    assert post(ip.nurse, "record-administration", **values(ip,v)).status_code == 409
    assert list(OrderRevision.objects.order_by("version").values_list("state",flat=True)) == ["clarified","active","clarified"]
    assert not Administration.objects.exists()


def test_independent_verification(med, settings):
    ip = med
    settings.NURSING_EMAR_SECOND_CHECK = True
    allergies(ip)
    v = verify(ip)
    assert post(ip.nurse,"record-administration",**values(ip,v)).status_code == 404
    now = timezone.now()
    second = User.objects.create_user(username="training-checker", role="nurse", location=ip.s.campus)
    for n in (ip.nurse,second):
        if n==second:
            do(ip.admin,"profile",nurse=n.pk,staff_code="TRAIN-2",title="Training nurse",qualification="Training only",supervisor=ip.manager.pk,enabled=True)
        for c in (["double_check"] if n==ip.nurse else ["assignment","emar","double_check","handover"]):
            do(ip.admin,"credential",nurse=n.pk,competency=c,reference="Training",expires=now+timedelta(days=2))
    shift = do(ip.manager,"schedule",ward=ip.ward,nurse=second.pk,starts=now-timedelta(hours=1),ends=now+timedelta(hours=7),category="night")
    do(ip.manager,"shift-state",shift=shift,revision=1,state="approved")
    do(ip.manager,"shift-state",shift=shift,revision=2,state="published")
    do(second,"attendance",shift=shift,state="arrived")
    do(ip.manager,"assign-patient",shift=shift,placement=ip.placement,function="covering")
    args=dict(placement=ip.placement,occurrence=ip.dose,verification=v,patient_identifier=f"CB-{ip.s.patient.pk:08d}",package_identifier="SIMULATED-A",
        amount="1",unit="training unit",route="simulation",scheduled_time=Occurrence.objects.get(pk=ip.dose).due)
    assert post(ip.nurse,"second-check",**args).status_code==409
    do(second,"second-check",**args)
    do(ip.nurse,"record-administration",**values(ip,v))
    handover=do(ip.nurse,"present-handover",placement=ip.placement,recipient=second.pk,summary="Training summary",outstanding="Training review",concerns="Training only",follow_up="Review")
    assert post(ip.nurse,"acknowledge-handover",activity=handover).status_code==404
    do(second,"acknowledge-handover",activity=handover)

@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["shift", "task"])
def test_competing_revisions(duty, operation):
    ip = duty
    if operation == "task":
        obj = do(ip.nurse, "start-activity", kind="task", placement=ip.placement, detail="Training task", due=timezone.now())
        command, actor = "update-activity", ip.nurse
        args = {"activity":obj, "revision":1, "state":"completed", "detail":"Training response"}
    else:
        now = timezone.now()
        obj = do(ip.manager, "schedule", ward=ip.ward, nurse=ip.nurse.pk, starts=now+timedelta(hours=12), ends=now+timedelta(hours=20), category="day")
        command, actor = "shift-state", ip.manager
        args = {"shift":obj, "revision":1, "state":"approved"}
    gate = Barrier(2)
    def submit():
        close_old_connections()
        try:
            u = User.objects.get(pk=actor.pk)
            gate.wait(timeout=10)
            return post(u,command,**args).status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(2) as pool:
        submissions = [pool.submit(submit) for _ in range(2)]
        assert sorted(f.result() for f in submissions) == [201,409]


def test_transfer_ends_chart_access(duty):
    ip = duty
    placement = Assignment.objects.get(pk=ip.placement)
    move = inpatient(ip.bed,"request-transfer",stay=placement.stay_id,destination=ip.b,reason="Training transfer")
    inpatient(ip.bed,"accept-transfer",transfer=move)
    inpatient(ip.s.physician,"handover",transfer=move,summary="Training summary",concerns="Training concerns",tasks="Training task",precautions="Training precautions")
    inpatient(ip.manager,"acknowledge",transfer=move)
    inpatient(ip.bed,"complete-transfer",transfer=move)
    assert api(ip.nurse).get(BASE+f"chart/{placement.pk}/").status_code == 404
    assert api(ip.nurse).get(BASE+"assignments/").json()["count"] == 0
    assert not api(ip.nurse).get("/api/v1/ehr/nursing/").json()["results"]

def test_bedside_context_and_amendment(med):
    ip=med
    def chart():
        return api(ip.nurse).get(BASE+f"chart/{ip.placement}/").json()
    dose=chart()["due_doses"][0]
    assert dose["id"]==ip.dose and dose["supplies"][0]["id"]==ip.supply and dose["verification"] is None
    verification=verify(ip)
    assert chart()["due_doses"][0]["verification"]==verification
    allergies(ip)
    event=do(ip.nurse,"record-administration",**values(ip,verification))
    correction=do(ip.nurse,"request-correction",administration=event,kind="entered_in_error",reason="Training error")
    assert chart()["medication_history"][0]["effective_status"]=="administered"
    do(ip.manager,"approve-correction",correction=correction)
    row=api(ip.nurse).get(BASE+"administrations/").json()["results"][0]
    assert row["status"]=="administered" and row["effective_status"]=="entered_in_error"
    assert row["corrections"][0]["reason"]=="Training error" and chart()["due_doses"]==[]


def test_staffing_policy_gap(duty):
    ip=duty
    def report():
        return api(ip.manager).get(BASE+"reports/",{"ward":ip.ward}).json()["results"][0]["ward_coverage"][0]
    assert report()["shortfall"] is None
    do(ip.admin,"staffing-policy",ward=ip.ward,reference="Synthetic",minimum_rest_minutes=0,maximum_shift_minutes=900,required_staff=3,assessment="Training")
    assert report()["present"]==1 and report()["shortfall"]==2


def test_plan_task_and_assessment_amendment(duty):
    ip=duty
    plan=Entry.objects.create(encounter=ip.enc,kind="plan",author=ip.s.physician,fields={"goal":"Training goal"})
    task=do(ip.nurse,"plan-task",placement=ip.placement,plan=plan.pk,detail="Training follow-up",due=timezone.now())
    do(ip.nurse,"update-activity",activity=task,revision=1,detail="Training completion",state="completed")
    from nursing.models import Activity,AssessmentRecord,AssessmentTemplate
    assert Activity.objects.get(pk=task).entry_id==plan.pk
    template=AssessmentTemplate.objects.create(campus=ip.s.campus,name="Training",version=1,prompts=["mobility"],policy="Training only")
    a=do(ip.nurse,"assess",placement=ip.placement,template=template.pk,answers='{"mobility":"fictional"}',observed=timezone.now())
    do(ip.nurse,"update-activity",activity=a,revision=1,detail="Training",state="completed")
    b=do(ip.nurse,"correct-assessment",activity=a,answers='{"mobility":"amended"}',reason="Training correction")
    assert AssessmentRecord.objects.get(activity_id=b).corrects.answers=={"mobility":"fictional"}

def test_period_metrics_by_documentation_time(med):
    ip=med
    now=timezone.now()
    do(ip.nurse,"record-not-given",placement=ip.placement,occurrence=ip.dose,status="refused",reason="Training",occurred=now)
    url=BASE+"reports/"
    response=api(ip.manager).get(url,{"start":(now-timedelta(hours=1)).isoformat(),"end":(now+timedelta(hours=1)).isoformat()})
    assert response.json()["results"][0]["period"]["documented_outcomes"]=={"refused":1}
    assert api(ip.manager).get(url,{"start":"2026-01-01"}).status_code==400

def test_finite_course_review_is_versioned(med):
    from care.models import Prescription
    from nursing.models import Order
    ip=med
    order=Order.objects.get(pk=ip.order)
    args=dict(order=order.pk,amount="1",unit="training unit",route="simulation",scheduled=order.scheduled)
    do(ip.s.physician,"change-order",revision=2,reason="Synthetic new schedule",**args)
    assert post(ip.s.physician,"set-course",order=order.pk,revision=3,count=2,interval_minutes=61).status_code==409
    Prescription.objects.filter(pk=order.prescription_id).update(quantity=2)
    do(ip.s.physician,"set-course",order=order.pk,revision=3,count=2,interval_minutes=61)
    do(ip.pharm,"review-order",order=order.pk,revision=4,confirm_routine_synthetic=True)
    timestamps=list(Occurrence.objects.filter(order=order,version=5).order_by("due").values_list("due",flat=True))
    assert timestamps==[order.scheduled,order.scheduled+timedelta(minutes=61)]
    assert api(ip.nurse).get(BASE+"medication-schedules/").json()["count"]==2
    do(ip.s.physician,"stop-order",order=order.pk,revision=5,state="held")
    assert api(ip.nurse).get(BASE+"medication-schedules/").json()["count"]==0

def test_measured_range_and_revocation(duty):
    ip=duty
    now=timezone.now()
    do(ip.nurse,"observation",measurement="temperature",placement=ip.placement,value="36.5",observed_at=now-timedelta(minutes=20),source="Training")
    path=BASE+f"chart/{ip.placement}/trend/"
    def query(start):
        return api(ip.nurse).get(path,{"measurement":"temperature","start":start.isoformat(),"end":now.isoformat()})
    assert query(now-timedelta(minutes=10)).json()["results"]==[]
    assert len(query(now-timedelta(hours=1)).json()["results"])==1
    do(ip.manager,"end-duty",duty=ip.duty)
    assert query(now-timedelta(hours=1)).status_code==404
