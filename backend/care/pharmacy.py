from datetime import timedelta
from uuid import UUID

from django.conf import settings
from django.db import connection, transaction
from django.db.models import Exists, F, OuterRef, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import filters, mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from .inventory import increase, receive_lot
from .models import (
    EMAR_TRAINING_MEDICINE_CODE, Appointment, BatchRecall, Medicine, PharmacyEvent,
    PharmacyLot, Prescription, PrescriptionAction,
)

PHARMACY_STAFF = ("pharmacist", "pharmacy_manager", "pharmacy_tech")
MAX_BALANCE = 2_147_483_647


def campus_scope(qs, user, field):
    if user.effective_role == "system_admin":
        return qs
    if user.effective_role in (*PHARMACY_STAFF, "admin") and user.location_id:
        return qs.filter(**{field: user.location_id})
    raise PermissionDenied("Pharmacy staff access is required.")


def require_role(user, *roles):
    if user.effective_role not in roles or not user.location_id:
        raise PermissionDenied("An authorized staff account assigned to this campus is required.")


def lock_request(key):
    # Serialize competing writes even when the new key has no row to lock yet.
    lock_id = int.from_bytes(UUID(str(key)).bytes[:8], "big", signed=True)
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [lock_id])


def validated(form, request):
    value = form(data=request.data)
    value.is_valid(raise_exception=True)
    return value.validated_data


def assigned_store(user, store):
    if store and store.campus_id != user.location_id:
        raise ValidationError("Choose a store in your assigned campus.")
    return store if store and store.kind != "central" else None


