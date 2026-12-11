from django.conf import settings
from django.db import models
from django.db.models import Q


class LabCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ('name', 'pk')


class LabTest(models.Model):
    campus = models.ForeignKey('care.HospitalLocation', on_delete=models.PROTECT)
    department = models.ForeignKey('care.Department', null=True, blank=True, on_delete=models.PROTECT)
    category = models.ForeignKey(LabCategory, on_delete=models.PROTECT)
    code = models.SlugField(max_length=48)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, max_length=1000)
    requires_specimen = models.BooleanField(default=True)
    specimen_type = models.CharField(max_length=90, blank=True)
    collection_requirements = models.TextField(blank=True, max_length=1000)
    result_type = models.CharField(max_length=16, choices=[(v, v) for v in ('text', 'numeric', 'categorical')], default='text')
    choices = models.JSONField(default=list, blank=True)
    unit = models.CharField(max_length=48, blank=True)
    method = models.CharField(max_length=100, blank=True)
    reference_interval = models.CharField(max_length=150, blank=True)
    interval_source = models.CharField(max_length=200, blank=True)
    turnaround_minutes = models.PositiveIntegerField(default=1440)
    active = models.BooleanField(default=True)
    requires_qc = models.BooleanField(default=True)
    qc_valid_minutes = models.PositiveIntegerField(null=True, blank=True)
    critical_ack_minutes = models.PositiveIntegerField(null=True, blank=True)
    permits_critical = models.BooleanField(default=False)

    class Meta:
        ordering = ('name', 'pk')
        indexes = [models.Index(fields=['campus', 'active', 'category'])]
        constraints = [
            models.UniqueConstraint(fields=['campus', 'code'], name='lab_test_campus_code'),
            models.CheckConstraint(condition=Q(turnaround_minutes__gt=0), name='lab_test_positive_turnaround'),
        ]


class LabPanel(models.Model):
    campus = models.ForeignKey('care.HospitalLocation', on_delete=models.PROTECT)
    name = models.CharField(max_length=150)
    code = models.SlugField(max_length=48)
    active = models.BooleanField(default=True)
    tests = models.ManyToManyField(LabTest, related_name='panels')

    class Meta:
        ordering = ('name', 'pk')
        constraints = [models.UniqueConstraint(fields=['campus', 'code'], name='lab_panel_campus_code')]


class LabEquipment(models.Model):
    campus = models.ForeignKey('care.HospitalLocation', on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    code = models.SlugField(max_length=48)
    maintenance_note = models.CharField(max_length=400, blank=True)
    calibration_status = models.CharField(max_length=12, default='unknown', choices=[(v, v) for v in ('unknown','current','overdue')])

    class Meta:
        ordering = ('name', 'pk')
        constraints = [models.UniqueConstraint(fields=['campus','code'], name='lab_equipment_campus_code')]


class LabQualityControl(models.Model):
    campus = models.ForeignKey('care.HospitalLocation', on_delete=models.PROTECT)
    test = models.ForeignKey(LabTest, on_delete=models.PROTECT, related_name='qc_records')
    equipment = models.ForeignKey(LabEquipment, on_delete=models.PROTECT, null=True, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    status = models.CharField(max_length=8, choices=[(v, v) for v in ('pass', 'hold', 'fail')])
    note = models.CharField(max_length=500)
    corrective_action = models.CharField(max_length=500, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-pk',)
        indexes = [models.Index(fields=['test','-id'])]
