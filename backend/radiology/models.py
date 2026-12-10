import uuid
from django.db import models

P = models.PROTECT
USER = "care.User"
SITE = "care.HospitalLocation"


def accession():
    return uuid.uuid4().hex[:16].upper()


class Procedure(models.Model):
    body_region=models.CharField(max_length=80,blank=True)
    laterality=models.CharField(max_length=24,blank=True)
    duration_minutes=models.PositiveIntegerField(null=True)
    preparation=models.TextField(blank=True)
    campus = models.ForeignKey(SITE,on_delete=P,related_name="+")
    code = models.CharField(max_length=32)
    name = models.CharField(max_length=100)
    modality = models.CharField(max_length=3)
    contrast = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("campus","code")]


class Equipment(models.Model):
    department = models.ForeignKey("care.Department",on_delete=P)
    room = models.CharField(max_length=60)
    name = models.CharField(max_length=80)
    modality = models.CharField(max_length=3)
    available = models.BooleanField(default=True)

    class Meta:
        unique_together = [("department","name")]


class Credential(models.Model):
    staff = models.ForeignKey(USER,on_delete=P,related_name="+")
    campus = models.ForeignKey(SITE,on_delete=P,related_name="+")
    modality = models.CharField(max_length=3)
    expires = models.DateTimeField()
    issuer = models.ForeignKey(USER,on_delete=P,related_name="+")
    active = models.BooleanField(default=True)


class ImagingOrder(models.Model):
    clinical_question=models.TextField(blank=True)
    encounter = models.ForeignKey("ehr.Encounter",on_delete=P)
    procedure = models.ForeignKey(Procedure,on_delete=P)
    requester = models.ForeignKey(USER,on_delete=P,related_name="+")
    indication = models.TextField()
    priority = models.CharField(max_length=16)
    accession = models.CharField(max_length=16,unique=True,default=accession)
    state = models.CharField(max_length=24,default="requested")
    revision = models.PositiveIntegerField(default=1)
    equipment = models.ForeignKey(Equipment,on_delete=P,null=True)
    technologist = models.ForeignKey(USER,on_delete=P,related_name="+",null=True)
    reader = models.ForeignKey(USER,on_delete=P,related_name="+",null=True)
    starts = models.DateTimeField(null=True)
    ends = models.DateTimeField(null=True)
    study_uid = models.CharField(max_length=64,unique=True,null=True)
    created = models.DateTimeField(auto_now_add=True)


class Screening(models.Model):
    order = models.ForeignKey(ImagingOrder,on_delete=P)
    reviewer = models.ForeignKey(USER,on_delete=P,related_name="+")
    policy = models.CharField(max_length=120)
    preparation = models.TextField()
    mri = models.TextField(blank=True)
    contrast = models.TextField(blank=True)
    decision = models.CharField(max_length=16)
    created = models.DateTimeField(auto_now_add=True)


class Report(models.Model):
    technique=models.TextField(blank=True)
    comparison=models.TextField(blank=True)
    limitations=models.TextField(blank=True)
    order = models.ForeignKey(ImagingOrder,on_delete=P)
    version = models.PositiveIntegerField()
    findings = models.TextField()
    impression = models.TextField()
    author = models.ForeignKey(USER,on_delete=P,related_name="+")
    reason = models.CharField(max_length=300,blank=True)
    signed = models.DateTimeField(null=True)
    released = models.DateTimeField(null=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("order","version")]


class Communication(models.Model):
    deadline=models.DateTimeField(null=True)
    policy_reference=models.CharField(max_length=120,blank=True)
    report = models.ForeignKey(Report,on_delete=P)
    sender = models.ForeignKey(USER,on_delete=P,related_name="+")
    recipient = models.ForeignKey(USER,on_delete=P,related_name="+")
    message = models.TextField()
    sent = models.DateTimeField(auto_now_add=True)
    acknowledged = models.DateTimeField(null=True)


class Event(models.Model):
    actor = models.ForeignKey(USER,on_delete=P,related_name="+")
    campus = models.ForeignKey(SITE,on_delete=P,related_name="+")
    order = models.ForeignKey(ImagingOrder,null=True,on_delete=P)
    action = models.CharField(max_length=40)
    key = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    result = models.BigIntegerField()
    revision = models.PositiveIntegerField(null=True)
    note = models.CharField(max_length=300,blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("actor","key")]


class CommunicationStep(models.Model):
    communication = models.ForeignKey(Communication,on_delete=P)
    actor = models.ForeignKey(USER,on_delete=P,related_name="+")
    kind = models.CharField(max_length=20)
    detail = models.CharField(max_length=500)
    created = models.DateTimeField(auto_now_add=True)


class QualityIssue(models.Model):
    order = models.ForeignKey(ImagingOrder,on_delete=P)
    reporter = models.ForeignKey(USER,on_delete=P,related_name="+")
    category = models.CharField(max_length=32)
    description = models.TextField()
    created = models.DateTimeField(auto_now_add=True)


class MaintenanceWindow(models.Model):
    equipment=models.ForeignKey(Equipment,on_delete=P)
    starts=models.DateTimeField()
    ends=models.DateTimeField()
    reason=models.CharField(max_length=300)
    actor=models.ForeignKey(USER,on_delete=P,related_name="+")


class OrderMessage(models.Model):
    order=models.ForeignKey(ImagingOrder,on_delete=P)
    actor=models.ForeignKey(USER,on_delete=P,related_name="+")
    kind=models.CharField(max_length=30)
    text=models.TextField()
    created=models.DateTimeField(auto_now_add=True)


class IssueReview(models.Model):
    issue=models.ForeignKey(QualityIssue,on_delete=P)
    actor=models.ForeignKey(USER,on_delete=P,related_name="+")
    stage=models.CharField(max_length=30)
    detail=models.TextField()
    created=models.DateTimeField(auto_now_add=True)


class ScreeningTemplate(models.Model):
    procedure=models.ForeignKey(Procedure,on_delete=P)
    version=models.PositiveIntegerField()
    policy=models.CharField(max_length=120)
    prompts=models.JSONField()
    author=models.ForeignKey(USER,on_delete=P,related_name="+")

    class Meta:
        constraints=[models.UniqueConstraint(fields=["procedure","version"],name="ris_screening_version")]


class ScreeningAnswers(models.Model):
    screening=models.OneToOneField(Screening,on_delete=P)
    template=models.ForeignKey(ScreeningTemplate,on_delete=P)
    answers=models.JSONField()


class OperationalPolicy(models.Model):
    campus=models.OneToOneField(SITE,on_delete=P,related_name="+")
    reference=models.CharField(max_length=120)
    acknowledge_minutes=models.PositiveIntegerField()
    updated_by=models.ForeignKey(USER,on_delete=P,related_name="+")


class StaffAppointment(models.Model):
    staff=models.OneToOneField(USER,on_delete=P,related_name="+")
    department=models.ForeignKey("care.Department",on_delete=P)
    supervisor=models.ForeignKey(USER,on_delete=P,related_name="+")
    qualifications=models.TextField()


class StaffAbsence(models.Model):
    staff=models.ForeignKey(USER,on_delete=P,related_name="+")
    starts=models.DateTimeField()
    ends=models.DateTimeField()
    actor=models.ForeignKey(USER,on_delete=P,related_name="+")