class MedicineData(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = ("code", "name", "unit", "strength", "form", "barcode", "reorder_level")


class LotData(serializers.ModelSerializer):
    medicine = serializers.StringRelatedField()
    code = serializers.CharField(source="medicine.code")
    barcode = serializers.CharField(source="medicine.barcode")
    form = serializers.CharField(source="medicine.form")
    strength = serializers.CharField(source="medicine.strength")
    campus = serializers.StringRelatedField(source="location")
    store_name = serializers.CharField(source="store.name", default="Central pharmacy")

    class Meta:
        model = PharmacyLot
        fields = ("id", "medicine", "code", "form", "strength", "barcode", "campus", "store", "store_name", "lot", "expiry", "balance", "held", "recalled")


class RxData(serializers.ModelSerializer):
    medicine = serializers.StringRelatedField()
    code = serializers.CharField(source="medicine.code")
    patient = serializers.CharField(source="patient.username")
    campus = serializers.CharField(source="location.name")
    clinician = serializers.CharField(source="prescriber.username")
    remaining_quantity = serializers.SerializerMethodField()

    def get_remaining_quantity(self, rx) -> int:
        return rx.quantity - rx.dispensed_quantity

    class Meta:
        model = Prescription
        fields = ("id", "medicine", "code", "patient", "campus", "clinician", "quantity", "directions", "dispensed_quantity",
                  "remaining_quantity", "status", "created", "reviewed_at", "review_note", "ed_visit")


class ActionData(serializers.ModelSerializer):
    staff = serializers.CharField(source="actor.username", default="Historical record")

    class Meta:
        model = PrescriptionAction
        fields = ("id", "kind", "quantity", "note", "created", "staff")


class EventData(serializers.ModelSerializer):
    medicine = serializers.CharField(source="lot.medicine.name")
    batch = serializers.CharField(source="lot.lot")
    campus = serializers.CharField(source="lot.location.name")
    staff = serializers.CharField(source="actor.username", default="Demo seed")
    reversed = serializers.BooleanField(read_only=True)
    store_name = serializers.CharField(source="lot.store.name", default="Central pharmacy")

    class Meta:
        model = PharmacyEvent
        fields = ("id", "medicine", "batch", "campus", "store_name", "kind", "delta", "staff", "note", "prescription", "created",
                  "reversed", "reversal_of", "counted", "expected_balance")


# Store is imported only after the ORM is initialized by Django.
from pharmacy_ops.models import Store


class StockInput(serializers.Serializer):
    request_key = serializers.UUIDField()
    code = serializers.SlugRelatedField(slug_field="code", queryset=Medicine.objects.all())
    quantity = serializers.IntegerField(min_value=1, max_value=100000)
    lot = serializers.CharField(max_length=60)
    expiry = serializers.DateField()
    store = serializers.PrimaryKeyRelatedField(queryset=Store.objects.all(), required=False, allow_null=True)


class OrderInput(serializers.Serializer):
    request_key = serializers.UUIDField()
    code = serializers.SlugRelatedField(slug_field="code", queryset=Medicine.objects.all())
    quantity = serializers.IntegerField(min_value=1, max_value=100000)
    appointment = serializers.IntegerField(min_value=1, required=False)
    ed_visit = serializers.UUIDField(required=False)
    directions = serializers.CharField(max_length=500)

    def validate(self, data):
        if ("appointment" in data) == ("ed_visit" in data):
            raise serializers.ValidationError("Select one appointment or active ED visit.")
        return data


class Decision(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["Verify", "Decline", "Dispense"])
    note = serializers.CharField(max_length=300, required=False, allow_blank=True)
    quantity = serializers.IntegerField(min_value=1, max_value=100000, required=False)
    lot = serializers.IntegerField(min_value=1, required=False)
    store = serializers.PrimaryKeyRelatedField(queryset=Store.objects.all(), required=False, allow_null=True)
    barcode = serializers.CharField(max_length=80, required=False)
    request_key = serializers.UUIDField(required=False)


class Note(serializers.Serializer):
    note = serializers.CharField(max_length=300)


class Correction(Note):
    request_key = serializers.UUIDField()


class Reconciliation(Correction):
    expected_balance = serializers.IntegerField(min_value=0, max_value=MAX_BALANCE)
    counted = serializers.IntegerField(min_value=0, max_value=MAX_BALANCE)


class HoldInput(Note):
    held = serializers.BooleanField()


class ListAPI(mixins.ListModelMixin, viewsets.GenericViewSet):
    pass


class Formulary(ListAPI):
    serializer_class = MedicineData
    queryset = Medicine.objects.order_by("code")
    filter_backends = [filters.SearchFilter]
    search_fields = ["code", "name", "form", "strength", "^barcode"]


class Stock(ListAPI):
    serializer_class = LotData
    queryset = PharmacyLot.objects.none()
    filter_backends = [filters.SearchFilter]
    search_fields = ["lot", "medicine__code", "medicine__name", "store__name"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset
        qs = campus_scope(PharmacyLot.objects.select_related("location", "medicine", "store"), self.request.user, "location")
        today = timezone.localdate()
        flag = self.request.query_params.get("filter")
        flags = {
            "expiring": Q(expiry__range=(today, today + timedelta(days=90)), balance__gt=0),
            "held": Q(held=True), "recalled": Q(recalled=True),
            "expired": Q(expiry__lt=today, balance__gt=0),
            "usable": Q(expiry__gte=today, held=False, recalled=False, balance__gt=0),
        }
        if flag in flags:
            qs = qs.filter(flags[flag])
        if code := self.request.query_params.get("code"):
            qs = qs.filter(medicine__code=code)
        return qs.order_by("expiry", "pk")

    @extend_schema(request=StockInput, responses=LotData)
    @action(detail=False, methods=["post"])
    @transaction.atomic
    def receive(self, request):
        require_role(request.user, *PHARMACY_STAFF)
        data = validated(StockInput, request)
        store = assigned_store(request.user, data.get("store"))
        lock_request(data["request_key"])
        prior = PharmacyEvent.objects.select_related("lot").filter(request_key=data["request_key"]).first()
        if prior:
            if (prior.kind, prior.actor_id, prior.delta, prior.lot.medicine_id, prior.lot.lot, prior.lot.expiry, prior.lot.location_id, prior.lot.store_id) != (
                "Received", request.user.pk, data["quantity"], data["code"].pk, data["lot"], data["expiry"], request.user.location_id, getattr(store, "pk", None)):
                raise ValidationError("Receipt reference already used.")
            return Response(LotData(prior.lot).data)
        medicine = Medicine.objects.select_for_update().get(pk=data["code"].pk)
        lot = receive_lot(request.user.location_id, getattr(store, "pk", None),
                          medicine.pk, data["lot"], data["expiry"], data["quantity"])
        PharmacyEvent.objects.create(lot=lot, actor=request.user, delta=data["quantity"], kind="Received", request_key=data["request_key"])
        return Response(LotData(lot).data)

    @extend_schema(request=HoldInput, responses=LotData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def hold(self, request, pk=None):
        require_role(request.user, "pharmacist", "pharmacy_manager")
        data = validated(HoldInput, request)
        lot = get_object_or_404(PharmacyLot.objects.select_for_update(), pk=pk, location_id=request.user.location_id)
        if not data["held"] and lot.recalled:
            raise ValidationError("A recalled batch cannot be released.")
        if lot.held != data["held"]:
            lot.held = data["held"]
            lot.save(update_fields=["held"])
            PharmacyEvent.objects.create(lot=lot, actor=request.user, kind="Held" if lot.held else "Released", note=data["note"])
        return Response(LotData(lot).data)

    @extend_schema(request=Note, responses=LotData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def recall(self, request, pk=None):
        require_role(request.user, "pharmacy_manager")
        note = validated(Note, request)["note"]
        selected = get_object_or_404(PharmacyLot, pk=pk, location_id=request.user.location_id)
        Medicine.objects.select_for_update().get(pk=selected.medicine_id)
        identity = dict(location_id=selected.location_id, medicine_id=selected.medicine_id, lot=selected.lot)
        BatchRecall.objects.get_or_create(**identity, defaults={"actor":request.user,"note":note})
        for lot in PharmacyLot.objects.select_for_update().filter(**identity, recalled=False).order_by("pk"):
            lot.recalled = True
            lot.save(update_fields=["recalled"])
            PharmacyEvent.objects.create(lot=lot, actor=request.user, kind="Recalled", note=note)
        selected.refresh_from_db()
        return Response(LotData(selected).data)

    @extend_schema(request=Reconciliation, responses=LotData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reconcile(self, request, pk=None):
        require_role(request.user, "pharmacy_manager")
        data = validated(Reconciliation, request)
        lock_request(data["request_key"])
        lot = get_object_or_404(PharmacyLot.objects.select_for_update(), pk=pk, location_id=request.user.location_id)
        prior = PharmacyEvent.objects.filter(request_key=data["request_key"]).first()
        if prior:
            if (prior.kind, prior.lot_id, prior.actor_id, prior.expected_balance, prior.counted, prior.note) != (
                "Reconciled", lot.pk, request.user.pk, data["expected_balance"], data["counted"], data["note"]):
                raise ValidationError("Correction reference already used.")
        else:
            if lot.balance != data["expected_balance"]:
                raise ValidationError("Stock changed since the count began. Refresh and recount.")
            delta = data["counted"] - lot.balance
            lot.balance = data["counted"]
            lot.save(update_fields=["balance"])
            PharmacyEvent.objects.create(lot=lot, actor=request.user, kind="Reconciled", delta=delta, **data)
        return Response(LotData(lot).data)


class Ledger(ListAPI):
    serializer_class = EventData
    queryset = PharmacyEvent.objects.none()
    filter_backends = [filters.SearchFilter]
    search_fields = ["lot__lot", "lot__medicine__code", "lot__medicine__name", "kind"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset
        qs = PharmacyEvent.objects.select_related("lot__location", "lot__store", "lot__medicine", "actor").annotate(
            reversed=Exists(PharmacyEvent.objects.filter(reversal_of_id=OuterRef("pk"))))
        return campus_scope(qs, self.request.user, "lot__location").order_by("-id")

    @extend_schema(request=Correction, responses=EventData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reverse(self, request, pk=None):
        require_role(request.user, "pharmacy_manager")
        data = validated(Correction, request)
        lock_request(data["request_key"])
        original = get_object_or_404(PharmacyEvent, pk=pk, lot__location_id=request.user.location_id, kind="Dispensed")
        rx = Prescription.objects.select_for_update().get(pk=original.prescription_id)
        lot = PharmacyLot.objects.select_for_update().get(pk=original.lot_id)
        prior = PharmacyEvent.objects.filter(request_key=data["request_key"]).first()
        if prior:
            if prior.reversal_of_id != original.pk or prior.actor_id != request.user.pk or prior.note != data["note"]:
                raise ValidationError("Reversal reference already used.")
            return Response(self.get_serializer(self.get_queryset().get(pk=prior.pk)).data)
        if PharmacyEvent.objects.filter(reversal_of=original).exists():
            raise ValidationError("This issue has already been reversed.")
        from nursing.models import Administration

        if Administration.objects.filter(supply=original).exists():
            raise ValidationError("Administration is recorded for this issue. Review stock through the correction workflow.")
        qty = -original.delta
        if qty <= 0 or qty > rx.dispensed_quantity:
            raise ValidationError("The stock movement and prescription totals require review.")
        increase(lot, qty)
        lot.held = True
        lot.save(update_fields=["balance","held"])
        reversal = PharmacyEvent.objects.create(lot=lot,prescription=rx,actor=request.user,kind="Reversed",delta=qty,reversal_of=original,**data)
        rx.dispensed_quantity -= qty
        rx.status = "Partial" if rx.dispensed_quantity else "Verified"
        rx.save(update_fields=["status","dispensed_quantity"])
        PrescriptionAction.objects.create(prescription=rx,actor=request.user,kind="Reversed",quantity=qty,note=data["note"],created=timezone.now())
        return Response(self.get_serializer(self.get_queryset().get(pk=reversal.pk)).data)


class Orders(ListAPI):
    serializer_class = RxData
    queryset = Prescription.objects.none()
    filter_backends = [filters.SearchFilter]
    search_fields = ["medicine__name", "medicine__code", "appointment__patient__username", "ed_visit__patient__username"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset
        user = self.request.user
        qs = Prescription.objects.select_related(
            "appointment__patient", "ed_visit__patient", "location", "prescriber", "medicine"
        )
        if user.effective_role == "patient":
            qs = qs.patient_portal(user.pk)
        elif user.effective_role == "doctor":
            qs = qs.filter(prescriber=user)
        elif user.effective_role == "pharmacy_tech":
            raise PermissionDenied("Technicians have inventory access only.")
        else:
            qs = campus_scope(qs, user, "location")
        if status := self.request.query_params.get("status"):
            qs = qs.filter(status=status)
        return qs.order_by("-id")

    @extend_schema(request=OrderInput, responses={201: RxData})
    @transaction.atomic
    def create(self, request):
        if request.user.effective_role != "doctor":
            raise PermissionDenied("Only the treating physician can prescribe.")
        data = validated(OrderInput, request)
        lock_request(data["request_key"])
        appointment_id = data.get("appointment")
        ed_visit_id = data.get("ed_visit")
        if ed_visit_id:
            if not settings.NURSING_EMAR_DEMO or data["code"].code != EMAR_TRAINING_MEDICINE_CODE:
                raise PermissionDenied("ED prescribing is enabled for the fictional training product only.")
            from emergency.models import Visit
            from emergency.services import grants

            visit = get_object_or_404(
                Visit.objects.select_for_update(of=("self",)).select_related("encounter"),
                pk=ed_visit_id,
                unit_id__in=grants(request.user).values("unit_id"),
                encounter__doctor__user=request.user,
                encounter__campus_id=request.user.location_id,
                encounter__patient_id=F("patient_id"),
            )
            location_id = visit.encounter.campus_id
        else:
            appointment = get_object_or_404(
                Appointment.objects.select_for_update(), pk=appointment_id,
                slot__doctor__user=request.user, status__in=["Confirmed", "Completed"],
            )
            location_id = appointment.slot.location_id
        prior = Prescription.objects.filter(request_key=data["request_key"]).first()
        if prior:
            if (
                prior.appointment_id, prior.ed_visit_id, prior.prescriber_id,
                prior.quantity, prior.directions, prior.medicine_id,
            ) != (
                appointment_id, ed_visit_id, request.user.pk, data["quantity"],
                data["directions"], data["code"].pk,
            ):
                raise ValidationError("Prescription reference already used.")
            return Response(RxData(prior).data)
        if ed_visit_id and (visit.departed or visit.encounter.signed):
            raise ValidationError("Prescription requires an active ED encounter.")
        rx = Prescription.objects.create(
            request_key=data["request_key"], location_id=location_id,
            appointment_id=appointment_id, ed_visit_id=ed_visit_id, prescriber=request.user,
            medicine=data["code"], directions=data["directions"], quantity=data["quantity"],
        )
        PrescriptionAction.objects.create(prescription=rx, actor=request.user, kind="Created", created=rx.created)
        return Response(RxData(rx).data, status=201)

    @extend_schema(responses=ActionData(many=True))
    @action(detail=True)
    def history(self, request, pk=None):
        rx = get_object_or_404(self.get_queryset(), pk=pk)
        qs = rx.actions.select_related("actor").order_by("-created","-id")
        return self.get_paginated_response(ActionData(self.paginate_queryset(qs), many=True).data)

    @extend_schema(request=Decision, responses=RxData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def process(self, request, pk=None):
        require_role(request.user, "pharmacist")
        data = validated(Decision, request)
        initial = get_object_or_404(
            Prescription.objects.only("ed_visit_id"), pk=pk, location_id=request.user.location_id
        )
        visit = None
        if initial.ed_visit_id:
            from emergency.models import Visit

            visit = Visit.objects.select_for_update(of=("self",)).select_related(
                "encounter"
            ).get(pk=initial.ed_visit_id)
        rx = Prescription.objects.select_for_update().get(pk=initial.pk)
        key = data.get("request_key")
        decision = data["decision"]
        details = {k:str(getattr(v, "pk", v)) for k,v in data.items() if k != "request_key"}
        if key:
            prior = rx.actions.filter(request_key=key).first()
            if prior:
                if prior.actor_id != request.user.pk or prior.request_details != details:
                    raise ValidationError("Prescription action reference already used.")
                return Response(RxData(rx).data)
        if visit and decision in ("Verify", "Dispense"):
            if not settings.NURSING_EMAR_DEMO or rx.medicine.code != EMAR_TRAINING_MEDICINE_CODE:
                raise PermissionDenied("ED dispensing is enabled for the fictional training product only.")
            if visit.departed or not visit.encounter_id or visit.encounter.signed:
                raise ValidationError("Review the prescription. The ED encounter has ended.")
        qty = 0
        if decision == "Dispense":
            if rx.status not in ("Verified","Partial"):
                raise ValidationError("Only verified prescriptions can be dispensed.")
            remaining = rx.quantity - rx.dispensed_quantity
            qty = data.get("quantity", remaining)
            if qty > remaining:
                raise ValidationError("Requested quantity exceeds the prescription balance.")
            if (qty != remaining or rx.status == "Partial") and not key:
                raise ValidationError("A request key is required for partial dispensing.")
            if "barcode" in data and rx.medicine.barcode != data["barcode"]:
                raise ValidationError("The scanned barcode does not match the prescribed item.")
            lots = PharmacyLot.objects.select_for_update().filter(location_id=rx.location_id,
                medicine_id=rx.medicine_id, expiry__gte=timezone.localdate(), balance__gt=0, held=False, recalled=False)
            if "lot" in data:
                lots = lots.filter(pk=data["lot"])
                if "store" in data:
                    lots = lots.filter(store=assigned_store(request.user,data["store"]))
            else:
                lots = lots.filter(store=assigned_store(request.user,data.get("store")))
            needed = qty
            for lot in lots.order_by("expiry","pk"):
                take = min(needed, lot.balance)
                lot.balance -= take
                lot.save(update_fields=["balance"])
                PharmacyEvent.objects.create(lot=lot, prescription=rx, actor=request.user, kind="Dispensed", delta=-take)
                needed -= take
                if not needed:
                    break
            if needed:
                raise ValidationError("Insufficient usable stock at the selected store. No stock was issued.")
            rx.dispensed_quantity += qty
            rx.status = "Dispensed" if rx.dispensed_quantity == rx.quantity else "Partial"
            event = "Dispensed"
        else:
            if rx.status != "Pending":
                raise ValidationError("This prescription is no longer pending review.")
            if decision == "Decline" and not data.get("note"):
                raise ValidationError("Enter a reason to decline.")
            if data.keys() & {"quantity","lot","store","barcode"}:
                raise ValidationError("Quantity, store, batch and barcode apply to dispensing only.")
            rx.status = event = "Verified" if decision == "Verify" else "Declined"
            rx.reviewer, rx.reviewed_at, rx.review_note = request.user, timezone.now(), data.get("note","")
        rx.save()
        PrescriptionAction.objects.create(prescription=rx, actor=request.user, kind=event, quantity=qty,
            request_key=key, request_details=details, note=data.get("note",""), created=timezone.now())
        return Response(RxData(rx).data)
