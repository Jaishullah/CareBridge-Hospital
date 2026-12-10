from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.db import close_old_connections,connections
from django.utils import timezone
from rest_framework.test import APIClient
from care.models import User
from ehr.models import Encounter,ClinicalDocument
from inpatient.models import (Assignment,Bed,Command,Event,Reservation,Stay,Turnover)
from inpatient.queries import chart_stay

pytestmark=pytest.mark.django_db
BASE="/api/v1/inpatient/"


def api(u):
    c=APIClient()
    c.force_authenticate(user=u)
    return c


def post(u,action,key=None,**data):
    return api(u).post(BASE+"actions/"+action+"/",dict(request_key=str(key or uuid4()),**data),format="json")


def do(u,action,**data):
    result=post(u,action,**data)
    assert result.status_code in (200,201),(action,result.content)
    return result.json()["id"]


def read(u,resource,**filters):
    response=api(u).get(BASE+resource+"/",filters)
    assert response.status_code==200,response.content
    return response.json()


@pytest.fixture
def ip(scenario):
    s=scenario
    def member(role,name=None,site=None):
        return User.objects.create_user(username=name or role,role=role,location=site or s.campus)
    x=SimpleNamespace(s=s,manager=member("ward_manager"),desk=member("admissions"),bed=member("bed_manager"),
                     cleaner=member("housekeeping"),nurse=member("nurse"),admin=member("admin"),foreign=member("bed_manager","west",s.second))
    x.ward=do(x.admin,"create-ward",department=s.department.pk,manager=x.manager.pk,name="Synthetic Ward",code="SYN",kind="observation",building="A",floor="2")
    x.room=do(x.manager,"create-room",ward=x.ward,number="201",kind="general",capacity=2,accessible=True,restricted=False)
    x.a,x.b=[do(x.bed,"create-bed",room=x.room,code=c,kind="standard") for c in ("A","B")]
    x.enc=Encounter.objects.create(patient=s.patient,doctor=s.doctor,campus=s.campus,opened_by=s.physician)
    return x


def approved(ip,enc=None):
    r=do(ip.s.physician,"request-admission",encounter=str((enc or ip.enc).pk),ward=ip.ward,reason="Synthetic evaluation",kind="planned",priority="routine",requested_date="2030-01-01",accessible=True)
    do(ip.desk,"decide-request",request=r,decision="approved",reason="Fictional admission authorized")
    return r


