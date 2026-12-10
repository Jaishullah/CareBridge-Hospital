from rest_framework import serializers
from .models import (
    Appointment, AppointmentSlot, Article, AuditEvent, ContactInquiry, Department, Doctor,
    HospitalLocation, Notification, Page, SiteSetting, User,
)


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = HospitalLocation
        fields = ["id", "hospital", "name", "address"]


class DepartmentSerializer(serializers.ModelSerializer):
    location_name = serializers.CharField(source="location.name", read_only=True)

    class Meta:
        model = Department
        fields = ["id", "name", "group", "overview", "services", "location", "location_name"]


class DoctorSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    location_name = serializers.CharField(source="location.name", read_only=True)
    available = serializers.SerializerMethodField()
    next_available = serializers.DateTimeField(read_only=True, allow_null=True)

    def get_available(self, doctor) -> bool:
        return getattr(doctor, "next_available", None) is not None

    class Meta:
        model = Doctor
        fields = ["id", "name", "department", "department_name", "location", "location_name",
                  "language", "qualifications", "biography", "available", "next_available"]

    def validate(self, attrs):
        department = attrs.get("department", getattr(self.instance, "department", None))
        location = attrs.get("location", getattr(self.instance, "location", None))
        if department and location and department.location_id != location.pk:
            raise serializers.ValidationError("Choose a department at the selected campus.")
        return attrs


class SlotSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="doctor.name", read_only=True)
    location_name = serializers.CharField(source="location.name", read_only=True)

    class Meta:
        model = AppointmentSlot
        fields = ["id", "doctor", "location", "start", "end", "doctor_name", "location_name"]


class AppointmentSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source="slot.doctor.name")
    doctor = serializers.IntegerField(source="slot.doctor_id")
    location = serializers.IntegerField(source="slot.location_id")
    location_name = serializers.CharField(source="slot.location.name")
    patient_name = serializers.SerializerMethodField()
    start = serializers.DateTimeField(source="slot.start")
    end = serializers.DateTimeField(source="slot.end")

    def get_patient_name(self, obj) -> str:
        return obj.patient.get_full_name() or obj.patient.username

    class Meta:
        model = Appointment
        fields = ["id", "reference", "patient_name", "doctor", "doctor_name", "location", "location_name",
                  "start", "end", "status", "slot", "phone"]


class AppointmentLookup(serializers.Serializer):
    term = serializers.CharField(min_length=3, max_length=100)


class BookingInput(serializers.Serializer):
    request_key = serializers.UUIDField(required=False)
    slot = serializers.IntegerField(min_value=1)
    phone = serializers.CharField(max_length=32, min_length=3)


class TransitionInput(serializers.Serializer):
    status = serializers.ChoiceField(choices=["Confirmed","Cancelled","Completed","No-show"], required=False)
    slot = serializers.IntegerField(min_value=1, required=False)

    def validate(self, attrs):
        if len(attrs) != 1:
            raise serializers.ValidationError("Choose one change at a time.")
        return attrs


class ContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = ["id", "slug", "title", "body", "published", "updated"]


class ArticleSerializer(ContentSerializer):
    class Meta(ContentSerializer.Meta):
        model = Article


class SettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = ["name", "primary_color", "secondary_color", "logo_url", "address", "phone", "email", "booking_cutoff_hours"]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "message", "created"]


class InquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactInquiry
        fields = ["id", "name", "email", "message", "created"]


class AuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditEvent
        fields = ["id", "actor", "location", "action", "object_type", "object_id", "created"]


class UserSerializer(serializers.ModelSerializer):
    role = serializers.ReadOnlyField(source="effective_role")
    doctor = serializers.SerializerMethodField()

    def get_doctor(self, user) -> int | None:
        return getattr(getattr(user, "doctor", None), "pk", None)

    class Meta:
        model = User
        fields = ["id","username","first_name","last_name","email","role","location","doctor"]
