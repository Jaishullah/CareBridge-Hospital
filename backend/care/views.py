from datetime import date
from django.db import IntegrityError, connection, transaction
from django.db.models import OuterRef, Q, Subquery
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import filters, mixins, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, SAFE_METHODS
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from . import models as m
from . import serializers as s
from . import services
from .accounts import LoginThrottle


def role(user):
    return user.effective_role if user.is_authenticated else "guest"


def admin_only(request):
    if role(request.user) not in ("admin","system_admin"):
        raise PermissionDenied("Administrator access required.")


def checked_pk(value, field):
    if value is not None and (not str(value).isdecimal() or len(str(value)) > 18 or int(value) < 1):
        raise ValidationError({field: "Enter a positive record ID."})
    return value


def filter_date(raw):
    try:
        return date.fromisoformat(raw)
    except (ValueError, TypeError):
        raise ValidationError({"date":"Use YYYY-MM-DD."})


class Directory(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    ordering_fields = ["id", "name"]
    ordering = ["name","id"]
    campus_scoped = False

    def check_permissions(self, request):
        super().check_permissions(request)
        if request.method not in SAFE_METHODS:
            admin_only(request)
            if not self.campus_scoped and role(request.user) != "system_admin":
                raise PermissionDenied("System administrator access required.")

    def check_scope(self, location):
        user = self.request.user
        if role(user) == "admin" and (not user.location_id or user.location_id != location):
            raise PermissionDenied("Select a record within your campus.")

    @transaction.atomic
    def perform_create(self, serializer):
        self.check_scope(getattr(serializer.validated_data.get("location"),"pk",None))
        obj = self.save_record(serializer)
        services.audit(self.request.user,"directory.create",obj,getattr(obj,"location_id",None))

    @transaction.atomic
    def perform_update(self, serializer):
        obj = get_object_or_404(type(serializer.instance).objects.select_for_update(), pk=serializer.instance.pk)
        serializer.instance = obj
        self.check_scope(getattr(obj,"location_id",None))
        target = serializer.validated_data.get("location")
        if target:
            self.check_scope(target.pk)
        obj = self.save_record(serializer)
        services.audit(self.request.user,"directory.update",obj,getattr(obj,"location_id",None))

    def save_record(self, serializer):
        return serializer.save()

    def perform_destroy(self, instance):
        self.check_scope(getattr(instance,"location_id",None))
        try:
            with transaction.atomic():
                services.audit(self.request.user,"directory.delete",instance,getattr(instance,"location_id",None))
                instance.delete()
        except ProtectedError:
            raise services.Conflict("The record is still in use.")


class DoctorSearch(filters.SearchFilter):
    def filter_queryset(self, request, queryset, view):
        for term in self.get_search_terms(request):
            matches = m.DoctorSpecialty.objects.filter(specialty__name__icontains=term).values("doctor_id")
            queryset = queryset.filter(
                Q(name__icontains=term) | Q(department__name__icontains=term) |
                Q(language__icontains=term) | Q(location__name__icontains=term) | Q(pk__in=matches)
            )
        return queryset


class Doctors(Directory):
    filter_backends = [DoctorSearch, filters.OrderingFilter]
    serializer_class = s.DoctorSerializer
    search_fields = ["name", "department__name", "specialties__name", "language", "location__name"]
    campus_scoped = True
    ordering_fields = ["name", "id", "next_available"]

    def save_record(self, serializer):
        data = serializer.validated_data
        current = serializer.instance
        department_id = data["department"].pk if "department" in data else current.department_id
        location_id = data["location"].pk if "location" in data else current.location_id
        department = get_object_or_404(m.Department.objects.select_for_update(), pk=department_id)
        if department.location_id != location_id:
            raise ValidationError({"department": "Choose a department at the selected campus."})
        return serializer.save()

    def get_queryset(self):
        slots = services.available_slots().filter(doctor=OuterRef("pk")).order_by("start", "id")
        qs = m.Doctor.objects.select_related("department", "location").annotate(
            next_available=Subquery(slots.values("start")[:1]))
        for field in ("department","location"):
            value = self.request.query_params.get(field)
            if value:
                qs = qs.filter(**{field+"_id": checked_pk(value,field)})
        for field in ("language","specialty"):
            value = self.request.query_params.get(field)
            if value:
                qs = qs.filter(**{("specialties__name__icontains" if field == "specialty" else "language__icontains"):value})
        avail = self.request.query_params.get("available")
        if self.request.query_params.get("specialty"):
            qs = qs.distinct()
        if avail in ("true", "false"):
            qs = qs.filter(next_available__isnull=avail == "false")
        return qs


class Departments(Directory):
    queryset = m.Department.objects.select_related("location")
    serializer_class = s.DepartmentSerializer
    search_fields = ["name","group","location__name"]
    campus_scoped = True

    def get_queryset(self):
        rows = super().get_queryset()
        if self.action == "list" and (value := self.request.query_params.get("location")):
            rows = rows.filter(location_id=checked_pk(value, "location"))
        return rows

    def save_record(self, serializer):
        current = serializer.instance
        target = serializer.validated_data.get("location")
        if current and target and target.pk != current.location_id:
            if current.doctors.exists() or current.store_set.exists():
                raise ValidationError({"location": "This department has doctors or pharmacy stores assigned at its current campus."})
        return serializer.save()


class Locations(Directory):
    queryset = m.HospitalLocation.objects.all()
    serializer_class = s.LocationSerializer
    search_fields = ["name","address"]


class Pages(Directory):
    serializer_class = s.ContentSerializer
    queryset = m.Page.objects.all()
    search_fields = ["title","body"]
    ordering = ["title","id"]
    ordering_fields = ["title","updated"]

    def get_queryset(self):
        rows = super().get_queryset()
        if role(self.request.user) != "system_admin":
            rows = rows.filter(published=True)
        slug = self.request.query_params.get("slug")
        return rows.filter(slug=slug) if slug else rows


class Articles(Pages):
    serializer_class = s.ArticleSerializer
    queryset = m.Article.objects.all()


class Slots(mixins.ListModelMixin,mixins.CreateModelMixin,viewsets.GenericViewSet):
    serializer_class = s.SlotSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = services.available_slots().select_related("location","doctor")
        for field in ("doctor","location"):
            if value := self.request.query_params.get(field):
                qs = qs.filter(**{field+"_id":checked_pk(value,field)})
        if value := self.request.query_params.get("date"):
            qs = qs.filter(start__date=filter_date(value))
        # Explicit instants preserve the patient’s local calendar day across time zones and DST.
        for parameter, lookup in (("start_from", "start__gte"), ("start_before", "start__lt")):
            if raw := self.request.query_params.get(parameter):
                try:
                    instant = parse_datetime(raw)
                except ValueError:
                    instant = None
                if instant is None or timezone.is_naive(instant):
                    raise ValidationError({parameter: "Enter an ISO 8601 timestamp with timezone."})
                qs = qs.filter(**{lookup: instant})
        return qs.order_by("start","id")

    def create(self, request, *args, **kwargs):
        if role(request.user) not in ("doctor","admin","system_admin","receptionist"):
            raise PermissionDenied()
        return super().create(request,*args,**kwargs)

    def perform_create(self, serializer):
        data = serializer.validated_data
        with transaction.atomic():
            doctor = m.Doctor.objects.select_for_update().get(pk=data["doctor"].pk)
            location = data["location"]
            user = self.request.user
            if role(user) == "doctor" and doctor.user_id != user.pk:
                raise PermissionDenied()
            if role(user) in ("admin","receptionist") and location.pk != user.location_id:
                raise PermissionDenied()
            if location.pk != doctor.location_id or data["start"] <= timezone.now() or data["end"] <= data["start"]:
                raise ValidationError("Choose the doctor's campus and a future time interval.")
            if m.AppointmentSlot.objects.filter(doctor=doctor,start__lt=data["end"],end__gt=data["start"]).exists():
                raise services.Conflict("This physician already has a slot overlapping the requested interval.")
            obj = serializer.save()
            services.audit(user,"slot.created",obj,obj.location_id)


class Appointments(mixins.ListModelMixin,mixins.RetrieveModelMixin,viewsets.GenericViewSet):
    queryset = m.Appointment.objects.none()
    serializer_class = s.AppointmentSerializer

    def get_queryset(self):
        qs = services.visible_bookings(self.request.user)
        period = self.request.query_params.get("period")
        if period == "upcoming":
            qs = qs.filter(slot__start__gte=timezone.now(), status__in=m.ACTIVE)
        elif period == "past":
            qs = qs.filter(slot__start__lt=timezone.now()).order_by("-slot__start", "-id")
        elif period:
            raise ValidationError({"period": "Choose upcoming or past."})
        if value := self.request.query_params.get("status"):
            qs = qs.filter(status=value)
        if value := self.request.query_params.get("date"):
            qs = qs.filter(slot__start__date=filter_date(value))
        if value := self.request.query_params.get("doctor"):
            qs = qs.filter(slot__doctor_id=checked_pk(value,"doctor"))
        return qs

    @extend_schema(request=s.AppointmentLookup, responses=s.AppointmentSerializer(many=True))
    @action(detail=False, methods=["post"])
    def lookup(self, request):
        if role(request.user) not in ("receptionist", "admin", "system_admin"):
            raise PermissionDenied("Reception or administration access is required.")
        form = s.AppointmentLookup(data=request.data)
        form.is_valid(raise_exception=True)
        term = form.validated_data["term"]
        qs = self.get_queryset().filter(
            Q(patient__username__icontains=term) | Q(patient__first_name__icontains=term) |
            Q(patient__last_name__icontains=term) | Q(phone__icontains=term) |
            Q(reference__iexact=term)
        )
        return self.get_paginated_response(self.get_serializer(self.paginate_queryset(qs), many=True).data)

    @extend_schema(request=s.BookingInput, responses={201:s.AppointmentSerializer})
    def create(self,request):
        form = s.BookingInput(data=request.data)
        form.is_valid(raise_exception=True)
        obj = services.book(request.user,form.validated_data)
        return Response(s.AppointmentSerializer(obj).data,status=201)

    @extend_schema(request=s.TransitionInput, responses=s.AppointmentSerializer)
    @action(detail=True, methods=["post"])
    def change(self,request,pk=None):
        form = s.TransitionInput(data=request.data)
        form.is_valid(raise_exception=True)
        obj = services.change(request.user,pk,form.validated_data)
        return Response(s.AppointmentSerializer(obj).data)


class Notifications(mixins.ListModelMixin,viewsets.GenericViewSet):
    serializer_class = s.NotificationSerializer
    def get_queryset(self):
        return m.Notification.objects.filter(user=self.request.user).order_by("-created","-pk")


@method_decorator(csrf_protect, name="dispatch")
class Inquiries(mixins.CreateModelMixin,viewsets.GenericViewSet):
    serializer_class = s.InquirySerializer
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]
    def perform_create(self,serializer):
        serializer.save(user=self.request.user if self.request.user.is_authenticated else None)


