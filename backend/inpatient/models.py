from django.db import models
from django.db.models import Q

P = models.PROTECT


class Ward(models.Model):
    department = models.ForeignKey("care.Department",on_delete=P)
    code = models.CharField(max_length=32)
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=60)
    building = models.CharField(max_length=80)
    floor = models.CharField(max_length=32)
    manager = models.ForeignKey("care.User",on_delete=P,related_name="+")
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["department","code"],name="ipd_ward_code")]


class Room(models.Model):
    ward = models.ForeignKey(Ward,on_delete=P)
    number = models.CharField(max_length=32)
    kind = models.CharField(max_length=60)
    capacity = models.PositiveSmallIntegerField()
    accessible = models.BooleanField(default=False)
    restricted = models.BooleanField(default=False)
    maintenance = models.BooleanField(default=False)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["ward","number"],name="ipd_room_number"),
                       models.CheckConstraint(condition=Q(capacity__gte=1),name="ipd_room_capacity")]


class Bed(models.Model):
    room = models.ForeignKey(Room,on_delete=P)
    code = models.CharField(max_length=40,unique=True)
    kind = models.CharField(max_length=60)
    operational = models.CharField(max_length=20,default="operational")
    hygiene = models.CharField(max_length=20,default="ready")


class Request(models.Model):
    encounter = models.ForeignKey("ehr.Encounter",on_delete=P)
    ward = models.ForeignKey(Ward,on_delete=P)
    reason = models.CharField(max_length=500)
    kind = models.CharField(max_length=80)
    priority = models.CharField(max_length=32)
    requested_date = models.DateField()
    accessible = models.BooleanField(default=False)
    status = models.CharField(max_length=20,default="pending",db_index=True)
    created = models.DateTimeField(auto_now_add=True)


class Reservation(models.Model):
    request = models.ForeignKey(Request,on_delete=P)
    bed = models.ForeignKey(Bed,on_delete=P)
    actor = models.ForeignKey("care.User",on_delete=P)
    expires = models.DateTimeField(db_index=True)
    ended = models.DateTimeField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=[f],condition=Q(ended=None),name="ipd_res_"+f)
                       for f in ("request","bed")]


class Stay(models.Model):
    request = models.OneToOneField(Request,on_delete=P)
    patient = models.ForeignKey("care.User",on_delete=P)
    started = models.DateTimeField(auto_now_add=True)
    departed = models.DateTimeField(null=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["patient"],condition=Q(departed=None),name="ipd_one_stay")]


class Assignment(models.Model):
    stay = models.ForeignKey(Stay,on_delete=P,related_name="placements")
    bed = models.ForeignKey(Bed,on_delete=P)
    started = models.DateTimeField(auto_now_add=True)
    ended = models.DateTimeField(null=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=[f],condition=Q(ended=None),name="ipd_active_"+f) for f in ("stay","bed")]


class Transfer(models.Model):
    source = models.ForeignKey(Assignment,on_delete=P)
    destination = models.ForeignKey(Bed,on_delete=P)
    reason = models.CharField(max_length=500)
    status = models.CharField(max_length=20,default="requested")
    summary = models.CharField(max_length=1500,blank=True)
    concerns = models.CharField(max_length=500,blank=True)
    tasks = models.CharField(max_length=500,blank=True)
    precautions = models.CharField(max_length=500,blank=True)
    sender = models.ForeignKey("care.User",null=True,on_delete=P,related_name="+")
    receiver = models.ForeignKey("care.User",null=True,on_delete=P,related_name="+")
    created = models.DateTimeField(auto_now_add=True)
    completed = models.DateTimeField(null=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["source"],condition=Q(status__in=["requested","accepted"]),name="ipd_one_move")]


class Discharge(models.Model):
    stay = models.OneToOneField(Stay,on_delete=P)
    expected = models.DateField()
    tasks = models.CharField(max_length=500)
    follow_up = models.CharField(max_length=500)
    medication_review = models.CharField(max_length=120)
    transport = models.CharField(max_length=150)
    instructions = models.CharField(max_length=1000)
    disposition = models.CharField(max_length=120,blank=True)
    document = models.ForeignKey("ehr.ClinicalDocument",on_delete=P,null=True)
    clinician = models.ForeignKey("care.User",on_delete=P,null=True)
    authorized = models.DateTimeField(null=True)


class Turnover(models.Model):
    assignment = models.OneToOneField(Assignment,on_delete=P)
    cleaner = models.ForeignKey("care.User",on_delete=P,null=True)
    created = models.DateTimeField(auto_now_add=True)
    finished = models.DateTimeField(null=True)


class Event(models.Model):
    campus = models.ForeignKey("care.HospitalLocation",on_delete=P)
    actor = models.ForeignKey("care.User",on_delete=P)
    action = models.CharField(max_length=32)
    record = models.PositiveBigIntegerField()
    before = models.CharField(max_length=60,blank=True)
    after = models.CharField(max_length=60,blank=True)
    reason = models.CharField(max_length=500,blank=True)
    created = models.DateTimeField(auto_now_add=True)


class Command(models.Model):
    actor = models.ForeignKey("care.User",on_delete=P)
    key = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    record = models.PositiveBigIntegerField()
    class Meta:
        constraints = [models.UniqueConstraint(fields=["actor","key"],name="ipd_request_key")]


class WardDuty(models.Model):
    ward = models.ForeignKey(Ward,on_delete=P)
    nurse = models.ForeignKey("care.User",on_delete=P)
    expires = models.DateTimeField()
    class Meta:
        constraints = [models.UniqueConstraint(fields=["ward","nurse"],name="ipd_ward_duty")]


class StayNurse(models.Model):
    placement = models.ForeignKey(Assignment,on_delete=P)
    ehr_assignment = models.OneToOneField("ehr.NursingAssignment",on_delete=P)
