"""Read access to a campus-specific DICOMweb archive through authenticated RIS endpoints."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.exceptions import APIException, NotFound, PermissionDenied
from rest_framework.response import Response

from care.services import audit, Conflict
from .views import Private
from .workflow import scoped


class Unavailable(APIException):
    status_code=503
    default_detail="Archive unavailable or returned an unsupported response."


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def uid(value):
    if len(value)>64 or not re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*))+",value):
        raise Conflict("Invalid DICOM identifier.")
    return value


def tag(record,key):
    values=record.get(key,{}).get("Value",[])
    if len(values)!=1 or not isinstance(values[0],str):
        raise Conflict("Incomplete archive identity.")
    return values[0]


class Archive:
    def __init__(self,order):
        config=settings.RIS_ARCHIVES.get(str(order.procedure.campus_id))
        if not config: raise Unavailable("Campus archive is unconfigured.")
        self.base=config["url"].rstrip("/")
        parsed=urlsplit(self.base)
        if parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname or (
                parsed.scheme!="https" and not (parsed.scheme=="http" and parsed.hostname in ("127.0.0.1","localhost","::1"))):
            raise Unavailable("Invalid campus archive configuration.")
        self.headers={}
        if config.get("authorization"):
            self.headers["Authorization"]=config["authorization"]
        self.order=order
        self.study=uid(order.study_uid or "")

    def fetch(self,path,mime):
        req=Request(self.base+"/"+path,headers={**self.headers,"Accept":mime})
        try:
            with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=5) as response:
                if response.headers.get_content_type()!=mime: raise Unavailable()
                data=response.read(8*1024*1024+1)
                if len(data)>8*1024*1024: raise Unavailable()
        except HTTPError as exc:
            if exc.code==404: raise NotFound("Study or image missing.") from None
            raise Unavailable() from None
        except (URLError,TimeoutError,OSError) as exc:
            raise Unavailable() from exc
        if mime=="image/jpeg":
            if not data.startswith(b"\xff\xd8"): raise Unavailable()
            return data
        try: records=json.loads(data)
        except ValueError: raise Unavailable() from None
        if not isinstance(records,list) or not all(isinstance(r,dict) for r in records): raise Unavailable()
        return records

    def reconcile(self):
        rows=self.fetch("studies?"+urlencode({"StudyInstanceUID":self.study,"limit":2}),"application/dicom+json")
        if not rows: raise NotFound("Study missing from this campus archive.")
        if len(rows)!=1 or (tag(rows[0],"0020000D"),tag(rows[0],"00100020"),tag(rows[0],"00080050"))!=(
                self.study,f"CB-{self.order.encounter.patient_id:08d}",self.order.accession):
            raise Conflict("Archive identity requires review.")

    def instances(self):
        self.reconcile()
        rows=self.fetch(f"studies/{self.study}/instances?limit=201","application/dicom+json")
        return [{"series":uid(tag(row,"0020000E")),"instance":uid(tag(row,"00080018"))} for row in rows[:200]],len(rows)>200


class Images(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,pk,series=None,instance=None):
        u=request.user
        if u.effective_role not in ("radiologist","rad_tech"): raise PermissionDenied()
        order=get_object_or_404(scoped(u),pk=pk,study_uid__isnull=False)
        audit(u,"ris.image.request",order,u.location_id)
        archive=Archive(order)
        rows,truncated=archive.instances()
        if series is None:
            return Response({"study":archive.study,"instances":rows,"truncated":truncated})
        if {"series":series,"instance":instance} not in rows: raise NotFound()
        data=archive.fetch(f"studies/{archive.study}/series/{series}/instances/{instance}/rendered","image/jpeg")
        return HttpResponse(data,content_type="image/jpeg")


class Preview(Images):
    @extend_schema(operation_id="radiology_instance_preview",responses={(200,"image/jpeg"):OpenApiTypes.BINARY})
    def get(self,request,pk,series,instance):
        return super().get(request,pk,series,instance)
