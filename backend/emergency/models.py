import uuid
from django.db import models
from django.db.models import Q

P = models.PROTECT


class Unit(models.Model):
    demonstration_triage = models.BooleanField(default=False)
    department = models.ForeignKey("care.Department", on_delete=P)
    name = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["department", "name"], name="ed_unit_name")
        ]


class Appointment(models.Model):
    """ED duty grant, provisioned by the institution with explicit privileges and expiry."""

    user = models.ForeignKey("care.User", related_name="ed_grants", on_delete=P)
    unit = models.ForeignKey(Unit, on_delete=P)
    expires = models.DateTimeField()
    triage = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "unit"], name="ed_staff_unit")
        ]


class Space(models.Model):
    cleaner = models.ForeignKey("care.User", related_name="+", on_delete=P, null=True)
    unit = models.ForeignKey(Unit, on_delete=P)
    label = models.CharField(max_length=80)
    status = models.CharField(max_length=16, default="available")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["unit", "label"], name="ed_space_label")
        ]


class Visit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    unit = models.ForeignKey(Unit, on_delete=P)
    patient = models.ForeignKey("care.User", related_name="+", on_delete=P)
    temporary = models.BooleanField(default=False)
    source = models.CharField(max_length=20)
    arrived = models.DateTimeField()
    complaint = models.CharField(max_length=500, blank=True)
    encounter = models.OneToOneField("ehr.Encounter", null=True, on_delete=P)
    nurse = models.ForeignKey("care.User", related_name="+", null=True, on_delete=P)
    nursing_assignment = models.OneToOneField(
        "ehr.NursingAssignment", related_name="+", null=True, on_delete=P
    )
    reassess_at = models.DateTimeField(null=True)
    rank = models.PositiveSmallIntegerField(null=True)
    disposition = models.CharField(max_length=20, blank=True)
    decided = models.DateTimeField(null=True)
    departed = models.DateTimeField(null=True)
    revision = models.PositiveIntegerField(default=1)

    class Meta:
        indexes = [models.Index(fields=["unit", "departed", "rank", "arrived"])]


class Placement(models.Model):
    visit = models.ForeignKey(Visit, on_delete=P)
    space = models.ForeignKey(Space, on_delete=P)
    started = models.DateTimeField(auto_now_add=True)
    ended = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[field],
                condition=Q(ended__isnull=True),
                name="ed_active_" + field,
            )
            for field in ("space", "visit")
        ]


class Event(models.Model):
    actor_role = models.CharField(max_length=24, null=True)
    effective_at = models.DateTimeField(null=True)
    request_key = models.UUIDField(null=True)
    visit = models.ForeignKey(Visit, on_delete=P, related_name="events")
    actor = models.ForeignKey("care.User", related_name="+", on_delete=P)
    action = models.CharField(max_length=32)
    fields = models.JSONField(default=dict)
    recorded = models.DateTimeField(auto_now_add=True)


class Receipt(models.Model):
    actor = models.ForeignKey("care.User", related_name="+", on_delete=P)
    key = models.UUIDField()
    digest = models.CharField(max_length=64)
    response = models.JSONField()
    unit = models.ForeignKey(Unit, on_delete=P)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["actor", "key"], name="ed_actor_retry")
        ]


class IdentityLink(models.Model):
    visit = models.ForeignKey(Visit, on_delete=P)
    revoked_at = models.DateTimeField(null=True)
    verified_patient = models.ForeignKey("care.User", on_delete=P, related_name="+")
    verified_by = models.ForeignKey("care.User", on_delete=P)
    evidence = models.CharField(max_length=500)
    recorded = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["visit"], condition=Q(revoked_at=None), name="ed_verified_link"
            )
        ]


class DischargeReview(models.Model):
    visit = models.ForeignKey(Visit, on_delete=P)
    physician = models.ForeignKey("care.User", on_delete=P, related_name="+")
    summary = models.ForeignKey("ehr.Entry", on_delete=P)
    medication_review = models.ForeignKey("ehr.MedicationReview", on_delete=P)
    owner = models.ForeignKey("care.User", on_delete=P, related_name="+")
    outstanding = models.CharField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)
    closed = models.DateTimeField(null=True)
    closure_note = models.CharField(max_length=1000, blank=True)


class SpaceEvent(models.Model):
    space = models.ForeignKey(Space, on_delete=P)
    actor = models.ForeignKey("care.User", on_delete=P, related_name="+")
    actor_role = models.CharField(max_length=24)
    request_key = models.UUIDField()
    before = models.CharField(max_length=24)
    after = models.CharField(max_length=24)
    reason = models.CharField(max_length=500)
    recorded = models.DateTimeField(auto_now_add=True)
