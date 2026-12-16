from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.utils import timezone
from django.db import connections,close_old_connections
from care.models import User
from radiology.models import ImagingOrder,Report,Communication
from .fhir_schema import assert_r4_schema
from .test_inpatient import ip,api

pytestmark=pytest.mark.django_db
BASE="/api/v1/radiology/"


def post(user,action,key=None,**args):
    return api(user).post(BASE+"actions/"+action+"/",{"request_key":str(key or uuid4()),**args},format="json")


def do(user,action,**args):
    result=post(user,action,**args)
    assert result.status_code in (200,201),result.content
    return result.json()


def read(user,resource):
    response=api(user).get(BASE+resource+"/")
    assert response.status_code==200,response.content
    return response.json()["results"]


@pytest.fixture
def ris(ip,request):
    ip.modality=getattr(request,"param","MR")
    for field,role in [("tech","rad_tech"),("reader","radiologist"),("scheduler","rad_scheduler")]:
        setattr(ip,field,User.objects.create_user(username="synthetic-"+role,role=role,location=ip.s.campus))
    ip.proc=do(ip.admin,"procedure",code="MR-T",name="Fictional MR study",modality=ip.modality,contrast=ip.modality=="CT")["id"]
    ip.unit=do(ip.admin,"equipment",department=ip.s.department.pk,room="Training room",name="Training unit",modality=ip.modality)["id"]
    now=timezone.now()
    for u in [ip.tech,ip.reader]:
        do(ip.admin,"credential",staff=u.pk,modality=ip.modality,expires=now+timedelta(days=10))
    ip.order_args={"encounter":str(ip.enc.pk),"procedure":ip.proc,"indication":"Synthetic teaching request","priority":"routine"}
    ip.order=do(ip.s.physician,"request",**ip.order_args)["id"]
    ip.booking=dict(equipment=ip.unit,technologist=ip.tech.pk,reader=ip.reader.pk,starts=now,ends=now+timedelta(minutes=40))
    return ip


@pytest.mark.parametrize("ris",["DX","CT","MR","US"],indirect=True)
def test_reporting_chain(ris):
    x=ris
    order=x.order
    do(x.scheduler,"schedule",order=order,revision=1,**x.booking)
    assert post(x.tech,"arrive",order=order,revision=2,patient_identifier="OTHER").status_code==409
    do(x.tech,"arrive",order=order,revision=2,patient_identifier=f"CB-{x.s.patient.pk:08d}")
    assert post(x.tech,"start",order=order,revision=3).status_code==409
    screen=dict(policy="Synthetic only",preparation="Training record",mri="Training review",contrast="Not planned")
    do(x.tech,"screen",order=order,revision=3,decision="hold",**screen)
    assert post(x.tech,"start",order=order,revision=4).status_code==409
    do(x.tech,"screen",order=order,revision=4,decision="reviewed",**screen)
    if x.modality in ["MR","CT"]:
        assert post(x.tech,"start",order=order,revision=5).status_code==409
    do(x.reader,"authorize-screening",order=order,revision=5,policy="Synthetic reader review",decision="reviewed")
    do(x.tech,"start",order=order,revision=6)
    do(x.tech,"complete",order=order,revision=7,study_uid="2.25.123456789")
    do(x.reader,"draft",order=order,revision=8,findings="Fictional finding",impression="Training summary")
    assert read(x.s.patient,"reports")==[] and read(x.s.physician,"reports")==[]
    assert post(x.tech,"finalize",order=order,revision=9,confirm=True).status_code==403
    do(x.reader,"finalize",order=order,revision=9,confirm=True)
    assert read(x.s.physician,"reports")[0]["signed"] and read(x.s.patient,"reports")==[]
    c=do(x.reader,"notify",order=order,revision=10,message="Synthetic communication")["id"]
    assert not Communication.objects.get(pk=c).acknowledged
    assert post(x.reader,"communication-step",communication=c,kind="closed",detail="Training").status_code==409
    do(x.reader,"communication-step",communication=c,kind="attempt",detail="Simulated call")
    do(x.s.physician,"acknowledge",communication=c)
    do(x.reader,"communication-step",communication=c,kind="closed",detail="Training acknowledged")
    do(x.reader,"release",order=order,revision=11)
    report=read(x.s.patient,"reports")[0]
    pdf=BASE+f'reports/{report["id"]}/pdf/'
    fhir=pdf.replace("/pdf/","/fhir/")
    exported=api(x.s.patient).get(fhir).json()
    assert exported["resourceType"]=="DiagnosticReport" and exported["status"]=="final"
    assert_r4_schema(exported)
    assert api(x.s.other).get(fhir).status_code==404
    response=api(x.s.patient).get(pdf)
    assert response.content.startswith(b"%PDF") and api(x.s.other).get(pdf).status_code==404
    assert read(x.s.other,"reports")==[]
    do(x.reader,"amend",order=order,revision=12,reason="Synthetic correction",findings="Fictional amendment",impression="Updated training summary")
    assert read(x.s.patient,"reports")[0]["version"]==1
    do(x.reader,"finalize",order=order,revision=13,confirm=True)
    do(x.reader,"release",order=order,revision=14)
    assert read(x.s.patient,"reports")[0]["version"]==2
    assert Report.objects.get(pk=report["id"]).findings=="Fictional finding"
    assert api(x.s.physician).get(f"/api/v1/ehr/encounters/{x.enc.pk}/").json()["radiology_reports"][0]["version"]==2


