"""Physical stores, procurement approvals and two-ended inventory transfers."""
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import filters, mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from care.inventory import receive_lot, usable
from care.models import Department, Medicine, PharmacyEvent, PharmacyLot
from .models import Purchase, Store, Supplier, Transfer

STAFF = {"pharmacy_tech", "pharmacist", "pharmacy_manager"}
MANAGERS = {"pharmacy_manager"}


def require_staff(user, roles=STAFF):
    if not user.location_id or user.effective_role not in roles:
        raise PermissionDenied("This operation requires an assigned pharmacy role.")


def check_form(schema, request):
    form = schema(data=request.data)
    form.is_valid(raise_exception=True)
    return form.validated_data


class StoreData(serializers.ModelSerializer):
    campus_name = serializers.CharField(source="campus.name", read_only=True)
    class Meta:
        model = Store
        fields = ("id", "name", "kind", "campus", "campus_name", "department")


class SupplierData(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ("id", "name", "campus")


class PurchaseData(serializers.ModelSerializer):
    medicine = serializers.CharField(source="medicine.name", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    code = serializers.CharField(source="medicine.code", read_only=True)
    class Meta:
        model = Purchase
        fields = ("id", "campus", "supplier", "supplier_name", "medicine", "code", "quantity", "status",
                  "lot", "requester", "approver", "receiver", "created", "ordered_at", "received_at")


class TransferData(serializers.ModelSerializer):
    medicine = serializers.CharField(source="lot.medicine.name", read_only=True)
    batch = serializers.CharField(source="lot.lot", read_only=True)
    source_campus = serializers.IntegerField(source="lot.location_id", read_only=True)
    destination_name = serializers.CharField(source="destination.name", read_only=True)
    destination_campus = serializers.IntegerField(source="destination.campus_id", read_only=True)
    class Meta:
        model = Transfer
        fields = ("id", "lot", "batch", "medicine", "source_campus", "destination", "destination_campus",
                  "destination_name", "quantity", "status", "requester", "receiver", "created", "closed_at")


class NameInput(serializers.Serializer):
    name = serializers.CharField(max_length=140)


class StoreInput(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    kind = serializers.ChoiceField(choices=Store.Kind.choices)
    department = serializers.IntegerField(min_value=1, required=False)


class RequestInput(serializers.Serializer):
    request_key = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=100000)


class PurchaseInput(RequestInput):
    supplier = serializers.IntegerField(min_value=1)
    code = serializers.CharField(max_length=32)


class TransferInput(RequestInput):
    lot = serializers.IntegerField(min_value=1)
    destination = serializers.IntegerField(min_value=1)


class ReceiptInput(serializers.Serializer):
    lot = serializers.CharField(max_length=60)
    expiry = serializers.DateField()


class OperationsList(mixins.ListModelMixin, viewsets.GenericViewSet):
    filter_backends = [filters.SearchFilter]
    campus_field = "campus_id"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return self.queryset.none()
        user = self.request.user
        qs = self.queryset.all()
        if user.effective_role == "system_admin":
            return qs
        require_staff(user, STAFF | {"admin"})
        return self.campus_queryset(qs, user)

    def campus_queryset(self, qs, user):
        return qs.filter(**{self.campus_field: user.location_id})


class Stores(OperationsList):
    queryset = Store.objects.select_related("campus").order_by("campus__name", "name", "id")
    serializer_class = StoreData
    search_fields = ["name", "campus__name"]

    def campus_queryset(self, qs, user):
        if self.request.query_params.get("destinations") in ("true", "1"):
            return qs.filter(campus__hospital_id=user.location.hospital_id)
        return super().campus_queryset(qs, user)

    @extend_schema(request=StoreInput, responses={201: StoreData})
    def create(self, request):
        require_staff(request.user, MANAGERS)
        data = check_form(StoreInput, request)
        campus = request.user.location_id
        department = data.get("department")
        if data["kind"] != Store.Kind.DEPARTMENT and department is not None:
            raise ValidationError("Only a department pharmacy can specify a department.")
        try:
            with transaction.atomic():
                if data["kind"] == Store.Kind.DEPARTMENT:
                    if not Department.objects.select_for_update().filter(location_id=campus, pk=department).exists():
                        raise ValidationError("Select a department at this campus.")
                if data["kind"] == Store.Kind.CENTRAL:
                    store, created = Store.objects.get_or_create(campus_id=campus, kind=Store.Kind.CENTRAL,
                                                                defaults={"name":data["name"]})
                else:
                    store, created = Store.objects.get_or_create(campus_id=campus, name=data["name"],
                                                                defaults={"kind":data["kind"], "department_id":department})
        except IntegrityError as exc:
            raise ValidationError("This store name or central pharmacy is already in use.") from exc
        if (store.name, store.kind, store.department_id) != (data["name"], data["kind"], department):
            raise ValidationError("A different store already uses this identity.")
        return Response(StoreData(store).data, status=201 if created else 200)


class Suppliers(OperationsList):
    queryset = Supplier.objects.order_by("name", "pk")
    serializer_class = SupplierData
    search_fields = ["name"]

    @extend_schema(request=NameInput, responses={201: SupplierData})
    def create(self, request):
        require_staff(request.user, MANAGERS)
        data = check_form(NameInput, request)
        supplier, created = Supplier.objects.get_or_create(campus_id=request.user.location_id, name=data["name"])
        return Response(SupplierData(supplier).data, status=201 if created else 200)


class Purchases(OperationsList):
    queryset = Purchase.objects.select_related("supplier", "medicine").order_by("-id")
    serializer_class = PurchaseData
    search_fields = ["medicine__name", "medicine__code", "supplier__name", "status"]

    def get_queryset(self):
        qs = super().get_queryset()
        if supplier := self.request.query_params.get("supplier"):
            if not supplier.isdecimal() or len(supplier)>18:
                raise ValidationError("Invalid supplier.")
            qs = qs.filter(supplier_id=supplier)
        return qs

    @extend_schema(request=PurchaseInput, responses={201: PurchaseData})
    @transaction.atomic
    def create(self, request):
        require_staff(request.user)
        data = check_form(PurchaseInput, request)
        supplier = get_object_or_404(Supplier, pk=data["supplier"], campus_id=request.user.location_id)
        med = get_object_or_404(Medicine, code=data["code"])
        order, created = Purchase.objects.get_or_create(requester=request.user, request_key=data["request_key"],
            defaults={"campus_id":request.user.location_id,"supplier":supplier,"medicine":med,"quantity":data["quantity"]})
        if (order.supplier_id, order.medicine_id, order.quantity, order.campus_id) != (
                supplier.pk, med.pk, data["quantity"], request.user.location_id):
            raise ValidationError("This request key already identifies a different purchase.")
        return Response(PurchaseData(order).data, status=201 if created else 200)

    @extend_schema(request=None, responses=PurchaseData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        require_staff(request.user, MANAGERS)
        order = get_object_or_404(Purchase.objects.select_for_update(), pk=pk, campus_id=request.user.location_id)
        if order.requester_id == request.user.pk:
            raise PermissionDenied("A second staff member must approve the purchase.")
        if order.status == Purchase.Status.REQUESTED:
            order.status, order.approver, order.ordered_at = Purchase.Status.ORDERED, request.user, timezone.now()
            order.save(update_fields=["status", "approver", "ordered_at"])
        return Response(PurchaseData(order).data)

    @extend_schema(request=ReceiptInput, responses=PurchaseData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def receive(self, request, pk=None):
        require_staff(request.user)
        data = check_form(ReceiptInput, request)
        order = get_object_or_404(Purchase.objects.select_for_update(), pk=pk, campus_id=request.user.location_id)
        if order.status == Purchase.Status.RECEIVED:
            if (order.lot.lot, order.lot.expiry) != (data["lot"], data["expiry"]):
                raise ValidationError("This purchase was received with a different batch.")
            return Response(PurchaseData(order).data)
        if order.status != Purchase.Status.ORDERED:
            raise ValidationError("Approve the purchase before receiving it.")
        Medicine.objects.select_for_update().only("id").get(pk=order.medicine_id)
        lot = receive_lot(order.campus_id, None, order.medicine_id, data["lot"], data["expiry"], order.quantity)
        PharmacyEvent.objects.create(lot=lot, actor=request.user, delta=order.quantity, kind="Purchased",
                                     note=f"Purchase #{order.pk}")
        order.status, order.receiver, order.received_at = Purchase.Status.RECEIVED, request.user, timezone.now()
        order.lot = lot
        order.save(update_fields=["status","lot","receiver","received_at"])
        return Response(PurchaseData(order).data)


class Transfers(OperationsList):
    queryset = Transfer.objects.select_related("lot__medicine", "destination").order_by("-id")
    serializer_class = TransferData
    search_fields = ["lot__lot", "lot__medicine__name", "destination__name", "status"]

    def campus_queryset(self, qs, user):
        return qs.filter(Q(lot__location_id=user.location_id) | Q(destination__campus_id=user.location_id))

    @extend_schema(request=TransferInput, responses={201: TransferData})
    @transaction.atomic
    def create(self, request):
        require_staff(request.user, MANAGERS)
        data = check_form(TransferInput, request)
        lot = get_object_or_404(PharmacyLot, pk=data["lot"], location_id=request.user.location_id)
        dest = get_object_or_404(Store, pk=data["destination"], campus__hospital_id=request.user.location.hospital_id)
        target_store = None if dest.kind == Store.Kind.CENTRAL else dest.pk
        if (lot.location_id, lot.store_id) == (dest.campus_id, target_store):
            raise ValidationError("Source and destination must differ.")
        row, created = Transfer.objects.get_or_create(requester=request.user, request_key=data["request_key"],
            defaults={"lot":lot, "destination":dest, "quantity":data["quantity"]})
        if (row.lot_id,row.destination_id,row.quantity) != (lot.pk,dest.pk,data["quantity"]):
            raise ValidationError("This request key already identifies another transfer.")
        if created:
            usable(lot)
            if lot.balance < row.quantity:
                raise ValidationError("Insufficient stock to request this transfer.")
        return Response(TransferData(row).data, status=201 if created else 200)

    @extend_schema(request=None, responses=TransferData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def accept(self, request, pk=None):
        require_staff(request.user, MANAGERS)
        row = get_object_or_404(Transfer.objects.select_for_update(of=("self",)).select_related("destination"),
                                pk=pk, destination__campus_id=request.user.location_id)
        if row.status == Transfer.Status.ACCEPTED:
            return Response(TransferData(row).data)
        if row.status != Transfer.Status.PENDING:
            raise ValidationError("Only pending transfers can be accepted.")
        Medicine.objects.select_for_update().only("id").get(pk=row.lot.medicine_id)
        source = PharmacyLot.objects.select_for_update().get(pk=row.lot_id)
        usable(source)
        if source.balance < row.quantity:
            raise ValidationError("Stock is no longer available for this transfer.")
        target = receive_lot(row.destination.campus_id,
                             None if row.destination.kind == Store.Kind.CENTRAL else row.destination_id,
                             source.medicine_id, source.lot, source.expiry, row.quantity)
        source.balance -= row.quantity
        source.save(update_fields=["balance"])
        for lot, delta, kind in [(source,-row.quantity,"Transfer out"), (target,row.quantity,"Transfer in")]:
            PharmacyEvent.objects.create(lot=lot, delta=delta, kind=kind, note=f"Transfer #{row.pk}", actor=request.user)
        row.status, row.receiver, row.closed_at = Transfer.Status.ACCEPTED, request.user, timezone.now()
        row.save(update_fields=["status","receiver","closed_at"])
        return Response(TransferData(row).data)

    @extend_schema(request=None, responses=TransferData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def cancel(self, request, pk=None):
        require_staff(request.user, MANAGERS)
        row = get_object_or_404(Transfer.objects.select_for_update(of=("self",)), pk=pk, lot__location_id=request.user.location_id)
        if row.status == Transfer.Status.ACCEPTED:
            raise ValidationError("An accepted transfer cannot be cancelled.")
        if row.status == Transfer.Status.PENDING:
            row.status, row.receiver, row.closed_at = Transfer.Status.CANCELLED, request.user, timezone.now()
            row.save(update_fields=["status","receiver","closed_at"])
        return Response(TransferData(row).data)