def test_full_stay_handover_discharge_and_cleaning(ip):
    s=ip.s
    r=approved(ip)
    do(ip.bed,"reserve",request=r,bed=ip.a,minutes=30)
    assert read(ip.bed,"availability")["count"]==1
    key=uuid4()
    values=dict(request=r,bed=ip.a,verified_patient=s.patient.pk)
    stay=do(ip.desk,"admit",key=key,**values)
    assert do(ip.desk,"admit",key=key,**values)==stay and Stay.objects.count()==1
    assert post(ip.desk,"admit",key=key,**{**values,"bed":ip.b}).status_code==409
    do(ip.manager,"ward-duty",ward=ip.ward,nurse=ip.nurse.pk,minutes=90)
    do(ip.manager,"assign-nurse",stay=stay,nurse=ip.nurse.pk,minutes=60)
    assert read(ip.nurse,"admissions")["count"]==1
    from ehr.models import Entry
    Entry.objects.create(encounter=ip.enc,author=s.physician,kind="plan",fields={"goal":"Training goal","action":"Review training task","follow_up":"Training follow-up"})
    nursing=api(ip.nurse).get("/api/v1/ehr/nursing/").json()["results"]
    assert nursing[0]["inpatient_tasks"][0]["fields"]["goal"]=="Training goal"
    chart=api(s.physician).get(f"/api/v1/ehr/encounters/{ip.enc.pk}/")
    assert chart.status_code==200 and chart.json()["inpatient"]["bed"]=="A"
    t=do(ip.bed,"request-transfer",stay=stay,destination=ip.b,reason="Synthetic move")
    do(ip.bed,"accept-transfer",transfer=t)
    assert post(ip.bed,"complete-transfer",transfer=t).status_code==409
    do(s.physician,"handover",transfer=t,summary="Training situation",concerns="Training background",tasks="Pending synthetic task",precautions="Synthetic precautions")
    sent=read(ip.nurse,"handovers")["results"][0]
    assert sent["sent_at"] and sent["acknowledged_at"] is None
    assert sent["source__stay__patient_id"]==s.patient.pk
    do(ip.nurse,"acknowledge",transfer=t)
    handoff=read(ip.manager,"handovers")["results"][0]
    assert handoff["acknowledged_at"]>=sent["sent_at"]
    assert "source__stay__patient_id" not in read(ip.bed,"transfers")["results"][0]
    do(ip.bed,"complete-transfer",transfer=t)
    assert chart_stay(ip.enc)["bed"]=="B"
    assert read(ip.nurse,"admissions")["count"]==0
    assert Assignment.objects.filter(ended=None).count()==1
    assert read(ip.cleaner,"turnover")["count"]==1
    assert "patient" not in str(read(ip.cleaner,"turnover"))
    do(s.physician,"plan-discharge",stay=stay,expected="2030-01-01",tasks="Checked",follow_up="Training follow-up",instructions="Training text",transport="Fictional",medication_review="Recorded")
    assert post(ip.desk,"depart",stay=stay,verified_patient=s.patient.pk).status_code==409
    doc=ClinicalDocument.objects.create(encounter=ip.enc,author=s.physician,title="Synthetic summary",body="Training",digest="d"*64)
    assert post(ip.admin,"authorize-discharge",stay=stay,document=doc.pk,disposition="Training").status_code==403
    do(s.physician,"authorize-discharge",stay=stay,document=doc.pk,disposition="Training")
    depart_key=uuid4()
    do(ip.desk,"depart",key=depart_key,stay=stay,verified_patient=s.patient.pk)
    do(ip.desk,"depart",key=depart_key,stay=stay,verified_patient=s.patient.pk)
    assert read(ip.bed,"availability")["count"]==0
    for task in Turnover.objects.all():
        for actor,step in [(ip.cleaner,"start"),(ip.cleaner,"cleaned"),(ip.bed,"inspect")]:
            do(actor,"turnover-step",turnover=task.pk,step=step,reason="Synthetic check")
    assert read(ip.bed,"availability")["count"]==2
    stats=read(ip.admin,"reports")
    assert stats["daily_discharges"][0]["count"]==1 and stats["active_inpatients"]==0
    assert stats["mean_stay_hours"] is not None and Event.objects.filter(action="depart").count()==1


def test_capacity_permissions_and_expiry(ip):
    assert post(ip.bed,"create-bed",room=ip.room,code="C",kind="standard").status_code==409
    assert post(ip.foreign,"set-bed-status",bed=ip.a,status="blocked",reason="Wrong campus").status_code==403
    assert api(ip.cleaner).get(BASE+"admissions/").status_code==403
    assert "inspect" not in read(ip.cleaner,"workspace")["actions"]["turnover-step"]["step"]
    assert api(ip.s.patient).get(BASE+"beds/").status_code==403
    do(ip.bed,"set-bed-status",bed=ip.a,status="maintenance",reason="Synthetic repair")
    r=approved(ip)
    assert post(ip.desk,"admit",request=r,bed=ip.a,verified_patient=ip.s.patient.pk).status_code==409
    do(ip.bed,"reserve",request=r,bed=ip.b,minutes=1)
    assert read(ip.bed,"reservations")["count"]==1
    Reservation.objects.update(expires=timezone.now())
    assert read(ip.bed,"reservations")["count"]==0
    slot=read(ip.bed,"beds",search="B")["results"][0]
    assert not slot["occupied"] and not slot["reserved"]
    assert read(ip.bed,"availability")["count"]==1
    assert post(ip.desk,"admit",request=r,bed=ip.b,verified_patient=ip.s.other.pk).status_code==409
    do(ip.desk,"admit",request=r,bed=ip.b,verified_patient=ip.s.patient.pk)
    assert Event.objects.filter(action="expire-reservation").count()==1


