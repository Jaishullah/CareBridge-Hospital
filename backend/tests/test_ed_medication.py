from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone

from care.models import EMAR_TRAINING_MEDICINE_CODE, Medicine, PharmacyEvent, PharmacyLot, Prescription, User
from emergency.models import Visit
from .test_emergency import api, call, ed, ip, ok


pytestmark = pytest.mark.django_db
ORDERS = "/api/v1/pharmacy/orders/"


@pytest.fixture
def ed_medication(ed, settings):
    settings.NURSING_EMAR_DEMO = True
    state = ok(
        call(
            ed, ed.s.reception, "arrive", mode="identified", patient=ed.s.patient.pk,
            source="walk-in", doctor=ed.s.physician.pk, nurse=ed.nurse.pk,
        )
    )
    ed.visit = Visit.objects.get(pk=state["visit"])
    ed.state = state
    ed.medicine = Medicine.objects.create(
        code=EMAR_TRAINING_MEDICINE_CODE, name="Fictional ED training item",
        unit="training unit", barcode="ED-TRAINING",
    )
    ed.pharmacist = User.objects.create_user(
        username="ed-training-pharmacy", role="pharmacist", location=ed.s.campus
    )
    ed.lot = PharmacyLot.objects.create(
        location=ed.s.campus, medicine=ed.medicine, lot="ED-TRAIN",
        expiry=timezone.localdate() + timedelta(days=20), balance=4,
    )
    return ed


def prescription_input(ed):
    return {
        "request_key": str(uuid4()), "ed_visit": str(ed.visit.pk), "code": ed.medicine.code,
        "quantity": 1, "directions": "Documented instructions for a fictional training item.",
    }


def test_ed_prescription_uses_the_existing_pharmacy_and_encounter(ed_medication, settings):
    ed = ed_medication
    payload = prescription_input(ed)
    doctor = api(ed.s.physician)
    settings.NURSING_EMAR_DEMO = False
    assert doctor.post(ORDERS, payload, format="json").status_code == 403
    settings.NURSING_EMAR_DEMO = True
    assert api(ed.nurse).post(ORDERS, payload, format="json").status_code == 403
    assert doctor.post(ORDERS, {**payload, "appointment": 1}, format="json").status_code == 400
    response = doctor.post(ORDERS, payload, format="json")
    assert response.status_code == 201, response.content
    identifier = response.json()["id"]
    assert doctor.post(ORDERS, payload, format="json").json()["id"] == identifier
    assert doctor.post(ORDERS, {**payload, "quantity": 2}, format="json").status_code == 400
    prescription = Prescription.objects.get(pk=identifier)
    assert prescription.appointment_id is None
    assert prescription.ed_visit_id == ed.visit.pk and prescription.patient == ed.s.patient
    assert api(ed.s.patient).get(ORDERS).json()["count"] == 0

    pharmacy = api(ed.pharmacist)
    assert pharmacy.get(ORDERS).json()["results"][0]["patient"] == ed.s.patient.username
    chart = f"/api/v1/ehr/encounters/{ed.visit.encounter_id}/"
    assert doctor.get(chart).json()["prescriptions"][0]["id"] == identifier
    process = ORDERS + f"{identifier}/process/"
    assert ok(pharmacy.post(process, {"decision": "Verify"}, format="json"))["status"] == "Verified"
    issue = {
        "decision": "Dispense", "lot": ed.lot.pk, "barcode": ed.medicine.barcode,
        "request_key": str(uuid4()),
    }
    assert ok(pharmacy.post(process, issue, format="json"))["status"] == "Dispensed"
    assert ok(pharmacy.post(process, issue, format="json"))["status"] == "Dispensed"
    assert PharmacyEvent.objects.filter(prescription=prescription, kind="Dispensed").count() == 1
    ed.lot.refresh_from_db()
    assert ed.lot.balance == 3


def test_departed_ed_prescription_cannot_open_new_dispensing(ed_medication):
    ed = ed_medication
    doctor = api(ed.s.physician)
    order = doctor.post(ORDERS, prescription_input(ed), format="json")
    assert order.status_code == 201
    process = ORDERS + f"{order.json()['id']}/process/"
    staff = api(ed.pharmacist)
    assert ok(staff.post(process, {"decision": "Verify"}, format="json"))["status"] == "Verified"
    ok(call(
        ed, ed.nurse, "record-exceptional-departure", ed.state, kind="patient-directed",
        departed_at=timezone.now(), detail="Synthetic physical departure.",
    ))
    assert staff.post(process, {"decision": "Dispense"}, format="json").status_code == 400
    assert doctor.post(ORDERS, prescription_input(ed), format="json").status_code == 400
    assert not PharmacyEvent.objects.filter(kind="Dispensed").exists()