class Settings(APIView):
    serializer_class = s.SettingSerializer
    permission_classes = [AllowAny]
    def get(self,request):
        obj,_ = m.SiteSetting.objects.get_or_create(pk=1)
        return Response(s.SettingSerializer(obj).data)

    def patch(self,request):
        if role(request.user) != "system_admin":
            raise PermissionDenied()
        obj,_ = m.SiteSetting.objects.get_or_create(pk=1)
        form = s.SettingSerializer(obj,data=request.data,partial=True)
        form.is_valid(raise_exception=True)
        form.save()
        services.audit(request.user,"settings.updated",obj)
        return Response(form.data)


class OperationsCounts(serializers.Serializer):
    doctors = serializers.IntegerField()
    departments = serializers.IntegerField()
    patients = serializers.IntegerField()
    appointments = serializers.IntegerField()
    requested = serializers.IntegerField()
    confirmed = serializers.IntegerField()


class Stats(APIView):
    serializer_class = OperationsCounts
    def get(self,request):
        admin_only(request)
        global_admin = role(request.user) == "system_admin"
        site = {} if global_admin else {"location_id":request.user.location_id}
        rows = services.visible_bookings(request.user)
        patients = m.User.objects.filter(role="patient") if global_admin else m.User.objects.filter(appointments__in=rows).distinct()
        return Response({"doctors":m.Doctor.objects.filter(**site).count(),
                         "departments":m.Department.objects.filter(**site).count(),
                         "patients":patients.count(),"appointments":rows.count(),
                         "requested":rows.filter(status="Requested").count(),
                         "confirmed":rows.filter(status="Confirmed").count()})


