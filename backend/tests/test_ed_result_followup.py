from datetime import timedelta

import pytest
from django.utils import timezone

from care.models import Doctor, User
from emergency.models import Appointment, Visit
from laboratory.models import LabOrder, LabOrderItem, LabReport
from .test_emergency import BASE, api, call, ed, ip, ok
from .test_laboratory_workflow import lab


pytestmark = pytest.mark.django_db


@pytest.fixture
def diagnostic_departure(ed, lab):
    started = ok(call(
        ed, ed.s.reception, "arrive", mode="identified", patient=lab.patient.pk,
        source="walk-in", doctor=lab.doctor.pk,
    ))
    visit = Visit.objects.get(pk=started["visit"])
    order = LabOrder.objects.create(
        encounter=visit.encounter, patient=visit.patient, doctor=lab.doctor,
        origin=ed.s.campus, campus=ed.s.campus,
    )
    item = LabOrderItem.objects.create(
        order=order, test=lab.test, code=lab.test.code, name=lab.test.name,
        result_type="numeric", status="released",
    )
    report = LabReport.objects.create(
        item=item, reviewer=lab.reviewer, approved_at=timezone.now(), version=1,
        snapshot={"value": "7.2", "unit": "training unit"}, released_at=timezone.now(),
    )
    recorded = ok(call(
        ed, lab.doctor, "record-exceptional-departure", started, kind="patient-directed",
        departed_at=timezone.now(), detail="Synthetic departure with diagnostic follow-up.",
    ))
    receiver = User.objects.create_user(
        username="follow-up-physician", role="doctor", location=ed.s.campus
    )
    outsider = User.objects.create_user(
        username="nonrecipient-physician", role="doctor", location=ed.s.campus
    )
    for user in (receiver, outsider):
        Doctor.objects.create(
            user=user, name=user.username, department=ed.s.department, location=ed.s.campus
        )
        Appointment.objects.create(user=user, unit=ed.unit, expires=timezone.now()+timedelta(hours=1))
    return visit, order, item, report, recorded, receiver, outsider


def test_result_follow_up_requires_named_receiving_physician_and_keeps_source(ed, lab, diagnostic_departure):
    visit, order, item, report, recorded, receiver, outsider = diagnostic_departure
    unit = BASE + f"units/{ed.unit.pk}/"
    detail = unit + f"result-followups/{visit.pk}/"
    assert ok(api(lab.doctor).get(detail))["laboratory"][0]["snapshot__value"] == "7.2"
    assert api(receiver).get(detail).status_code == 404
    assert call(ed, outsider, "offer-result-follow-up", recorded, recipient=receiver.pk,
                detail="Unauthorized offer").status_code == 403
    offer = ok(call(
        ed, lab.doctor, "offer-result-follow-up", recorded, recipient=receiver.pk,
        detail="Take responsibility for reviewed results.",
    ))
    assert ok(api(receiver).get(unit + "result-followup-offers/"))["results"][0]["offer"] == offer["event"]
    assert ok(api(outsider).get(unit + "result-followup-offers/"))["count"] == 0
    assert call(ed, outsider, "accept-result-follow-up", offer, event=offer["event"]).status_code == 409
    transferred = ok(call(ed, receiver, "accept-result-follow-up", offer, event=offer["event"]))
    assert api(lab.doctor).get(detail).status_code == 404
    assert ok(api(receiver).get(detail))["laboratory"][0]["snapshot__value"] == "7.2"
    assert api(receiver).get(f"/api/v1/ehr/encounters/{visit.encounter_id}/").status_code == 404
    order.refresh_from_db()
    assert order.doctor_id == lab.doctor.pk
    report.refresh_from_db()
    assert report.reviewer_id == lab.reviewer.pk
    item.status = "correction"
    item.save(update_fields=["status"])
    assert ok(api(receiver).get(detail))["laboratory"] == []
    ok(call(ed, receiver, "close-result-follow-up", transferred, detail="Synthetic follow-up reviewed."))
    assert api(receiver).get(detail).status_code == 404