NURSING = "/api/v1/nursing/"


def nursing_post(user, action, key=None, **fields):
    return api(user).post(
        NURSING + f"actions/{action}/", {"request_key": str(key or uuid4()), **fields}, format="json"
    )


def maintain_credentials(ed, nurse, competencies):
    profile = nursing_post(
        ed.admin, "profile", nurse=nurse.pk, staff_code=nurse.username,
        title="Training nurse", qualification="Fictional qualification",
        supervisor=ed.manager.pk, enabled=True,
    )
    assert profile.status_code == 201, profile.content
    for competency in competencies:
        result = nursing_post(
            ed.admin, "credential", nurse=nurse.pk, competency=competency,
            reference="Synthetic competency", expires=timezone.now() + timedelta(days=1),
        )
        assert result.status_code == 201, result.content


@pytest.fixture
def ed_dose(ed_medication, settings):
    from ehr.models import Entry
    from nursing.models import Occurrence

    settings.NURSING_EMAR_SECOND_CHECK = False
    ed = ed_medication
    maintain_credentials(ed, ed.nurse, ["assignment", "emar"])
    prescription = api(ed.s.physician).post(
        ORDERS, prescription_input(ed), format="json"
    )
    assert prescription.status_code == 201, prescription.content
    ed.rx_id = prescription.json()["id"]
    process = ORDERS + f"{ed.rx_id}/process/"
    assert ok(api(ed.pharmacist).post(process, {"decision": "Verify"}, format="json"))
    assert ok(api(ed.pharmacist).post(
        process, {"decision": "Dispense", "lot": ed.lot.pk}, format="json"
    ))
    order = nursing_post(
        ed.s.physician, "clarify-ed-order", ed_visit=str(ed.visit.pk), prescription=ed.rx_id,
        amount="1", unit=ed.medicine.unit, route="simulation", scheduled=timezone.now(),
    )
    assert order.status_code == 201, order.content
    dose = nursing_post(ed.pharmacist, "review-order", order=order.json()["id"],
                        revision=1, confirm_routine_synthetic=True)
    assert dose.status_code == 201, dose.content
    ed.dose = Occurrence.objects.get(pk=dose.json()["id"])
    ed.supply = PharmacyEvent.objects.get(prescription_id=ed.rx_id, kind="Dispensed")
    Entry.objects.create(
        encounter=ed.visit.encounter, kind="allergy_review", author=ed.s.physician,
        fields={"assessment": "none reported during review"},
    )
    return ed


def verify_ed_dose(ed, identifier=None):
    response = nursing_post(
        ed.nurse, "verify-ed-dose", ed_visit=str(ed.visit.pk), occurrence=ed.dose.pk,
        patient_identifier=identifier or f"CB-{ed.visit.patient_id:08d}",
        package_identifier=ed.medicine.barcode, method="manual",
    )
    assert response.status_code == 201, response.content
    return response.json()


def administration_input(ed, verification):
    return {
        "ed_visit": str(ed.visit.pk), "occurrence": ed.dose.pk, "verification": verification,
        "supply": ed.supply.pk, "amount": "1", "unit": ed.medicine.unit, "route": "simulation",
        "scheduled_time": ed.dose.due, "occurred": timezone.now(), "confirm": True,
        "allergy_reviewed": True,
    }