class Audit(mixins.ListModelMixin,viewsets.GenericViewSet):
    serializer_class = s.AuditSerializer
    def get_queryset(self):
        if role(self.request.user) not in ("auditor", "admin", "system_admin"):
            raise PermissionDenied()
        qs = m.AuditEvent.objects.order_by("-created","-pk")
        campus = self.request.query_params.get("campus")
        if campus is not None:
            campus_id = int(checked_pk(campus, "campus"))
            if role(self.request.user) != "system_admin" and campus_id != self.request.user.location_id:
                raise PermissionDenied("This campus is outside your assigned scope.")
            qs = qs.filter(location_id=campus_id)
        if role(self.request.user) != "system_admin":
            qs = qs.filter(location=self.request.user.location) if self.request.user.location_id else qs.none()
        return qs


class Users(mixins.ListModelMixin,viewsets.GenericViewSet):
    queryset = m.User.objects.none()
    serializer_class = s.UserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["username","first_name","last_name","email"]
    def get_queryset(self):
        admin_only(self.request)
        qs = m.User.objects.select_related("doctor").order_by("username","pk")
        if role(self.request.user) != "system_admin":
            site = self.request.user.location_id
            qs = qs.filter(Q(location_id=site) | Q(role="patient",appointments__slot__location_id=site)).distinct() if site else qs.none()
        target = self.request.query_params.get("role")
        return qs.filter(role=target) if target else qs

    def partial_update(self,request,pk=None):
        if role(request.user) != "system_admin":
            raise PermissionDenied()
        user = self.get_object()
        if user.is_superuser or user.pk == request.user.pk:
            raise PermissionDenied("Use the system administration console for this account.")
        target = request.data.get("role",user.role)
        if target not in set(m.User.ROLES)-{"system_admin"}:
            raise ValidationError("Unknown assignable role.")
        location = request.data.get("location",user.location_id)
        if location is not None and not m.HospitalLocation.objects.filter(pk=checked_pk(location,"location")).exists():
            raise ValidationError("Unknown location.")
        if target in ("auditor","admin","receptionist","pharmacist","pharmacy_tech","pharmacy_manager","nurse","admissions","bed_manager","ward_manager","housekeeping", *m.User.LAB_ROLES) and not location:
            raise ValidationError("Assign a campus.")
        user.role, user.location_id = target, location
        user.save(update_fields=["role","location"])
        services.audit(request.user,"account.scope",user,location)
        return Response(s.UserSerializer(user).data)


class HealthStatus(serializers.Serializer):
    status = serializers.CharField()


class Health(APIView):
    serializer_class = HealthStatus
    permission_classes = [AllowAny]
    def get(self,request):
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return Response({"status":"ok"})