def test_roles_restrictions_and_replay(ris):
    x=ris
    key=uuid4()
    a=do(x.s.physician,"request",key=key,**x.order_args)
    assert do(x.s.physician,"request",key=key,**x.order_args)==a
    assert post(x.s.physician,"request",key=key,**{**x.order_args,"priority":"urgent"}).status_code==409
    assert read(x.tech,"orders")==[] and read(x.reader,"orders")==[]
    assert read(x.s.other,"reports")==[]
    assert api(x.admin).get(BASE+"orders/").status_code==403
    do(x.admin,"availability",equipment=x.unit,available=False,reason="Training outage")
    assert post(x.scheduler,"schedule",order=x.order,revision=1,**x.booking).status_code==404
    other=User.objects.create_user(username="other-ris-scheduler",role="rad_scheduler",location=x.s.second)
    assert read(other,"orders")==[]
    assert post(other,"cancel",order=x.order,revision=1,reason="Test").status_code==404


@pytest.mark.django_db(transaction=True)
def test_booking_race(ris):
    x=ris
    other=do(x.s.physician,"request",**x.order_args)["id"]
    gate=Barrier(2)
    def book(pk):
        close_old_connections()
        try:
            u=User.objects.get(pk=x.scheduler.pk)
            gate.wait(timeout=8)
            return post(u,"schedule",order=pk,revision=1,**x.booking).status_code
        finally: connections.close_all()
    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(book,[other,x.order]))==[201,409]
    assert ImagingOrder.objects.filter(state="scheduled").count()==1

def test_archive_boundary(ris):
    from dataclasses import replace
    from radiology.pacs import archive_status
    order=ImagingOrder.objects.get(pk=ris.order)
    order.study_uid="2.25.991"
    class Archive:
        def __init__(self,mode): self.mode=mode
        def find_study(self,identity):
            if self.mode=="offline": raise TimeoutError()
            if self.mode=="other": return [replace(identity,patient_reference="OTHER")]
            if self.mode=="empty": return []
            return [identity]
    assert archive_status(order)=="unconfigured"
    for mode,result in [("offline","unavailable"),("other","identity_review"),("empty","missing"),("same","matched")]:
        assert archive_status(order,Archive(mode))==result

def test_triage_catalog_and_maintenance(ris):
    x=ris
    do(x.admin,"procedure-details",procedure=x.proc,body_region="Training",laterality="left",duration_minutes=45,preparation="Synthetic instructions")
    order=do(x.s.physician,"request-with-question",clinical_question="Training question",**x.order_args)["id"]
    do(x.scheduler,"triage",order=order,revision=1,decision="clarification",reason="Training clarification")
    assert read(x.s.physician,"orders")[0]["latest_message"]=="Training clarification"
    do(x.s.physician,"respond",order=order,revision=2,answer="Training response")
    do(x.scheduler,"triage",order=order,revision=3,decision="waitlisted",reason="Training wait")
    do(x.admin,"maintenance",equipment=x.unit,starts=x.booking["starts"],ends=x.booking["ends"],reason="Training inspection")
    assert post(x.scheduler,"schedule",order=order,revision=4,**x.booking).status_code==409
    do(x.scheduler,"triage",order=order,revision=4,decision="rejected",reason="Training decision")
    assert ImagingOrder.objects.get(pk=order).state=="rejected"


def test_versioned_screening(ris):
    x=ris
    template=do(x.admin,"screening-template",procedure=x.proc,policy="Synthetic questionnaire",prompts="Training device history")["id"]
    do(x.scheduler,"schedule",order=x.order,revision=1,**x.booking)
    do(x.tech,"arrive",order=x.order,revision=2,patient_identifier=f"CB-{x.s.patient.pk:08d}")
    args=dict(order=x.order,revision=3,preparation="Synthetic",mri="Synthetic",contrast="Synthetic",decision="reviewed")
    assert post(x.tech,"screen",policy="Training",**args).status_code==409
    do(x.tech,"screen-with-template",template=template,answers='{"Training device history":"Training response"}',**args)
    do(x.reader,"authorize-screening",order=x.order,revision=4,policy="Training",decision="reviewed")
    do(x.admin,"screening-template",procedure=x.proc,policy="Synthetic v2",prompts="New field")
    assert post(x.tech,"start",order=x.order,revision=5).status_code==409
    assert read(x.reader,"screenings")[1]["screeninganswers__answers"]=={"Training device history":"Training response"}


