from django.conf import settings
from django.db import models
from django.db.models import Q


class Store(models.Model):
    class Kind(models.TextChoices):
        CENTRAL = "central", "Central pharmacy"
        OUTPATIENT = "outpatient", "Outpatient pharmacy"
        INPATIENT = "inpatient", "Inpatient pharmacy"
        DEPARTMENT = "department", "Department pharmacy"

    campus = models.ForeignKey("care.HospitalLocation", on_delete=models.PROTECT)
    department = models.ForeignKey("care.Department", null=True, blank=True, on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=12, choices=Kind.choices)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["campus", "name"], name="unique_store_name_per_campus"),
            models.UniqueConstraint(fields=["campus"], condition=Q(kind="central"), name="one_central_store_per_campus"),
            models.CheckConstraint(condition=Q(kind="department") | Q(department__isnull=True), name="store_department_kind"),
        ]

    def __str__(self):
        return self.name


class Supplier(models.Model):
    campus = models.ForeignKey("care.HospitalLocation", on_delete=models.PROTECT)
    name = models.CharField(max_length=140)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["campus", "name"], name="supplier_unique_at_campus")]

    def __str__(self):
        return self.name


class Purchase(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "Requested"
        ORDERED = "Ordered"
        RECEIVED = "Received"

    campus = models.ForeignKey("care.HospitalLocation", on_delete=models.PROTECT)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    medicine = models.ForeignKey("care.Medicine", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    request_key = models.UUIDField()
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="+", on_delete=models.PROTECT)
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="+", null=True, on_delete=models.PROTECT)
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="+", null=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REQUESTED)
    lot = models.ForeignKey("care.PharmacyLot", null=True, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    ordered_at = models.DateTimeField(null=True)
    received_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["requester", "request_key"], name="purchase_request_key"),
            models.CheckConstraint(condition=Q(quantity__gt=0), name="purchase_quantity_positive"),
        ]
        indexes = [models.Index(fields=["campus", "status", "-id"])]


class Transfer(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending"
        ACCEPTED = "Accepted"
        CANCELLED = "Cancelled"

    lot = models.ForeignKey("care.PharmacyLot", on_delete=models.PROTECT, related_name="+")
    destination = models.ForeignKey(Store, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    request_key = models.UUIDField()
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="+", on_delete=models.PROTECT)
    # Records the manager who accepted a transfer or the requester-side manager who cancelled it.
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="+", null=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["requester", "request_key"], name="transfer_request_key"),
            models.CheckConstraint(condition=Q(quantity__gt=0), name="transfer_quantity_positive"),
        ]
        indexes = [models.Index(fields=["destination", "status", "-id"])]
