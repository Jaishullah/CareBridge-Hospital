from django.db.models import Q
from rest_framework.exceptions import PermissionDenied
from .models import LabOrder, LabOrderItem, LabReport

COLLECTOR = "lab_collector"
TECH = "lab_tech"
REVIEWER = "lab_reviewer"
SUPERVISOR = "lab_supervisor"
LAB = (TECH, REVIEWER, SUPERVISOR)


def require(user, roles):
    if user.effective_role not in roles:
        raise PermissionDenied("This operation is outside your assigned role.")
    if user.effective_role in (*LAB, COLLECTOR) and not user.location_id:
        raise PermissionDenied("A campus assignment is required.")


def visible_orders(user):
    qs = LabOrder.objects.all()
    role = user.effective_role
    if role == "patient":
        return qs.filter(patient=user)
    if role == "doctor":
        return qs.filter(doctor=user)
    if role == COLLECTOR and user.location_id:
        return qs.filter(origin_id=user.location_id)
    if role in LAB and user.location_id:
        return qs.filter(campus_id=user.location_id)
    return qs.none()


def visible_items(user):
    return LabOrderItem.objects.filter(order__in=visible_orders(user))


def visible_reports(user):
    rows = LabReport.objects.filter(item__order__in=visible_orders(user))
    if user.effective_role == "patient":
        return rows.filter(released_at__isnull=False)
    if user.effective_role in ("doctor", *LAB):
        return rows
    return rows.none()


ROLE_ACTIONS = {
    "collect": (COLLECTOR,), "transfer": (COLLECTOR,), "receive": (TECH,), "reject": (TECH,),
    "assign": (SUPERVISOR,), "enter": (TECH,), "submit": (TECH,), "correction": (REVIEWER,),
    "approve": (REVIEWER,), "release": (REVIEWER,), "amend": (REVIEWER,),
}
STATES = {
    "collect": ("ordered",), "transfer": ("collected",), "receive": ("collected","in_transit"),
    "reject": ("collected","in_transit","received"), "assign": ("ordered","collected","in_transit","received","correction"),
    "enter": ("received","draft","correction"), "submit": ("draft",), "correction": ("submitted",),
    "approve": ("submitted",), "release": ("approved",), "amend": ("released",),
}


def eligible(item, user, action):
    if user.effective_role not in ROLE_ACTIONS[action]:
        return False
    if action in ("enter", "submit") and item.assigned_to_id not in (None, user.pk):
        return False
    if action in ("collect","transfer") and not item.requires_specimen:
        return False
    if action in ("receive","reject") and item.status == "collected" and item.order.origin_id != item.order.campus_id:
        return False
    if action == "enter" and not item.requires_specimen and item.status == "ordered":
        return True
    if action == "approve" and getattr(item, "draft", None) and item.draft.entered_by_id == user.pk:
        return False
    return item.status in STATES[action]
