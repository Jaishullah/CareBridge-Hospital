import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


class Hospital(models.Model):
    name = models.CharField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class HospitalLocation(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.PROTECT)
    name = models.CharField(max_length=120, unique=True)
    address = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class User(AbstractUser):
    LAB_ROLES = ("lab_collector", "lab_tech", "lab_reviewer", "lab_supervisor")
    ROLES = ["patient", "doctor", "nurse", "admissions", "bed_manager", "ward_manager", "housekeeping", "receptionist", "pharmacist", "pharmacy_tech", "pharmacy_manager", "auditor", "admin", "system_admin", "radiologist", "rad_tech", "rad_scheduler", *LAB_ROLES]
    role = models.CharField(max_length=16, choices=[(r,r) for r in ROLES], default="patient")
    location = models.ForeignKey(HospitalLocation, null=True, blank=True, on_delete=models.PROTECT)

    @property
    def effective_role(self) -> str:
        return "system_admin" if self.is_superuser else self.role


class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=32, blank=True)


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    group = models.CharField(max_length=100, db_index=True)
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    overview = models.TextField(blank=True)
    services = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Specialty(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Doctor(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100, db_index=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="doctors")
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    specialties = models.ManyToManyField(Specialty, through="DoctorSpecialty", blank=True)
    language = models.CharField(max_length=80, default="English")
    qualifications = models.CharField(max_length=200, blank=True)
    biography = models.TextField(blank=True)

    def __str__(self):
        return self.name


class DoctorSpecialty(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    specialty = models.ForeignKey(Specialty, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["doctor","specialty"], name="doctor_specialty_pair")]


class DoctorAvailability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    weekday = models.PositiveSmallIntegerField()
    start = models.TimeField()
    end = models.TimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(weekday__lte=6) & Q(end__gt=models.F("start")), name="valid_availability"),
            models.UniqueConstraint(fields=["doctor","weekday","start"], name="unique_availability"),
        ]


class AppointmentSlot(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT, related_name="slots")
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    start = models.DateTimeField(db_index=True)
    end = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["doctor","start"], name="unique_doctor_slot"),
            models.CheckConstraint(condition=Q(end__gt=models.F("start")), name="positive_slot_duration"),
        ]


ACTIVE = ["Requested","Confirmed"]
STATUSES = [*ACTIVE,"Cancelled","Completed","No-show"]


class Appointment(models.Model):
    request_key = models.UUIDField(null=True, unique=True, editable=False)
    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    patient = models.ForeignKey(User, on_delete=models.PROTECT, related_name="appointments")
    slot = models.ForeignKey(AppointmentSlot, on_delete=models.PROTECT, related_name="appointments")
    phone = models.CharField(max_length=32)
    status = models.CharField(max_length=16, choices=[(s,s) for s in STATUSES], default="Requested", db_index=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["slot"], condition=Q(status__in=ACTIVE), name="one_active_booking_per_slot"),
        ]


class AppointmentStatusHistory(models.Model):
    appointment = models.ForeignKey(Appointment,on_delete=models.PROTECT,related_name="history")
    actor = models.ForeignKey(User,on_delete=models.PROTECT)
    old_status = models.CharField(max_length=16, blank=True)
    status = models.CharField(max_length=16)
    slot = models.ForeignKey(AppointmentSlot,on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)


class Page(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=140)
    body = models.TextField()
    published = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)


class Article(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=140)
    body = models.TextField()
    published = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.CharField(max_length=240)
    created = models.DateTimeField(auto_now_add=True)


class ContactInquiry(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField(max_length=2000)
    created = models.DateTimeField(auto_now_add=True)


class AuditEvent(models.Model):
    actor = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    location = models.ForeignKey(HospitalLocation, null=True, on_delete=models.PROTECT)
    action = models.CharField(max_length=64)
    object_type = models.CharField(max_length=64)
    object_id = models.CharField(max_length=64)
    created = models.DateTimeField(auto_now_add=True,db_index=True)


class SiteSetting(models.Model):
    name = models.CharField(max_length=100,default="CareBridge Hospital")
    primary_color = models.CharField(max_length=7,default="#134BA1")
    secondary_color = models.CharField(max_length=7,default="#007A77")
    address = models.CharField(max_length=200,default="Demo Medical Campus")
    phone = models.CharField(max_length=32,blank=True)
    email = models.EmailField(default="visitors@example.invalid")
    logo_url = models.URLField(blank=True)
    booking_cutoff_hours = models.PositiveSmallIntegerField(default=24)


class Medicine(models.Model):
    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=140)
    unit = models.CharField(max_length=32)
    form = models.CharField(max_length=64, blank=True)
    strength = models.CharField(max_length=64, blank=True)
    barcode = models.CharField(max_length=80, blank=True)
    reorder_level = models.PositiveIntegerField(default=10)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["barcode"], condition=~Q(barcode=""), name="medicine_barcode_unique")]

    def __str__(self):
        return f"{self.code} · {self.name} ({self.unit})"


