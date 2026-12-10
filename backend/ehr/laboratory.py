"""Pure boundary for a future authenticated LIS client. Never contacts a laboratory."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ReportHeader:
    order_id: UUID
    encounter_id: UUID
    patient_id: int
    campus_id: int
    status: str
    released: bool
    version: int


def visible_report_headers(order, authorized_headers):
    """Run after chart authorization. Reject mismatches and suppress revised/retracted reports."""
    eligible = [
        h
        for h in authorized_headers
        if h.order_id == order.pk
        and h.encounter_id == order.encounter_id
        and h.patient_id == order.encounter.patient_id
        and h.campus_id == order.encounter.campus_id
        and h.version > 0
    ]
    if not eligible:
        return []
    newest = max(h.version for h in eligible)
    candidates = {h for h in eligible if h.version == newest}
    if len(candidates) != 1:
        return []
    header = candidates.pop()
    if header.released and header.status in ("final", "amended"):
        return [{"status": header.status, "version": header.version}]
    return []


def authorized_headers(order, actor):
    """Integration hook. Future adapter must authenticate and apply LIS audience rules."""
    return ()


def order_summaries(visit, patient, actor):
    orders = visit.orders.order_by("-created")
    if patient:
        orders = orders.exclude(status="draft")
    summaries = []
    for order in orders:
        row = {
            key: getattr(order, key)
            for key in ("id", "kind", "request", "priority", "destination", "status")
        }
        if order.kind == "laboratory":
            row["reports"] = visible_report_headers(order, authorized_headers(order, actor))
        summaries.append(row)
    return summaries
