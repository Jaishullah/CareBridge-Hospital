"""Read-only nursing/Laboratory contract. No live LIS connector is installed."""
from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol
from uuid import UUID


@dataclass(frozen=True)
class NursingLabContext:
    """Built server-side after checking the current nurse assignment."""
    viewer_id: int
    patient_id: int
    encounter_id: UUID
    ordering_campus_id: int
    placement_id: int


@dataclass(frozen=True)
class ReleasedLabSummary:
    report_id: UUID
    order_id: UUID
    version: int
    patient_id: int
    encounter_id: UUID
    ordering_campus_id: int
    performing_campus_id: int
    released_at: datetime
    test_label: str
    summary: str


class ReleasedReportSource(Protocol):
    def visible_releases(self, context: NursingLabContext) -> tuple[ReleasedLabSummary, ...]:
        """Apply Laboratory viewer/release permissions before returning any rows."""
        ...


@dataclass(frozen=True)
class LabPanel:
    status: Literal["awaiting_integration", "connected"]
    reports: tuple[ReleasedLabSummary, ...]


def released_panel(context: NursingLabContext, source: ReleasedReportSource | None = None) -> LabPanel:
    """Reject a mis-scoped adapter response in its entirety; missing results are never inferred."""
    if source is None:
        return LabPanel("awaiting_integration", ())
    rows = source.visible_releases(context)
    for row in rows:
        if (row.patient_id != context.patient_id or row.encounter_id != context.encounter_id
                or row.ordering_campus_id != context.ordering_campus_id):
            raise ValueError("Laboratory response exceeds the authorized chart scope.")
        if not isinstance(row.released_at, datetime) or row.released_at.utcoffset() is None or row.version < 1:
            raise ValueError("Laboratory release metadata is incomplete.")
    return LabPanel("connected", rows)
