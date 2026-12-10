from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from . import models as m


@admin.register(m.User)
class CareUserAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ("CareBridge access", {"fields": ("role", "location")}))
    list_display = ("username", "role", "location", "is_active")


@admin.register(m.Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "location")
    search_fields = ("name", "department__name")
    list_filter = ("location",)
    raw_id_fields = ("user",)


@admin.register(m.Appointment, m.AuditEvent, m.AppointmentStatusHistory, m.AppointmentSlot)
class ReadOnlyOperationalRecord(admin.ModelAdmin):
    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False


for model in (m.Hospital, m.HospitalLocation, m.Department, m.Specialty, m.DoctorSpecialty, m.DoctorAvailability,
              m.Medicine, m.Page, m.Article, m.SiteSetting, m.ContactInquiry, m.PatientProfile):
    admin.site.register(model)
admin.site.site_header = "CareBridge administration"

