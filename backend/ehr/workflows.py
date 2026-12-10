import hashlib
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from .api import ClinicalAPIView

from .medications import medication_snapshot
from care.services import Conflict, audit
from .inputs import Revision
from .models import ClinicalDocument, ClinicalOrder, MedicationReview, OrderEvent
from .views import validate
from .access import permitted_visits, resolve
from rest_framework.exceptions import NotFound


def scoped_visit(request, pk, *, write=False):
    if write and request.user.effective_role != "doctor":
        raise PermissionDenied()
    _, visit = resolve(request.user, pk, lock=write)
    if visit is None:
        raise NotFound()
    return visit


def check_revision(visit, data):
    if visit.revision != data["revision"]:
        raise Conflict("The encounter changed. Refresh and review before saving.")


def saved(request, visit, action, obj):
    visit.revision += 1
    visit.save(update_fields=["revision"])
    audit(request.user, action, obj, visit.campus_id)
    return Response({"id": obj.pk, "revision": visit.revision}, status=201)


class NewOrder(Revision):
    request_key = serializers.UUIDField()
    kind = serializers.ChoiceField(choices=["laboratory", "imaging", "procedure", "referral"])
    priority = serializers.ChoiceField(choices=["routine", "urgent"])
    destination = serializers.CharField(max_length=160)
    request = serializers.CharField(max_length=500)


