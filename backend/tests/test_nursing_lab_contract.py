from dataclasses import replace
from datetime import datetime, timezone
from uuid import UUID

import pytest

from nursing.lab_contract import NursingLabContext, ReleasedLabSummary, released_panel


@pytest.fixture
def training_lab():
    encounter = UUID(int=100)
    scope = NursingLabContext(3, 9, encounter, 1, 23)
    report = ReleasedLabSummary(
        UUID(int=112), UUID(int=113), 2, 9, encounter, 1, 2,
        datetime(2026, 1, 1, tzinfo=timezone.utc), "Synthetic training item", "Fixture only",
    )
    return scope, report


class TrainingSource:
    def __init__(self, rows):
        self.rows = rows

    def visible_releases(self, context):
        return self.rows if context.viewer_id == 3 else ()


def test_missing_connector_explicit(training_lab):
    scope, _ = training_lab
    panel = released_panel(scope)
    assert panel.status == "awaiting_integration" and panel.reports == ()


def test_released_amendment_stays_attributed_to_source(training_lab):
    scope, report = training_lab
    source = TrainingSource((report,))
    assert released_panel(scope, source).reports == (report,)
    assert released_panel(replace(scope, viewer_id=4), source).reports == ()


@pytest.mark.parametrize("invalid", [
    {"encounter_id": UUID(int=101)}, {"patient_id": 27}, {"ordering_campus_id": 2},
    {"released_at": datetime(2026, 1, 1)}, {"version": 0},
])
def test_malformed_or_mixed_chart_response_is_rejected(training_lab, invalid):
    scope, report = training_lab
    with pytest.raises(ValueError):
        released_panel(scope, TrainingSource((report, replace(report, **invalid))))