class PharmacyLot(models.Model):
    store = models.ForeignKey("pharmacy_ops.Store", null=True, blank=True, on_delete=models.PROTECT)
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT)
    lot = models.CharField(max_length=60)
    expiry = models.DateField(db_index=True)
    balance = models.PositiveIntegerField(default=0)
    held = models.BooleanField(default=False)
    recalled = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["location", "medicine", "lot"], condition=Q(store__isnull=True),
                                    name="central_pharmacy_lot_identity"),
            models.UniqueConstraint(fields=["store", "medicine", "lot"], condition=Q(store__isnull=False),
                                    name="stored_pharmacy_lot_identity"),
        ]


EMAR_TRAINING_MEDICINE_CODE = "TRAIN-EMAR-01"


class PrescriptionQuerySet(models.QuerySet):
    def for_patient(self, patient_id):
        return self.filter(Q(appointment__patient_id=patient_id) | Q(ed_visit__patient_id=patient_id))

    def patient_portal(self, patient_id):
        return self.for_patient(patient_id).filter(
            Q(appointment__isnull=False)
            | Q(ed_visit__temporary=False, ed_visit__encounter__signed__isnull=False)
        )


class Prescription(models.Model):
    objects = PrescriptionQuerySet.as_manager()
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    request_key = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    appointment = models.ForeignKey(Appointment, null=True, blank=True, on_delete=models.PROTECT)
    ed_visit = models.ForeignKey("emergency.Visit", null=True, blank=True, on_delete=models.PROTECT)
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    dispensed_quantity = models.PositiveIntegerField(default=0)
    directions = models.CharField(max_length=500)
    status = models.CharField(max_length=16, default="Pending", db_index=True)
    prescriber = models.ForeignKey(User, on_delete=models.PROTECT, related_name="+")
    reviewer = models.ForeignKey(User, null=True, on_delete=models.PROTECT, related_name="+")
    reviewed_at = models.DateTimeField(null=True)
    review_note = models.CharField(max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)


    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gt=0) & Q(dispensed_quantity__lte=models.F("quantity")), name="rx_quantity_bounds"),
            models.CheckConstraint(
                condition=(
                    Q(appointment__isnull=False, ed_visit__isnull=True)
                    | Q(appointment__isnull=True, ed_visit__isnull=False)
                ),
                name="rx_one_origin",
            ),
        ]

    @property
    def patient(self):
        return self.appointment.patient if self.appointment_id else self.ed_visit.patient


class BatchRecall(models.Model):
    location = models.ForeignKey(HospitalLocation, on_delete=models.PROTECT)
    medicine = models.ForeignKey(Medicine, on_delete=models.PROTECT)
    lot = models.CharField(max_length=60)
    note = models.CharField(max_length=300)
    actor = models.ForeignKey(User, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["location", "medicine", "lot"], name="pharmacy_recall_identity")]


class PrescriptionAction(models.Model):
    prescription = models.ForeignKey(Prescription, on_delete=models.PROTECT, related_name="actions")
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT)
    kind = models.CharField(max_length=16)
    quantity = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=300, blank=True)
    request_key = models.UUIDField(null=True)
    request_details = models.JSONField(default=dict, blank=True)
    created = models.DateTimeField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["prescription", "request_key"], name="rx_action_replay")]


class PharmacyEvent(models.Model):
    reversal_of = models.OneToOneField("self", null=True, on_delete=models.PROTECT, related_name="reversal")
    counted = models.PositiveIntegerField(null=True)
    expected_balance = models.PositiveIntegerField(null=True)
    request_key = models.UUIDField(unique=True, null=True, editable=False)
    lot = models.ForeignKey(PharmacyLot, on_delete=models.PROTECT)
    prescription = models.ForeignKey(Prescription, null=True, on_delete=models.PROTECT)
    actor = models.ForeignKey(User, null=True, on_delete=models.PROTECT)
    kind = models.CharField(max_length=16)
    delta = models.IntegerField(default=0)
    note = models.CharField(max_length=300, blank=True)
    created = models.DateTimeField(auto_now_add=True)