class Orders(ClinicalAPIView):
    @extend_schema(request=NewOrder, responses={201: OpenApiTypes.OBJECT, 200: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk):
        visit = scoped_visit(request, pk, write=True)
        data = validate(NewOrder, request.data)
        fields = {key: data[key] for key in ("kind", "priority", "destination", "request")}
        existing = visit.orders.filter(request_key=data["request_key"]).first()
        if existing:
            if any(getattr(existing, k) != v for k, v in fields.items()):
                raise Conflict("Request key was already used with different details.")
            return Response({"id": existing.pk, "revision": visit.revision})
        check_revision(visit, data)
        if visit.signed:
            raise Conflict("New orders require an open encounter.")
        order = ClinicalOrder.objects.create(
            encounter=visit, author=request.user, request_key=data["request_key"], **fields
        )
        OrderEvent.objects.create(order=order, actor=request.user, status="draft", reason="Created")
        return saved(request, visit, "ehr.order.create", order)


class Transition(Revision):
    recipient = serializers.IntegerField(min_value=1, required=False)
    status = serializers.ChoiceField(choices=["requested", "cancelled"])
    reason = serializers.CharField(max_length=300)


class OrderTransition(ClinicalAPIView):
    @extend_schema(request=Transition, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk, order_id):
        visit = scoped_visit(request, pk, write=True)
        data = validate(Transition, request.data)
        check_revision(visit, data)
        order = get_object_or_404(visit.orders, pk=order_id)
        allowed = {"draft": {"requested", "cancelled"}, "requested": {"cancelled"}, "cancelled": set()}
        if data["status"] not in allowed.get(order.status, set()):
            raise Conflict("Invalid order transition.")
        if order.kind == "referral" and data["status"] == "requested":
            from .referrals import candidates

            if "recipient" not in data:
                raise ValidationError("Select the receiving physician.")
            order.recipient = get_object_or_404(candidates(request.user), pk=data["recipient"])
        elif "recipient" in data:
            raise ValidationError("A recipient is permitted only when sending a referral.")
        order.status = data["status"]
        order.save(update_fields=["status", "recipient"])
        OrderEvent.objects.create(
            order=order, actor=request.user, status=order.status, reason=data["reason"]
        )
        return saved(request, visit, "ehr.order.transition", order)


class ReviewInput(Revision):
    snapshot = serializers.RegexField(r"^[0-9a-f]{64}$")
    outcome = serializers.ChoiceField(choices=["reviewed", "discrepancy", "unable to verify"])
    explanation = serializers.CharField(max_length=1000)


class Reconcile(ClinicalAPIView):
    @extend_schema(request=ReviewInput, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk):
        visit = scoped_visit(request, pk, write=True)
        data = validate(ReviewInput, request.data)
        check_revision(visit, data)
        if visit.signed:
            raise Conflict("Reconciliation requires an open encounter.")
        orders, statements, digest = medication_snapshot(
            visit, permitted_visits(request.user, visit.patient_id), request.user
        )
        if digest != data["snapshot"]:
            raise Conflict("Medication history changed. Refresh and review it before saving.")
        review = MedicationReview.objects.create(
            encounter=visit,
            author=request.user,
            outcome=data["outcome"],
            explanation=data["explanation"],
            reviewed_orders=orders,
            reported_entries=statements,
        )
        return saved(request, visit, "ehr.medication.review", review)


class DocumentInput(Revision):
    title = serializers.CharField(max_length=160)
    body = serializers.CharField(max_length=16000, required=False, trim_whitespace=False)
    file = serializers.FileField(required=False, write_only=True)

    def validate(self, attrs):
        upload = attrs.pop("file", None)
        if (upload is None) == ("body" not in attrs):
            raise ValidationError("Supply either document text or a UTF-8 .txt attachment.")
        if upload is not None:
            if (
                upload.size > 16000
                or not upload.name.lower().endswith(".txt")
                or upload.content_type != "text/plain"
            ):
                raise ValidationError("Upload a plain-text .txt file of at most 16000 bytes.")
            try:
                attrs["body"] = self.validate_body(upload.read(16001).decode("utf-8"))
            except UnicodeDecodeError as exc:
                raise ValidationError("A valid UTF-8 text file is required.") from exc
        return attrs

    visibility = serializers.ChoiceField(choices=["clinician", "release with signed visit"])
    previous = serializers.IntegerField(required=False, min_value=1)
    reason = serializers.CharField(required=False, max_length=300)

    def validate_body(self, value):
        if not value.strip() or len(value.encode("utf-8")) > 16000:
            raise ValidationError("Provide 1 to 16000 bytes of plain text.")
        if any(ord(ch) < 32 and ch not in "\n\r\t" for ch in value):
            raise ValidationError("Only plain text is supported.")
        return value


class Documents(ClinicalAPIView):
    @extend_schema(request=DocumentInput, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk):
        visit = scoped_visit(request, pk, write=True)
        data = validate(DocumentInput, request.data)
        check_revision(visit, data)
        previous = None
        if bool(data.get("previous")) != bool(data.get("reason")):
            raise ValidationError("Revisions require a previous document and reason.")
        if data.get("previous"):
            previous = get_object_or_404(visit.documents, pk=data["previous"], successor__isnull=True)
        elif visit.signed:
            raise Conflict("Use a revision for a signed encounter document.")
        doc = ClinicalDocument.objects.create(
            encounter=visit,
            author=request.user,
            title=data["title"],
            body=data["body"],
            digest=hashlib.sha256(data["body"].encode()).hexdigest(),
            previous=previous,
            reason=data.get("reason", ""),
            patient_visible=data["visibility"] == "release with signed visit",
        )
        return saved(request, visit, "ehr.document.create", doc)


class Download(ClinicalAPIView):
    @extend_schema(responses={(200, "text/plain"): OpenApiTypes.STR})
    @transaction.atomic
    def get(self, request, pk, doc_id):
        visit = scoped_visit(request, pk)
        docs = visit.documents.all()
        if request.user.effective_role == "patient":
            docs = docs.filter(patient_visible=True)
        doc = get_object_or_404(docs, pk=doc_id)
        audit(request.user, "ehr.document.download", doc, visit.campus_id)
        response = HttpResponse(doc.body, content_type="text/plain; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="clinical-document-{doc.pk}.txt"'
        response["X-Content-Type-Options"] = "nosniff"
        return response


class WithdrawInput(Revision):
    reason = serializers.CharField(max_length=300)


class WithdrawEntry(ClinicalAPIView):
    @extend_schema(request=WithdrawInput, responses={201: OpenApiTypes.OBJECT})
    @transaction.atomic
    def post(self, request, pk, entry_id):
        from .models import EntryWithdrawal

        visit = scoped_visit(request, pk, write=True)
        data = validate(WithdrawInput, request.data)
        check_revision(visit, data)
        entry = get_object_or_404(
            visit.entries, pk=entry_id, correction__isnull=True, withdrawal__isnull=True
        )
        event = EntryWithdrawal.objects.create(entry=entry, actor=request.user, reason=data["reason"])
        return saved(request, visit, "ehr.entry.withdraw", event)
