from django.db import IntegrityError
from django.utils.cache import add_never_cache_headers
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import NotFound, ValidationError
from care.pagination import Pagination
from care.services import Conflict
from .queries import READERS,rows,reports
from .workflow import ACTIONS,execute


class Private(APIView):
    def finalize_response(self,*args,**kwargs):
        response=super().finalize_response(*args,**kwargs)
        add_never_cache_headers(response)
        return response


class Workspace(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request):
        role=request.user.effective_role
        actions={name:dict(specs) for name,(roles,specs,_) in ACTIONS.items() if role in roles}
        if "turnover-step" in actions:
            actions["turnover-step"]["step"]=["inspect"] if role=="bed_manager" else ["start","cleaned","exception"]
        if role=="doctor":
            actions["decide-request"]["decision"]=["cancelled"]
        return Response({"resources":[name for name,roles in READERS.items() if role in roles and name!="dashboard"],
                         "actions":actions})


class Records(Private):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self,request,resource):
        if resource not in READERS: raise NotFound()
        if resource in ("dashboard","reports"): return Response(reports(request.user,request.query_params))
        qs=rows(request.user,resource,request.query_params)
        order=request.query_params.get("ordering","-id")
        if order not in ("id","-id") and not (resource in ("beds","availability") and order in ("code","-code")): raise ValidationError("Invalid ordering.")
        paginator=Pagination()
        return paginator.get_paginated_response(paginator.paginate_queryset(qs.order_by(order),request))


def command_schema():
    variants=[]
    for name,(_,fields,_) in ACTIONS.items():
        properties={"request_key":{"type":"string","format":"uuid"}}
        for key,spec in fields.items():
            if spec in ("id","minutes"):
                prop={"type":"integer","minimum":1}
                if spec=="minutes": prop["maximum"]=1440
            elif spec=="bool": prop={"type":"boolean"}
            elif spec in ("uuid","date"): prop={"type":"string","format":spec}
            elif isinstance(spec,list): prop={"type":"string","enum":spec}
            else: prop={"type":"string","maxLength":spec}
            properties[key]=prop
        variants.append({"title":name,"type":"object","properties":properties,"required":list(properties),"additionalProperties":False})
    return {"application/json":{"anyOf":variants,"description":"Select the variant named by the action path segment."}}


class Action(Private):
    @extend_schema(request=command_schema(),responses={200:OpenApiTypes.OBJECT,201:OpenApiTypes.OBJECT},description="Replaying the identical successful request returns its original record ID.")
    def post(self,request,action):
        if action not in ACTIONS: raise NotFound()
        try: pk,created=execute(request.user,action,request.data)
        except IntegrityError as exc:
            raise Conflict("The command conflicts with an existing inpatient record.") from exc
        return Response({"id":pk},status=201 if created else 200)