def test_archive_unconfigured_and_denial(ris):
    x=ris
    do(x.scheduler,"schedule",order=x.order,revision=1,**x.booking)
    ImagingOrder.objects.filter(pk=x.order).update(study_uid="2.25.1")
    path=BASE+f"orders/{x.order}/images/"
    assert api(x.reader).get(path).status_code==503
    assert api(x.s.patient).get(path).status_code==403



@pytest.mark.parametrize(
    ("archive_fault", "expected_status"),
    [("ambiguous", 409), ("timeout", 503), ("oversized", 503)],
)
def test_archive_rejects_unusable_responses(ris, settings, monkeypatch, archive_fault, expected_status):
    from contextlib import nullcontext
    from email.message import Message
    from types import SimpleNamespace
    from radiology import archive

    do(ris.scheduler, "schedule", order=ris.order, revision=1, **ris.booking)
    ImagingOrder.objects.filter(pk=ris.order).update(study_uid="2.25.1")
    settings.RIS_ARCHIVES = {str(ris.s.campus.pk): {"url": "http://127.0.0.1:18042/dicom-web"}}

    def open_response(request, *, timeout):
        assert request.headers["Accept"] == "application/dicom+json"
        assert timeout == 5
        if archive_fault == "timeout":
            raise TimeoutError()
        body = b"[{}, {}]" if archive_fault == "ambiguous" else b"x" * (8 * 1024 * 1024 + 1)
        headers = Message()
        headers["Content-Type"] = "application/dicom+json"
        return nullcontext(SimpleNamespace(status=200, headers=headers, read=lambda limit: body[:limit]))

    monkeypatch.setattr(archive, "build_opener", lambda *_: SimpleNamespace(open=open_response))
    path = BASE + f"orders/{ris.order}/images/"
    assert api(ris.reader).get(path).status_code == expected_status


def test_archive_denies_other_campus_and_revoked_credentials(ris):
    from radiology.models import Credential

    do(ris.scheduler, "schedule", order=ris.order, revision=1, **ris.booking)
    ImagingOrder.objects.filter(pk=ris.order).update(study_uid="2.25.1")
    path = BASE + f"orders/{ris.order}/images/"
    other_reader = User.objects.create_user(
        username="synthetic-other-campus-reader", role="radiologist", location=ris.s.second,
    )
    assert api(other_reader).get(path).status_code == 404
    assert Credential.objects.filter(staff=ris.reader, active=True).update(active=False) == 1
    assert api(ris.reader).get(path).status_code == 404


def test_archive_denies_expired_session(ris, settings):
    import secrets

    import pyotp
    from django.contrib.sessions.models import Session
    from rest_framework.test import APIClient

    from identity.services import store_factor
    from .test_identity import send

    settings.RIS_ARCHIVES = {}
    do(ris.scheduler, "schedule", order=ris.order, revision=1, **ris.booking)
    ImagingOrder.objects.filter(pk=ris.order).update(study_uid="2.25.1")
    password = secrets.token_urlsafe(24)
    secret = pyotp.random_base32()
    ris.reader.set_password(password)
    ris.reader.save(update_fields=["password"])
    store_factor(ris.reader, secret)
    client = APIClient(enforce_csrf_checks=True)
    login = send(client, "login/", {
        "username": ris.reader.username, "password": password, "otp": pyotp.TOTP(secret).now(),
    })
    assert login.status_code == 200, login.content
    path = BASE + f"orders/{ris.order}/images/"
    assert client.get(path).status_code == 503
    Session.objects.filter(session_key=client.session.session_key).update(
        expire_date=timezone.now() - timedelta(seconds=1),
    )
    assert client.get(path).status_code == 403



def test_staff_absence_and_reporting(ris):
    x=ris
    do(x.admin,"staff-appointment",staff=x.tech.pk,department=x.s.department.pk,supervisor=x.reader.pk,qualifications="Training credential")
    do(x.admin,"staff-absence",staff=x.tech.pk,starts=x.booking["starts"],ends=x.booking["ends"])
    assert post(x.scheduler,"schedule",order=x.order,revision=1,**x.booking).status_code==409
    do(x.admin,"acknowledgement-policy",reference="SYNTHETIC",minutes=25)
    metrics=read(x.admin,"metrics")[0]
    assert metrics["mean_seconds_to_acknowledge"] is None and metrics["overdue_unacknowledged"]==0
