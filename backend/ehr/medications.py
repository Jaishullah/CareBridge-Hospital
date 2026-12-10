import hashlib
import json
from care.models import Prescription
from .models import Entry


ORDER_FIELDS = (
    "id",
    "medicine_id",
    "medicine__name",
    "directions",
    "quantity",
    "dispensed_quantity",
    "status",
)


def review_digest(rows, reported):
    orders = [{key: row[key] for key in ORDER_FIELDS} for row in sorted(rows, key=lambda row: row["id"])]
    encoded = json.dumps([orders, sorted(reported)], sort_keys=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def medication_snapshot(visit, visits, user):
    prescriptions = Prescription.objects.filter(
        appointment__patient_id=visit.patient_id, prescriber=user, location_id=visit.campus_id
    ).order_by("pk")
    rows = list(prescriptions.values(*ORDER_FIELDS))
    reported = list(
        Entry.objects.filter(
            encounter__in=visits,
            kind="medication_history",
            correction__isnull=True,
            withdrawal__isnull=True,
        )
        .order_by("pk")
        .values_list("pk", flat=True)
    )
    return rows, reported, review_digest(rows, reported)