@pytest.mark.parametrize("mode",["admit","reserve"])
@pytest.mark.django_db(transaction=True)
def test_racing_two_staff_one_bed(ip,mode):
    s=ip.s
    other=Encounter.objects.create(patient=s.other,doctor=s.doctor,campus=s.campus,opened_by=s.physician)
    requests=[approved(ip),approved(ip,other)]
    gate=Barrier(2)
    def run(index):
        close_old_connections()
        try:
            actor=User.objects.get(pk=[ip.desk.pk,ip.bed.pk][index])
            params=dict(request=requests[index],bed=ip.a)
            params.update({"verified_patient":[s.patient.pk,s.other.pk][index]} if mode=="admit" else {"minutes":30})
            gate.wait(timeout=10)
            return post(actor,mode,**params).status_code
        finally: connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool: codes=sorted(pool.map(run,range(2)))
    assert codes==[201,409]
    assert (Assignment if mode=="admit" else Reservation).objects.filter(ended=None).count()==1


def test_cross_campus_move_requires_destination_team_and_keeps_source_history(ip):
    from care.models import Department
    s=ip.s
    second_mgr=User.objects.create_user(username="west-manager",role="ward_manager",location=s.second)
    second_admin=User.objects.create_user(username="west-admin",role="admin",location=s.second)
    dept=Department.objects.create(name="Synthetic west ward department",location=s.second,group="training")
    w=do(second_admin,"create-ward",department=dept.pk,manager=second_mgr.pk,name="West training",code="WEST",kind="general",building="West",floor="1")
    room=do(second_mgr,"create-room",ward=w,number="WEST1",kind="general",capacity=1,accessible=True,restricted=False)
    dest=do(ip.foreign,"create-bed",room=room,code="WEST-B",kind="standard")
    stay=do(ip.desk,"admit",request=approved(ip),bed=ip.a,verified_patient=s.patient.pk)
    t=do(ip.manager,"request-transfer",stay=stay,destination=dest,reason="Synthetic referral")
    assert post(ip.manager,"accept-transfer",transfer=t).status_code==403
    do(second_mgr,"accept-transfer",transfer=t)
    do(ip.manager,"handover",transfer=t,summary="Synthetic summary",concerns="None recorded",tasks="Training",precautions="Training")
    assert post(ip.manager,"acknowledge",transfer=t).status_code==403
    do(second_mgr,"acknowledge",transfer=t)
    do(ip.foreign,"complete-transfer",transfer=t)
    assert chart_stay(ip.enc)["bed"]=="WEST-B"
    assert read(ip.manager,"admissions")["count"]==0
    assert read(second_mgr,"admissions")["count"]==1
    assert api(ip.cleaner).get(BASE+"handovers/").status_code==403


def test_request_waitlist_cancellation_and_closed_room(ip):
    r=approved(ip)
    do(ip.desk,"decide-request",request=r,decision="waitlisted",reason="Synthetic placement delay")
    do(ip.s.physician,"set-priority",request=r,priority="urgent",reason="Clinician decision in training")
    assert post(ip.desk,"admit",request=r,bed=ip.a,verified_patient=ip.s.patient.pk).status_code==409
    do(ip.desk,"decide-request",request=r,decision="approved",reason="Accommodation available")
    do(ip.manager,"set-location-status",level="room",location=ip.room,active=False,reason="Training closure")
    assert read(ip.bed,"availability")["count"]==0
    do(ip.s.physician,"decide-request",request=r,decision="cancelled",reason="Training cancellation")
    assert read(ip.desk,"admission-requests")["results"][0]["status"]=="cancelled"


def test_room_maintenance_controls_all_beds_and_preserves_other_restrictions(ip):
    update=dict(room=ip.room,maintenance=True,reason="Synthetic room repair")
    assert post(ip.foreign,"room-maintenance",**update).status_code==403
    do(ip.manager,"room-maintenance",**update)
    assert read(ip.manager,"rooms")["results"][0]["maintenance"]
    assert read(ip.bed,"availability")["count"]==0
    assert read(ip.bed,"beds",state="maintenance")["count"]==2
    req=approved(ip)
    assert post(ip.desk,"admit",request=req,bed=ip.a,verified_patient=ip.s.patient.pk).status_code==409
    do(ip.bed,"set-bed-status",bed=ip.b,status="blocked",reason="Synthetic bed repair")
    do(ip.manager,"room-maintenance",**{**update,"maintenance":False})
    assert read(ip.bed,"availability")["count"]==1
    do(ip.desk,"admit",request=req,bed=ip.a,verified_patient=ip.s.patient.pk)
    assert post(ip.manager,"room-maintenance",**update).status_code==409
    assert Event.objects.filter(action="room-maintenance").count()==2
