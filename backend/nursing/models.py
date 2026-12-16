from django.db import models
from django.db.models import Q, F

P = models.PROTECT

class Profile(models.Model):
    user = models.OneToOneField("care.User", on_delete=P)
    staff_code = models.CharField(max_length=80, unique=True)
    title = models.CharField(max_length=80)
    qualification = models.CharField(max_length=160)
    supervisor = models.ForeignKey("care.User",related_name="+",on_delete=P)
    enabled = models.BooleanField(default=True)

class Credential(models.Model):
    profile = models.ForeignKey(Profile,on_delete=P)
    competency = models.CharField(max_length=32)
    reference = models.CharField(max_length=160)
    expires = models.DateTimeField()
    revoked = models.BooleanField(default=False)
    verifier = models.ForeignKey("care.User",on_delete=P)

class Shift(models.Model):
    nurse = models.ForeignKey("care.User",on_delete=P)
    ward = models.ForeignKey("inpatient.Ward",on_delete=P)
    starts = models.DateTimeField(db_index=True)
    ends = models.DateTimeField()
    category = models.CharField(max_length=32)
    status = models.CharField(max_length=20,default="draft")
    revision = models.PositiveIntegerField(default=1)
    attended = models.DateTimeField(null=True)
    left = models.DateTimeField(null=True)
    class Meta:
        constraints=[models.CheckConstraint(condition=Q(ends__gt=F("starts")),name="nm_shift_interval")]

class Leave(models.Model):
    nurse = models.ForeignKey("care.User",on_delete=P)
    starts = models.DateTimeField()
    ends = models.DateTimeField()
    reason = models.CharField(max_length=200)
    approver = models.ForeignKey("care.User",related_name="+",on_delete=P)

class Duty(models.Model):
    shift = models.ForeignKey(Shift,on_delete=P)
    link = models.OneToOneField("inpatient.StayNurse",on_delete=P)
    function = models.CharField(max_length=24)

class Activity(models.Model):
    """Operational work or documentation draft. Final chart content belongs to ehr.Entry."""
    placement = models.ForeignKey("inpatient.Assignment",on_delete=P)
    nurse = models.ForeignKey("care.User",on_delete=P)
    kind = models.CharField(max_length=32)
    detail = models.TextField()
    due = models.DateTimeField()
    status = models.CharField(max_length=24,default="pending")
    revision = models.PositiveIntegerField(default=1)
    entry = models.ForeignKey("ehr.Entry",null=True,on_delete=P)
    recipient = models.ForeignKey("care.User",null=True,related_name="+",on_delete=P)
    acknowledged = models.DateTimeField(null=True)
    created = models.DateTimeField(auto_now_add=True)

class ActivityEvent(models.Model):
    activity = models.ForeignKey(Activity,on_delete=P)
    actor = models.ForeignKey("care.User",on_delete=P)
    state = models.CharField(max_length=24)
    detail = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

class Order(models.Model):
    prescription = models.OneToOneField("care.Prescription",on_delete=P)
    stay = models.ForeignKey("inpatient.Stay", null=True, on_delete=P)
    ed_visit = models.ForeignKey("emergency.Visit", null=True, on_delete=P)
    amount = models.DecimalField(max_digits=12,decimal_places=4)
    unit = models.CharField(max_length=40)
    route = models.CharField(max_length=80)
    scheduled = models.DateTimeField()
    author = models.ForeignKey("care.User",on_delete=P)
    reviewer = models.ForeignKey("care.User",null=True,on_delete=P,related_name="+")
    state = models.CharField(max_length=24,default="clarified")
    revision = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(stay__isnull=False, ed_visit__isnull=True)
                    | Q(stay__isnull=True, ed_visit__isnull=False)
                ),
                name="nm_order_one_care_context",
            ),
        ]


class Occurrence(models.Model):
    order = models.ForeignKey(Order,on_delete=P)
    version = models.PositiveIntegerField()
    due = models.DateTimeField()
    class Meta:
        constraints=[models.UniqueConstraint(fields=["order","version","due"],name="nm_version_occurrence")]

class Verification(models.Model):
    occurrence = models.ForeignKey(Occurrence,on_delete=P)
    actor = models.ForeignKey("care.User",on_delete=P)
    placement = models.ForeignKey("inpatient.Assignment", null=True, on_delete=P)
    ed_assignment = models.ForeignKey("ehr.NursingAssignment", null=True, on_delete=P)
    version = models.PositiveIntegerField()
    matched = models.BooleanField()
    method = models.CharField(max_length=20)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(placement__isnull=False, ed_assignment__isnull=True)
                    | Q(placement__isnull=True, ed_assignment__isnull=False)
                ),
                name="nm_verify_one_care_context",
            ),
        ]


class EDMedicationChecker(models.Model):
    verification = models.OneToOneField(Verification, on_delete=P)
    nurse = models.ForeignKey("care.User", on_delete=P, related_name="+")
    assigned_by = models.ForeignKey("care.User", on_delete=P, related_name="+")
    created = models.DateTimeField(auto_now_add=True)


