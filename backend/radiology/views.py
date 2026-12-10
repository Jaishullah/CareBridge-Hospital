from django.conf import settings
from io import BytesIO
from xml.sax.saxutils import escape

from django.db import IntegrityError
from django.db.models import Count, F, OuterRef, Subquery
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Avg,Q,BooleanField,ExpressionWrapper
from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
from django.utils.cache import add_never_cache_headers
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework.response import Response

from care.models import User, Department
from care.pagination import Pagination
from care.services import audit, Conflict
from ehr.api import ClinicalAPIView
from ehr.models import Encounter
from .models import Procedure, Equipment, Credential, Report, Communication, Event, ImagingOrder
from .workflow import ACTIONS, execute, scoped

RESOURCES={
    "admin":["policies","appointments-staff","absences","metrics","screening-templates","maintenance","procedures","equipment","staff","credentials","departments","analytics"],
    "rad_scheduler":["maintenance","orders","equipment","staff","credentials","procedures"],
    "doctor":["orders","visits","procedures","reports","communications","communication-history"],
    "radiologist":["orders","screenings","reports","communications","quality","issue-reviews","communication-history"],"rad_tech":["orders","screening-templates","screenings","quality"],
    "patient":["reports","appointments"],"auditor":["audit","analytics","metrics"]
}


def visible_reports(u):
    qs=Report.objects.select_related("order__procedure","order__encounter__patient","author")
    if u.effective_role=="patient":
        qs=qs.filter(order__encounter__patient=u,released__isnull=False)
        latest=Report.objects.filter(order_id=OuterRef("order_id"),released__isnull=False).order_by("-version")
        return qs.filter(version=Subquery(latest.values("version")[:1]))
    if u.effective_role=="doctor":
        return qs.filter(order__in=scoped(u),signed__isnull=False)
    if u.effective_role=="radiologist":
        return qs.filter(order__in=scoped(u))
    return qs.none()


def report_rows(qs):
    return qs.values(
        "id","order_id","version","findings","impression","reason","signed","released","author_id","technique","comparison","limitations",
        accession=F("order__accession"),procedure=F("order__procedure__name"))


class Private(ClinicalAPIView):
    def finalize_response(self,*args,**kwargs):
        response=super().finalize_response(*args,**kwargs)
        add_never_cache_headers(response)
        return response


class Workspace(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request):
        role=request.user.effective_role
        if role not in RESOURCES: raise PermissionDenied()
        return Response({"resources":RESOURCES[role],"actions":{n:fields for n,(roles,fields,_) in ACTIONS.items() if role in roles},
                         "pacs":"configured" if str(request.user.location_id) in settings.RIS_ARCHIVES else "unconfigured"})


class Command(Private):
    @extend_schema(request=OpenApiTypes.OBJECT,responses=OpenApiTypes.OBJECT)
    def post(self,request,name):
        try: event,new=execute(request.user,name,request.data)
        except IntegrityError as exc: raise Conflict("Conflicting or duplicate record.") from exc
        return Response({"id":event.result,"revision":event.revision},status=201 if new else 200)


