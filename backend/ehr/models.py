"""Outpatient documentation. Appointments and pharmacy retain their own identities."""

import uuid
from django.db import models


class Encounter(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    appointment = models.OneToOneField("care.Appointment", null=True, on_delete=models.PROTECT)
    slot = models.ForeignKey("care.AppointmentSlot", null=True, on_delete=models.PROTECT)
    patient = models.ForeignKey("care.User", related_name="clinical_encounters", on_delete=models.PROTECT)
    doctor = models.ForeignKey("care.Doctor", on_delete=models.PROTECT)
    campus = models.ForeignKey("care.HospitalLocation", on_delete=models.PROTECT)
    opened_by = models.ForeignKey("care.User", on_delete=models.PROTECT)
    started = models.DateTimeField(auto_now_add=True)
    signed = models.DateTimeField(null=True)
    revision = models.PositiveIntegerField(default=0)


class Entry(models.Model):
    """Append-only chart entries; corrections explicitly reference an earlier entry."""

    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="entries")
    author = models.ForeignKey("care.User", on_delete=models.PROTECT)
    kind = models.CharField(max_length=24)
    fields = models.JSONField()
    corrects = models.OneToOneField("self", on_delete=models.PROTECT, null=True, related_name="correction")
    reason = models.CharField(max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)


class ExportDecision(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="decisions")
    actor = models.ForeignKey("care.User", on_delete=models.PROTECT)
    granted = models.BooleanField()
    recorded = models.DateTimeField(auto_now_add=True)


class ClinicalOrder(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="orders")
    request_key = models.UUIDField()
    kind = models.CharField(max_length=16)
    recipient = models.ForeignKey(
        "care.Doctor", null=True, on_delete=models.PROTECT, related_name="clinical_referrals"
    )
    request = models.CharField(max_length=500)
    priority = models.CharField(max_length=12)
    destination = models.CharField(max_length=160)
    status = models.CharField(max_length=16, default="draft")
    author = models.ForeignKey("care.User", on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["encounter", "request_key"], name="ehr_order_retry")]


class OrderEvent(models.Model):
    order = models.ForeignKey(ClinicalOrder, on_delete=models.PROTECT, related_name="events")
    status = models.CharField(max_length=16)
    actor = models.ForeignKey("care.User", on_delete=models.PROTECT)
    reason = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)


class ClinicalDocument(models.Model):
    """One immutable UTF-8 document revision. Content is served only after authorization."""

    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="documents")
    author = models.ForeignKey("care.User", on_delete=models.PROTECT)
    title = models.CharField(max_length=160)
    body = models.TextField()
    digest = models.CharField(max_length=64)
    patient_visible = models.BooleanField(default=False)
    previous = models.OneToOneField("self", null=True, on_delete=models.PROTECT, related_name="successor")
    reason = models.CharField(max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)


class MedicationReview(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="medication_reviews")
    author = models.ForeignKey("care.User", on_delete=models.PROTECT)
    outcome = models.CharField(max_length=24)
    explanation = models.CharField(max_length=1000)
    reviewed_orders = models.JSONField()
    reported_entries = models.JSONField()
    created = models.DateTimeField(auto_now_add=True)


class NursingAssignment(models.Model):
    encounter = models.ForeignKey(Encounter, on_delete=models.PROTECT, related_name="nursing_assignments")
    nurse = models.ForeignKey("care.User", on_delete=models.PROTECT, related_name="+")
    assigned_by = models.ForeignKey("care.User", on_delete=models.PROTECT, related_name="+")
    created = models.DateTimeField(auto_now_add=True)
    expires = models.DateTimeField()
    revoked = models.DateTimeField(null=True)


class VisitRequest(models.Model):
    patient = models.ForeignKey("care.User", on_delete=models.PROTECT)
    doctor = models.ForeignKey("care.Doctor", on_delete=models.PROTECT)
    campus = models.ForeignKey("care.HospitalLocation", on_delete=models.PROTECT)
    reason = models.CharField(max_length=300)
    request_key = models.UUIDField()
    encounter = models.OneToOneField(Encounter, null=True, on_delete=models.PROTECT)
    status = models.CharField(max_length=12, default="pending")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["patient", "request_key"], name="ehr_visit_request_retry")
        ]


class EntryWithdrawal(models.Model):
    entry = models.OneToOneField(Entry, on_delete=models.PROTECT, related_name="withdrawal")
    actor = models.ForeignKey("care.User", on_delete=models.PROTECT)
    reason = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)