class Administration(models.Model):
    occurrence = models.OneToOneField(Occurrence,on_delete=P)
    placement = models.ForeignKey("inpatient.Assignment", null=True, on_delete=P)
    ed_assignment = models.ForeignKey("ehr.NursingAssignment", null=True, on_delete=P)
    actor = models.ForeignKey("care.User",on_delete=P)
    verification = models.ForeignKey(Verification,on_delete=P,null=True)
    version = models.PositiveIntegerField()
    status = models.CharField(max_length=24)
    amount = models.DecimalField(max_digits=12,decimal_places=4,null=True)
    unit = models.CharField(max_length=40)
    route = models.CharField(max_length=80)
    reason = models.CharField(max_length=500)
    supply = models.ForeignKey("care.PharmacyEvent",null=True,on_delete=P)
    occurred = models.DateTimeField()
    recorded = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(placement__isnull=False, ed_assignment__isnull=True)
                    | Q(placement__isnull=True, ed_assignment__isnull=False)
                ),
                name="nm_admin_one_care_context",
            ),
        ]


class Correction(models.Model):
    original = models.ForeignKey(Administration,on_delete=P)
    author = models.ForeignKey("care.User",on_delete=P)
    reason = models.CharField(max_length=500)
    kind = models.CharField(max_length=24)
    reviewer = models.ForeignKey("care.User",null=True,on_delete=P,related_name="+")
    reviewed = models.DateTimeField(null=True)
    created = models.DateTimeField(auto_now_add=True)

class Receipt(models.Model):
    actor = models.ForeignKey("care.User",on_delete=P)
    campus = models.ForeignKey("care.HospitalLocation",on_delete=P)
    key = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    action = models.CharField(max_length=60)
    model = models.CharField(max_length=50)
    record = models.BigIntegerField()
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["actor","key"],name="nm_actor_key")]

class StaffingPolicy(models.Model):
    ward=models.OneToOneField("inpatient.Ward",on_delete=P)
    reference=models.CharField(max_length=160)
    minimum_rest_minutes=models.PositiveIntegerField()
    maximum_shift_minutes=models.PositiveIntegerField()
    required_staff=models.PositiveIntegerField()
    assessment=models.CharField(max_length=500)

class ShiftTemplate(models.Model):
    ward=models.ForeignKey("inpatient.Ward",on_delete=P)
    name=models.CharField(max_length=100)
    zone=models.CharField(max_length=80)
    category=models.CharField(max_length=32)

class AssessmentTemplate(models.Model):
    campus=models.ForeignKey("care.HospitalLocation",on_delete=P)
    name=models.CharField(max_length=80)
    version=models.PositiveIntegerField()
    prompts=models.JSONField()
    policy=models.CharField(max_length=160)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["campus","name","version"],name="nm_template_version")]

class AssessmentRecord(models.Model):
    activity=models.OneToOneField(Activity,on_delete=P)
    template=models.ForeignKey(AssessmentTemplate,on_delete=P)
    answers=models.JSONField()
    observed=models.DateTimeField()
    corrects=models.OneToOneField("self",null=True,on_delete=P)
    reason=models.CharField(max_length=300,blank=True)

class AlertRule(models.Model):
    campus=models.ForeignKey("care.HospitalLocation",on_delete=P)
    measurement=models.CharField(max_length=40)
    source_tag=models.CharField(max_length=80)
    reference=models.CharField(max_length=120)

class ObservationAlert(models.Model):
    rule=models.ForeignKey(AlertRule,on_delete=P)
    observation=models.ForeignKey("ehr.Entry",on_delete=P)
    physician=models.ForeignKey("care.User",on_delete=P)
    status=models.CharField(max_length=20,default="open")
    acknowledged=models.DateTimeField(null=True)

class AlertStep(models.Model):
    alert=models.ForeignKey(ObservationAlert,on_delete=P)
    actor=models.ForeignKey("care.User",on_delete=P)
    action=models.CharField(max_length=32)
    note=models.CharField(max_length=500)
    created=models.DateTimeField(auto_now_add=True)

class OrderRevision(models.Model):
    order = models.ForeignKey(Order, on_delete=P, related_name="history")
    version = models.PositiveIntegerField()
    actor = models.ForeignKey("care.User", on_delete=P)
    state = models.CharField(max_length=24)
    amount = models.DecimalField(max_digits=12, decimal_places=4)
    unit = models.CharField(max_length=40)
    route = models.CharField(max_length=80)
    scheduled = models.DateTimeField()
    reason = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order","version"], name="nm_order_snapshot")]


class IndependentCheck(models.Model):
    verification = models.OneToOneField(Verification, on_delete=P)
    reviewer = models.ForeignKey("care.User", on_delete=P)
    created = models.DateTimeField(auto_now_add=True)


class CourseRevision(models.Model):
    """An immutable finite training schedule, attached to the draft order revision."""
    order = models.ForeignKey(Order, on_delete=P)
    revision = models.PositiveIntegerField()
    count = models.PositiveIntegerField()
    interval_minutes = models.PositiveIntegerField()
    author = models.ForeignKey("care.User", on_delete=P)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order","revision"],name="nm_course_revision")]
