"""Publish concrete command contracts from the same registry used for input validation."""
from copy import deepcopy
from .services import ACTIONS


def field_schema(spec):
    if isinstance(spec, list):
        return {"type": "string", "enum": spec}
    if isinstance(spec, int):
        return {"type": "string", "minLength": 1, "maxLength": spec}
    return {"uuid":{"type":"string","format":"uuid"},"id": {"type":"integer","minimum":1}, "number":{"type":"integer","minimum":0,"maximum":1000000},
            "time":{"type":"string","format":"date-time","description":"UTC offset required"},
            "bool":{"type":"boolean"}, "decimal":{"oneOf":[{"type":"number"},{"type":"string","format":"decimal"}]}}[spec]


def command_contracts(result, **kwargs):
    return expand_registry(result, "nursing", ACTIONS)

def expand_registry(result,app,registry):
    path=f"/api/v1/{app}/actions/{{name}}/"
    generic=result["paths"].pop(path,None)
    if generic is None:
        return result
    for name,(roles,fields,_) in registry.items():
        route=deepcopy(generic)
        op=route["post"]
        op.pop("parameters",None)
        op["operationId"]=app+"_"+name.replace("-","_")
        op["description"]="Requires "+", ".join(roles)+". Send a stable request_key UUID on retries."
        props={"request_key":{"type":"string","format":"uuid"}, **{k:field_schema(v) for k,v in fields.items()}}
        op["requestBody"]={"required":True,"content":{"application/json":{"schema":{
            "type":"object","properties":props,"required":list(props),"additionalProperties":False}}}}
        response_fields={"id":{"type":"integer"}}
        if app=="radiology": response_fields["revision"]={"type":"integer","nullable":True}
        if name in ("verify-dose", "verify-ed-dose"):
            response_fields["matched"]={"type":"boolean"}
        payload={"application/json":{"schema":{"type":"object","properties":response_fields,"required":list(response_fields)}}}
        op["responses"]={"200":{"description":"Original result on replay","content":payload},
                         "201":{"description":"Recorded","content":payload},
                         **{str(code):{"description":message} for code,message in [(400,"Invalid input"),(403,"Permission denied"),(404,"Outside scope or missing"),(409,"Conflict")]}}
        result["paths"][path.replace("{name}",name)]=route
    return result
