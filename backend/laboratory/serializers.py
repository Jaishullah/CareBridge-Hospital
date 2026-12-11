from rest_framework import serializers as s
from .models import LabCriticalEvent, LabReport
from .permissions import ROLE_ACTIONS, eligible, COLLECTOR

class Input(s.Serializer):
    request_key = s.UUIDField()
    def to_internal_value(self, data):
        if not isinstance(data, dict):
            raise s.ValidationError("Expected an object.")
        unexpected = set(data) - self.fields.keys()
        if unexpected:
            raise s.ValidationError({k:"Unexpected field." for k in unexpected})
        return super().to_internal_value(data)


from drf_spectacular.utils import extend_schema_serializer


@extend_schema_serializer(component_name="LaboratoryOrderInput")
class OrderInput(Input):
    appointment = s.IntegerField(min_value=1, required=False)
    patient = s.IntegerField(min_value=1, required=False)
    tests = s.ListField(child=s.IntegerField(min_value=1), max_length=50, default=list)
    panels = s.ListField(child=s.IntegerField(min_value=1), max_length=10, default=list)
    notes = s.CharField(max_length=1000, allow_blank=True, default="")
    campus = s.IntegerField(min_value=1, required=False)

    def validate(self, data):
        if not data["tests"] and not data["panels"]:
            raise s.ValidationError("Choose at least one test or panel.")
        if not ("patient" in data or "appointment" in data):
            raise s.ValidationError("Select a patient or an authorized appointment.")
        return data


class ItemInput(Input):
    def __init__(self, *args, action, **kwargs):
        super().__init__(*args, **kwargs)
        required = {
            "collect": ("patient",), "transfer": ("accession","destination"), "receive": ("accession",),
            "reject": ("accession","reason"), "correction": ("reason",),
            "amend": ("reason",), "attempt": ("note",), "escalate": ("note",), "assign": ("staff",),
        }.get(action, ())
        optional = {"collect":("notes",), "reject":("notes",), "enter":("value","flag","basis","comment")}.get(action, ())
        for name in (*required, *optional):
            kw = {"required": name in required}
            if name == "accession":
                field = s.UUIDField(**kw)
            elif name in ("patient","destination","staff"):
                field = s.IntegerField(min_value=1, **kw)
            elif name == "flag":
                field = s.ChoiceField(choices=["unflagged","critical","outside","normal","indeterminate","unavailable"], **kw)
            elif name == "reason" and action=="reject":
                field = s.ChoiceField(choices=["identification","damaged","volume","container","requirements","other"], **kw)
            else:
                field = s.CharField(max_length=1000 if name=="comment" else 500,allow_blank=name in optional, **kw)
            self.fields[name] = field


def label(user):
    return user.get_full_name() or user.username


class ReportData(s.ModelSerializer):
    released = s.SerializerMethodField()
    def get_released(self, obj) -> bool:
        return obj.released_at is not None

    class Meta:
        model = LabReport
        fields = ("id","reference","version","reviewer","approved_at","released_at","released","snapshot")


class CommunicationData(s.Serializer):
    id = s.IntegerField()
    kind = s.CharField()
    created = s.DateTimeField()
    actor_id = s.IntegerField()
    data = s.DictField()


class CriticalData(s.ModelSerializer):
    acknowledged = s.SerializerMethodField()
    def get_acknowledged(self, obj) -> bool:
        return obj.acknowledged_at is not None

    class Meta:
        model = LabCriticalEvent
        fields = ("id","item","report","recipient","created","acknowledgement_due","acknowledged_at","acknowledged")


class ItemData(s.Serializer):
    id = s.IntegerField()
    order = s.IntegerField()
    test = s.IntegerField()
    patient = s.IntegerField()
    patient_name = s.CharField()
    doctor = s.IntegerField()
    doctor_name = s.CharField()
    campus = s.IntegerField()
    origin = s.IntegerField()
    code = s.CharField()
    name = s.CharField()
    method = s.CharField()
    unit = s.CharField()
    reference_interval = s.CharField()
    status = s.CharField()
    due_at = s.DateTimeField(allow_null=True)
    accession = s.UUIDField(allow_null=True)
    assigned_to = s.IntegerField(allow_null=True)
    requires_specimen = s.BooleanField()
    specimen_type = s.CharField()
    result_type = s.CharField()
    choices = s.ListField(child=s.CharField())
    actions = s.ListField(child=s.CharField())
    specimens = s.ListField(child=s.DictField())
    reports = s.ListField(child=s.DictField())
    result = s.DictField(allow_null=True)
    critical_events = CriticalData(many=True)

    def to_representation(self, item):
        user = self.context["request"].user
        role = user.effective_role
        order = item.order
        row = {k:getattr(item,k) for k in ("id","code","name","method","unit","requires_specimen","specimen_type","result_type","choices","status","reference_interval")}
        row.update(due_at=item.due_at,order=order.pk,test=item.test_id,patient=order.patient_id,patient_name=label(order.patient),
                   doctor=order.doctor_id,doctor_name=label(order.doctor),campus=order.campus_id,origin=order.origin_id,
                   assigned_to=item.assigned_to_id,actions=[a for a in ROLE_ACTIONS if eligible(item,user,a)])
        specimens = list(item.specimens.all())
        current = next((s for s in reversed(specimens) if s.status!="rejected"),None)
        row["accession"] = str(current.accession) if current else None
        row["specimens"] = [dict(id=s.pk, accession=str(s.accession), status=s.status, collected_at=s.collected_at,
                                 received_at=s.received_at, campus=s.campus_id,destination=s.destination_id,
                                 rejection_reason=s.rejection_reason) for s in specimens]
        row["result"] = None
        reports = list(item.reports.all())
        if role==COLLECTOR:
            reports=[]
        elif role=="patient":
            reports=[r for r in reports if r.released_at]
        if role in ("lab_tech","lab_reviewer","lab_supervisor"):
            draft=getattr(item,"draft",None)
            if draft:
                row["result"]={k:getattr(draft,k) for k in ("value","flag","basis","comment","entered_by_id","updated")}
        row["reports"]=[dict(id=r.pk,reference=str(r.reference),version=r.version,released=bool(r.released_at)) for r in reports]
        row["critical_events"]=CriticalData(item.critical_events.all(),many=True).data if role in ("doctor","lab_reviewer","lab_supervisor") else []
        return row


class OrderData(s.Serializer):
    id = s.IntegerField()
    reference = s.UUIDField()
    patient = s.IntegerField()
    patient_name = s.CharField()
    doctor = s.IntegerField()
    doctor_name = s.CharField()
    origin = s.IntegerField()
    campus = s.IntegerField()
    appointment = s.IntegerField(allow_null=True)
    status = s.CharField()
    created = s.DateTimeField()
    can_cancel = s.BooleanField()
    items = ItemData(many=True)

    def to_representation(self, order):
        items=list(order.items.all())
        user=self.context["request"].user
        return dict(id=order.pk,reference=str(order.reference),status=order.status,patient=order.patient_id,
                    patient_name=label(order.patient),doctor=order.doctor_id,doctor_name=label(order.doctor),campus=order.campus_id,
                    origin=order.origin_id,appointment=order.appointment_id,created=order.created,
                    can_cancel=user.pk==order.doctor_id and all(i.status=="ordered" and not list(i.specimens.all()) for i in items),
                    items=ItemData(items,many=True,context=self.context).data)
