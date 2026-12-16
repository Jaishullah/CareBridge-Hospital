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
    surge_expires = models.DateTimeField(null=True)
    triage = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "unit"], name="ed_staff_unit")
        ]


class CapacityDeclaration(models.Model):
    unit = models.ForeignKey(Unit, on_delete=P)
    staffed_bays = models.PositiveSmallIntegerField()
    opened_by = models.ForeignKey("care.User", related_name="+", on_delete=P)
    reason = models.CharField(max_length=500)
    opened = models.DateTimeField(auto_now_add=True)
    expires = models.DateTimeField()
    finished = models.DateTimeField(null=True)
    finished_by = models.ForeignKey("care.User", related_name="+", on_delete=P, null=True)
    finish_reason = models.CharField(max_length=500, blank=True)


class SurgeDuty(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=P, related_name="surge_history")
    granted_by = models.ForeignKey("care.User", related_name="+", on_delete=P)
    reason = models.CharField(max_length=500)
    opened = models.DateTimeField(auto_now_add=True)
    expires = models.DateTimeField()
    finished = models.DateTimeField(null=True)
    finished_by = models.ForeignKey("care.User", related_name="+", on_delete=P, null=True)
    finish_reason = models.CharField(max_length=500, blank=True)


class Space(models.Model):
    cleaner = models.ForeignKey("care.User", related_name="+", on_delete=P, null=True)
    unit = models.ForeignKey(Unit, on_delete=P)
    label = models.CharField(max_length=80)
    area = models.CharField(max_length=80, blank=True, default="")
    temporary_capacity = models.ForeignKey(CapacityDeclaration, related_name="bays", on_delete=P, null=True)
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


class CampusTransfer(models.Model):
    source = models.ForeignKey(Visit, related_name="campus_transfers", on_delete=P)
    destination = models.ForeignKey(Unit, on_delete=P)
    receiver = models.ForeignKey("care.User", related_name="+", on_delete=P)
    offered_by = models.ForeignKey("care.User", related_name="+", on_delete=P)
    received_visit = models.OneToOneField(Visit, related_name="incoming_campus_transfer", null=True, on_delete=P)
    decision_at = models.DateTimeField()
    summary = models.CharField(max_length=1000)
    state = models.CharField(max_length=12, default="offered")
    offered_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True)
    closed_at = models.DateTimeField(null=True)
    closure_reason = models.CharField(max_length=500, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["source"], condition=Q(state__in=("offered", "accepted")),
                name="ed_one_active_campus_transfer",
            ),
        ]


class SafeguardingRecord(models.Model):
    visit = models.ForeignKey(Visit, related_name="safeguarding_records", on_delete=P)
    author = models.ForeignKey("care.User", related_name="+", on_delete=P)
    author_role = models.CharField(max_length=24)
    category = models.CharField(max_length=24)
    detail = models.TextField(max_length=1000)
    amends = models.ForeignKey("self", null=True, related_name="addenda", on_delete=P)
    recorded = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["visit", "-id"], name="ed_safeguard_visit_recent")]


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