def test_ed_administration_uses_current_assignment_and_original_dispense(ed_dose):
    from nursing.models import Administration, Correction

    ed = ed_dose
    wrong = verify_ed_dose(ed, "wrong-patient")
    assert wrong["matched"] is False
    assert nursing_post(ed.nurse, "record-ed-administration", **administration_input(ed, wrong["id"])).status_code == 404
    assert Administration.objects.count() == 0
    verified = verify_ed_dose(ed)
    assert verified["matched"] is True
    detail = f"/api/v1/emergency/units/{ed.unit.pk}/visits/{ed.visit.pk}/"
    assert ok(api(ed.nurse).get(detail))["ed_medications"]["due_doses"][0]["verification"] == verified["id"]
    payload = administration_input(ed, verified["id"])
    key = uuid4()
    recorded = nursing_post(ed.nurse, "record-ed-administration", key=key, **payload)
    assert recorded.status_code == 201, recorded.content
    assert nursing_post(ed.nurse, "record-ed-administration", key=key, **payload).json() == recorded.json()
    assert nursing_post(ed.nurse, "record-ed-administration", **payload).status_code == 409
    entry = Administration.objects.get(pk=recorded.json()["id"])
    assert entry.placement_id is None and entry.ed_assignment_id == ed.visit.nursing_assignment_id
    assert entry.supply == ed.supply
    assert ed.dose.order.stay_id is None and ed.dose.order.ed_visit_id == ed.visit.pk
    ed.lot.refresh_from_db()
    assert ed.lot.balance == 3
    manager = User.objects.create_user(
        username="ed-training-stock-manager", role="pharmacy_manager", location=ed.s.campus,
    )
    reversal = f"/api/v1/pharmacy/ledger/{ed.supply.pk}/reverse/"
    assert api(manager).post(reversal, {"note": "Review", "request_key": str(uuid4())},
                             format="json").status_code == 400
    correction = nursing_post(
        ed.nurse, "request-correction", administration=entry.pk, kind="entered_in_error",
        reason="Synthetic nursing documentation correction",
    )
    assert correction.status_code == 201, correction.content
    result = nursing_post(ed.manager, "approve-correction", correction=correction.json()["id"])
    assert result.status_code == 201, result.content
    assert Correction.objects.get(pk=result.json()["id"]).reviewed
    assert ok(api(ed.nurse).get(detail))["ed_medications"]["medication_history"][0]["effective_status"] == "entered_in_error"


def test_ed_nonadministration_preserves_pharmacy_issue(ed_dose):
    from nursing.models import Administration

    ed = ed_dose
    response = nursing_post(
        ed.nurse, "record-ed-not-given", ed_visit=str(ed.visit.pk), occurrence=ed.dose.pk,
        status="refused", reason="Fictional documented refusal", occurred=timezone.now(),
    )
    assert response.status_code == 201, response.content
    event = Administration.objects.get(pk=response.json()["id"])
    assert event.status == "refused" and event.supply_id is None
    assert event.ed_assignment_id == ed.visit.nursing_assignment_id
    assert Prescription.objects.get(pk=ed.rx_id).status == "Dispensed"


def test_ed_independent_check_requires_a_named_credentialed_nurse(ed_dose, settings):
    from emergency.models import Appointment

    ed = ed_dose
    settings.NURSING_EMAR_SECOND_CHECK = True
    verified = verify_ed_dose(ed)["id"]
    assert nursing_post(ed.nurse, "record-ed-administration", **administration_input(ed, verified)).status_code == 404
    checker = User.objects.create_user(username="ed-second-nurse", role="nurse", location=ed.s.campus)
    Appointment.objects.create(user=checker, unit=ed.unit, expires=timezone.now() + timedelta(hours=2))
    maintain_credentials(ed, checker, ["assignment", "emar", "double_check"])
    details = {
        "ed_visit": str(ed.visit.pk), "occurrence": ed.dose.pk, "verification": verified,
        "patient_identifier": f"CB-{ed.visit.patient_id:08d}", "package_identifier": ed.medicine.barcode,
        "amount": "1", "unit": ed.medicine.unit, "route": "simulation", "scheduled_time": ed.dose.due,
    }
    assert nursing_post(checker, "second-check-ed-dose", **details).status_code == 404
    assert nursing_post(ed.nurse, "assign-ed-dose-checker", verification=verified, nurse=checker.pk).status_code == 403
    assigned = nursing_post(ed.manager, "assign-ed-dose-checker", verification=verified, nurse=checker.pk)
    assert assigned.status_code == 201, assigned.content
    checks = ok(api(checker).get(NURSING + "ed-dose-checks/"))["results"]
    assert checks[0]["id"] == verified and checks[0]["patient_id"] == ed.visit.patient_id
    checked = nursing_post(checker, "second-check-ed-dose", **details)
    assert checked.status_code == 201, checked.content
    Appointment.objects.filter(user=checker, unit=ed.unit).update(expires=timezone.now())
    assert nursing_post(ed.nurse, "record-ed-administration", **administration_input(ed, verified)).status_code == 403
    Appointment.objects.filter(user=checker, unit=ed.unit).update(expires=timezone.now() + timedelta(hours=1))
    recorded = nursing_post(ed.nurse, "record-ed-administration", **administration_input(ed, verified))
    assert recorded.status_code == 201, recorded.content