class Records(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,resource):
        u=request.user
        if resource not in RESOURCES.get(u.effective_role,[]) or (not u.location_id and u.effective_role!="patient"):
            raise PermissionDenied()
        site=u.location_id
        orders=scoped(u)
        if resource=="orders":
            if q:=request.query_params.get("accession"): orders=orders.filter(accession=q)
            if state:=request.query_params.get("state"): orders=orders.filter(state=state)
            if modality:=request.query_params.get("modality"): orders=orders.filter(procedure__modality=modality)
            if day:=request.query_params.get("day"):
                try: date=parse_date(day)
                except ValueError: date=None
                if not date: raise ValidationError("Expected ISO calendar date.")
                orders=orders.filter(starts__date=date)
            fields=["id","revision","accession","state","starts","ends","priority","encounter__patient_id","procedure__name","equipment_id"]
            if u.effective_role!="rad_scheduler": fields+=["indication","clinical_question","study_uid"]
            rows=orders.values(*fields)
            if u.effective_role in ("doctor","rad_scheduler"):
                from django.db.models import OuterRef as Ref, Subquery as Query
                from .models import OrderMessage
                rows=rows.annotate(latest_message=Query(OrderMessage.objects.filter(order_id=Ref("pk")).order_by("-pk").values("text")[:1]))
        elif resource=="policies":
            from .models import OperationalPolicy
            rows=OperationalPolicy.objects.filter(campus_id=site).values()
        elif resource=="appointments-staff":
            from .models import StaffAppointment
            rows=StaffAppointment.objects.filter(department__location_id=site).values()
        elif resource=="absences":
            from .models import StaffAbsence
            rows=StaffAbsence.objects.filter(staff__location_id=site).values()
        elif resource=="metrics":
            reports=Report.objects.filter(order__procedure__campus_id=site,signed__isnull=False)
            first=Event.objects.filter(order_id=OuterRef("order_id"),action="complete").order_by("pk").values("created")[:1]
            duration=reports.annotate(elapsed=F("signed")-Subquery(first)).aggregate(mean=Avg("elapsed"))["mean"]
            comm=Communication.objects.filter(report__order__procedure__campus_id=site)
            delay=comm.filter(acknowledged__isnull=False).aggregate(mean=Avg(F("acknowledged")-F("sent")))["mean"]
            audit(u,"ris.read.metrics",u,site)
            return Response({"count":1,"results":[{"as_of":timezone.now(),"signed_versions":reports.count(),
                "mean_seconds_exam_completion_to_signature":duration.total_seconds() if duration is not None else None,
                "mean_seconds_to_acknowledge":delay.total_seconds() if delay is not None else None,
                "overdue_unacknowledged":comm.filter(acknowledged=None,deadline__lt=timezone.now()).count(),
                "reader_workload":list(ImagingOrder.objects.filter(procedure__campus_id=site,state__in=["completed","draft"]).values("reader_id").annotate(exams=Count("pk")))}]})
        elif resource=="screening-templates":
            from .models import ScreeningTemplate
            rows=ScreeningTemplate.objects.filter(procedure__campus_id=site).values()
        elif resource=="maintenance":
            from .models import MaintenanceWindow
            rows=MaintenanceWindow.objects.filter(equipment__department__location_id=site).values()
        elif resource=="issue-reviews":
            from .models import IssueReview
            rows=IssueReview.objects.filter(issue__order__in=orders).values()
        elif resource=="appointments":
            rows=ImagingOrder.objects.filter(encounter__patient=u,starts__isnull=False).values("id","starts","ends","state","accession","procedure__name","procedure__campus__name","procedure__preparation")
        elif resource=="quality":
            from .models import QualityIssue
            rows=QualityIssue.objects.filter(order__in=orders).values()
        elif resource=="communication-history":
            from .models import CommunicationStep
            rows=CommunicationStep.objects.filter(communication__report__order__in=orders).values()
        elif resource=="reports": rows=report_rows(visible_reports(u))
        elif resource=="procedures": rows=Procedure.objects.filter(campus_id=site).values()
        elif resource=="equipment": rows=Equipment.objects.filter(department__location_id=site).values()
        elif resource=="staff":
            staff=User.objects.filter(location_id=site,role__in=["rad_tech","radiologist"],is_active=True)
            if role:=request.query_params.get("role"): staff=staff.filter(role=role)
            rows=staff.values("id","username","role")
        elif resource=="departments": rows=Department.objects.filter(location_id=site).values("id","name")
        elif resource=="credentials": rows=Credential.objects.filter(campus_id=site).values("id","staff_id","modality","expires","active")
        elif resource=="visits":
            from emergency.services import orderable_encounters
            rows=orderable_encounters(u).values("id","patient_id","started")
        elif resource=="communications":
            qs=Communication.objects.filter(report__order__in=orders)
            rows=qs.values("id","report_id","message","sent","deadline","policy_reference","acknowledged","sender_id","recipient_id")
        elif resource=="screenings":
            from .models import Screening
            rows=Screening.objects.filter(order__in=orders).values("id","order_id","reviewer_id","policy","decision","preparation","mri","contrast","screeninganswers__template_id","screeninganswers__answers")
        elif resource=="audit": rows=Event.objects.filter(campus_id=site).values("id","order_id","actor_id","action","revision","created")
        elif resource=="analytics":
            rows=ImagingOrder.objects.filter(procedure__campus_id=site).values("state","procedure__modality").annotate(total=Count("id")).order_by("state","procedure__modality")
        else: raise NotFound()
        audit(u,"ris.read."+resource,u,site)
        pager=Pagination()
        return pager.get_paginated_response(pager.paginate_queryset(rows if resource=="analytics" else rows.order_by("-pk"),request))


class ReportPDF(Private):
    @extend_schema(responses={(200,"application/pdf"):OpenApiTypes.BINARY})
    def get(self,request,pk):
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate,Paragraph
        r=get_object_or_404(visible_reports(request.user),pk=pk,signed__isnull=False)
        out=BytesIO()
        styles=getSampleStyleSheet()
        blocks=[Paragraph("CareBridge Hospital 1.5",styles["Title"]),Paragraph("Synthetic radiology report",styles["Heading2"])]
        for label,value in [("Patient",f"CB-{r.order.encounter.patient_id:08d}"),("Campus",r.order.procedure.campus.name),("Department",r.order.equipment.department.name),("Ordering physician",r.order.requester.username),("Report number",r.pk),("Scheduled examination",r.order.starts),("Accession",r.order.accession),
            ("Procedure",r.order.procedure.name),("Version",r.version),("Signing user",r.author.username),
            ("Finalized",r.signed.isoformat()),("Technique",r.technique),("Comparison",r.comparison),("Limitations",r.limitations),("Findings",r.findings),("Impression",r.impression),("Amendment reason",r.reason)]:
            if value: blocks.extend([Paragraph(label,styles["Heading3"]),Paragraph(escape(str(value)).replace("\n","<br/>"),styles["BodyText"])])
        SimpleDocTemplate(out).build(blocks)
        audit(request.user,"ris.report.export",r,r.order.procedure.campus_id)
        return HttpResponse(out.getvalue(),content_type="application/pdf",headers={"Content-Disposition":"attachment; filename=radiology-report.pdf"})


class ReportFHIR(Private):
    """Limited, read-only R4 DiagnosticReport representation of a visible signed version."""
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,pk):
        r=get_object_or_404(visible_reports(request.user),pk=pk,signed__isnull=False)
        order=r.order
        value={"resourceType":"DiagnosticReport","id":f"ris-{r.pk}",
               "identifier":[{"system":"urn:carebridge:ris:accession","value":order.accession}],
               "status":"amended" if r.reason else "final","code":{"text":order.procedure.name},
               "subject":{"reference":f"Patient/{order.encounter.patient_id}"},
               "encounter":{"reference":f"Encounter/{order.encounter_id}"},
               "issued":r.signed.isoformat(),"conclusion":r.impression,
               "resultsInterpreter":[{"display":r.author.username}]}
        audit(request.user,"ris.report.fhir",r,order.procedure.campus_id)
        return Response(value,content_type="application/fhir+json")
