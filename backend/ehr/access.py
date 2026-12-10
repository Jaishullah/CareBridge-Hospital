from uuid import UUID
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied
from care.models import Appointment
from .models import Encounter


def appointment_for(user, pk, lock=False):
    qs = Appointment.objects.select_related("patient", "slot__doctor", "slot__location")
    if lock:
        qs = qs.select_for_update(of=("self",))
    if user.effective_role == "doctor" and user.location_id:
        qs = qs.filter(slot__doctor__user=user, slot__location_id=user.location_id)
    elif user.effective_role == "patient":
        qs = qs.filter(patient=user)
    else:
        raise PermissionDenied()
    return get_object_or_404(qs, pk=pk)


def allowed(user):
    qs = Encounter.objects.select_related("patient", "doctor", "campus")
    if user.effective_role == "patient":
        return qs.filter(patient=user, signed__isnull=False)
    if user.effective_role == "doctor" and user.location_id:
        from emergency.services import grants
        ed = Q(visit__unit_id__in=grants(user).values("unit_id"), visit__departed=None)
        from inpatient.models import Stay
        inpatient = Q(visit__disposition="admission", pk__in=Stay.objects.filter(departed=None).values("request__encounter_id"))
        return qs.filter(Q(opened_by=user, visit__isnull=True) | ed | inpatient, doctor__user=user, campus_id=user.location_id)
    raise PermissionDenied()


def permitted_visits(user, patient_id):
    return allowed(user).filter(patient_id=patient_id)


def resolve(user, pk, lock=False):
    """Return the authorized booking or standalone encounter and its current visit."""
    visits = allowed(user)
    if lock:
        visits = visits.select_for_update(of=("self",))
    if isinstance(pk, UUID):
        current = get_object_or_404(visits, pk=pk, appointment__isnull=True)
        return current, current
    booking = appointment_for(user, pk, lock=lock)
    return booking, visits.filter(appointment=booking).first()
