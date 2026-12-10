"""Boundary for a future server-side QIDO-RS connector. No network client is configured."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class StudyIdentity:
    campus: int
    patient_reference: str
    accession: str
    study_uid: str


class Archive(Protocol):
    def find_study(self, identity: StudyIdentity) -> list[StudyIdentity]: ...


def archive_status(order, archive: Archive | None = None):
    if archive is None:
        return "unconfigured"
    if not order.study_uid:
        return "study_pending"
    expected = StudyIdentity(order.procedure.campus_id,f"CB-{order.encounter.patient_id:08d}",order.accession,order.study_uid)
    try:
        matches = archive.find_study(expected)
    except (TimeoutError, ConnectionError):
        return "unavailable"
    if not matches:
        return "missing"
    return "matched" if matches == [expected] else "identity_review"
