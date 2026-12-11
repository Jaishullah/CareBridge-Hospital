"""Operational laboratory records. All identities refer to existing CareBridge models."""
import uuid
from django.db import models
from django.db.models import Q
from .catalog_models import LabTest, LabPanel, LabQualityControl

P = models.PROTECT


class LabOrder(models.Model):
    encounter = models.ForeignKey("ehr.Encounter",null=True,blank=True,on_delete=P)
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    patient = models.ForeignKey("care.User", on_delete=P, related_name="lab_orders")
    doctor = models.ForeignKey("care.User", on_delete=P, related_name="ordered_lab_tests")
    appointment = models.ForeignKey("care.Appointment", on_delete=P, null=True, blank=True)
    origin = models.ForeignKey("care.HospitalLocation", on_delete=P, related_name="originating_lab_orders")
    campus = models.ForeignKey("care.HospitalLocation", on_delete=P, related_name="performing_lab_orders")
    notes = models.CharField(max_length=1000, blank=True)
    status = models.CharField(max_length=20, default="submitted")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["campus", "status", "-id"]), models.Index(fields=["patient", "-id"])]


class LabOrderItem(models.Model):
    order = models.ForeignKey(LabOrder, on_delete=P, related_name="items")
    test = models.ForeignKey(LabTest, on_delete=P)
    code = models.CharField(max_length=100)
    name = models.CharField(max_length=200)
    method = models.CharField(max_length=200, blank=True)
    unit = models.CharField(max_length=80, blank=True)
    specimen_type = models.CharField(max_length=160, blank=True)
    requires_specimen = models.BooleanField(default=True)
    requires_qc = models.BooleanField(default=True)
    result_type = models.CharField(max_length=24)
    choices = models.JSONField(default=list)
    reference_interval = models.CharField(max_length=300, blank=True)
    status = models.CharField(max_length=24, default="ordered", db_index=True)
    due_at = models.DateTimeField(null=True, db_index=True)
    assigned_to = models.ForeignKey("care.User", on_delete=P, null=True, related_name="+")
    amendment_reason = models.CharField(max_length=500, blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order", "test"], name="lab_order_test_once")]
        indexes = [models.Index(fields=["status", "test", "-id"])]


class LabSpecimen(models.Model):
    item = models.ForeignKey(LabOrderItem, on_delete=P, related_name="specimens")
    accession = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    campus = models.ForeignKey("care.HospitalLocation", on_delete=P, related_name="+")
    destination = models.ForeignKey("care.HospitalLocation", on_delete=P, null=True, related_name="+")
    collected_by = models.ForeignKey("care.User", on_delete=P, related_name="+")
    collected_at = models.DateTimeField(auto_now_add=True)
    received_by = models.ForeignKey("care.User", on_delete=P, null=True, related_name="+")
    received_at = models.DateTimeField(null=True)
    status = models.CharField(max_length=24, default="collected")
    rejection_reason = models.CharField(max_length=80, blank=True)
    notes = models.CharField(max_length=500, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["item"], condition=~Q(status="rejected"), name="lab_one_current_specimen")]


class LabResult(models.Model):
    item = models.OneToOneField(LabOrderItem, on_delete=P, related_name="draft")
    value = models.CharField(max_length=500)
    flag = models.CharField(max_length=24)
    basis = models.CharField(max_length=500, blank=True)
    comment = models.CharField(max_length=1000, blank=True)
    entered_by = models.ForeignKey("care.User", on_delete=P, related_name="+")
    updated = models.DateTimeField(auto_now=True)


class LabReport(models.Model):
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    item = models.ForeignKey(LabOrderItem, on_delete=P, related_name="reports")
    reviewer = models.ForeignKey("care.User", on_delete=P, related_name="+")
    approved_at = models.DateTimeField()
    version = models.PositiveIntegerField()
    snapshot = models.JSONField()
    released_at = models.DateTimeField(null=True)
    released_by = models.ForeignKey("care.User", on_delete=P, null=True, related_name="+")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["item", "version"], name="lab_report_revision")]
        indexes = [models.Index(fields=["released_at", "-id"])]


class LabCriticalEvent(models.Model):
    acknowledgement_due = models.DateTimeField(null=True, db_index=True)
    item = models.ForeignKey(LabOrderItem, on_delete=P, related_name="critical_events")
    report = models.OneToOneField(LabReport, on_delete=P)
    recipient = models.ForeignKey("care.User", on_delete=P, related_name="lab_critical_events")
    created = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True)

    class Meta:
        indexes = [models.Index(fields=["recipient", "acknowledged_at"])]


class LabEvent(models.Model):
    order = models.ForeignKey(LabOrder, on_delete=P, related_name="events")
    item = models.ForeignKey(LabOrderItem, on_delete=P, null=True, related_name="+")
    actor = models.ForeignKey("care.User", on_delete=P)
    kind = models.CharField(max_length=32)
    data = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["order", "created"]), models.Index(fields=["kind", "created"])]


class LabRequest(models.Model):
    actor = models.ForeignKey("care.User", on_delete=P)
    key = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    order = models.ForeignKey(LabOrder, on_delete=P)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["actor", "key"], name="lab_actor_request_key")]


class QualityIncident(models.Model):
    campus = models.ForeignKey("care.HospitalLocation", on_delete=P)
    recorded_by = models.ForeignKey("care.User", on_delete=P, related_name="+")
    description = models.CharField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey("care.User", null=True, on_delete=P, related_name="+")
    reviewed_at = models.DateTimeField(null=True)
    corrective_action = models.CharField(max_length=1000, blank=True)

    class Meta:
        ordering = ["-id"]
        indexes = [models.Index(fields=["campus","reviewed_at","-id"])]


class EquipmentReview(models.Model):
    equipment = models.ForeignKey("laboratory.LabEquipment", on_delete=P)
    actor = models.ForeignKey("care.User", on_delete=P)
    recorded = models.DateTimeField(auto_now_add=True)
    maintenance_note = models.CharField(max_length=400, blank=True)
    calibration_status = models.CharField(max_length=12)

    class Meta:
        ordering = ["-id"]
