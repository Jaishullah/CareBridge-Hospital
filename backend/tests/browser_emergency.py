import os
import re
import secrets
from datetime import timedelta
from urllib.parse import urlsplit
import pyotp
import pytest
from playwright.sync_api import expect, sync_playwright
from identity.services import store_factor
from django.utils import timezone
from emergency.models import CapacityDeclaration, Event, Visit
from .test_inpatient import ip
from .test_emergency import arrive, call, ed, ok
from .test_ed_medication import ed_dose, ed_medication
from .test_ed_result_followup import diagnostic_departure
from .test_laboratory_workflow import lab
from nursing.models import Administration


def prepare_emergency(settings, user):
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.local_urls"
    settings.SESSION_COOKIE_SECURE = settings.CSRF_COOKIE_SECURE = False
    password, secret = secrets.token_urlsafe(20), pyotp.random_base32()
    user.set_password(password)
    user.save(update_fields=["password"])
    store_factor(user, secret)
    return user.username, password, secret


def open_emergency(browser, base, credentials):
    username, password, secret = credentials
    context = browser.new_context(viewport={"width": 390, "height": 844})
    csrf = context.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]
    assert context.request.post(
        base + "/api/v1/auth/login/",
        headers={"X-CSRFToken": csrf, "Origin": base},
        data={"username": username, "password": password, "otp": pyotp.TOTP(secret).now()},
    ).ok
    page = context.new_page()
    page.set_default_timeout(20000)
    page.goto(base + "/#/dashboard", wait_until="domcontentloaded")
    page.wait_for_function("!document.querySelector('#launch')", timeout=90000)
    page.locator("flt-semantics-placeholder").first.dispatch_event("click")
    press(page, "Emergency department", role="checkbox")
    return page


def press(page, label, role="button", exact=True):
    item = page.get_by_role(role, name=label, exact=exact).last
    item.wait_for()
    item.focus()
    item.press("Enter")


def tap_dialog_button(page, label):
    button = page.get_by_role("alertdialog").get_by_role("button", name=label, exact=True)
    button.wait_for()
    box = button.bounding_box()
    assert box is not None
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)


@pytest.mark.django_db(transaction=True)
def test_reception_records_unknown_arrival(ed, live_server, settings):
    credentials = prepare_emergency(settings, ed.s.reception)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, "Unidentified arrival")
        page.get_by_role("textbox").last.wait_for()
        combo = page.get_by_role("button", name="Arrival source", exact=False).last
        combo.focus()
        combo.press("Enter")
        option = page.get_by_role("menuitem", name="Ambulance", exact=True)
        option.focus()
        option.press("Enter")
        with page.expect_response(
            lambda r: r.url.endswith("/actions/arrive/")
        ) as response:
            press(page, "Save")
        assert response.value.status == 200
        browser.close()
    visit = Visit.objects.get()
    assert visit.temporary and visit.source == "ambulance"


@pytest.mark.django_db(transaction=True)
def test_nurse_records_training_administration_in_the_ed(ed_dose, live_server, settings):
    ed = ed_dose
    credentials = prepare_emergency(settings, ed.nurse)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, f"Patient {ed.visit.patient_id}", exact=False)
        press(page, "Verify identifiers")
        expected_wristband = f"CB-{ed.visit.patient_id:08d}"
        dialog = page.get_by_role("alertdialog")
        for label, value in [
            ("Wristband identifier", expected_wristband),
            ("Package identifier", ed.medicine.barcode),
        ]:
            field = dialog.get_by_role("textbox", name=label, exact=True)
            field.click()
            page.keyboard.press("Control+a")
            page.keyboard.insert_text(value)
            expect(field).to_have_value(value)
        with page.expect_response(lambda response: response.url.endswith("/verify-ed-dose/")) as verified:
            tap_dialog_button(page, "Verify identifiers")
        assert verified.value.status == 201
        payload = verified.value.request.post_data_json
        assert payload["patient_identifier"] == expected_wristband
        assert payload["package_identifier"] == ed.medicine.barcode
        assert verified.value.json()["matched"] is True
        press(page, "Review dose and allergies")
        with page.expect_response(lambda response: response.url.endswith("/record-ed-administration/")) as recorded:
            tap_dialog_button(page, "Confirm administration")
        assert recorded.value.status == 201
        browser.close()
    event = Administration.objects.get(occurrence=ed.dose)
    assert event.status == "administered"
    assert event.ed_assignment_id == ed.visit.nursing_assignment_id and event.placement_id is None


@pytest.mark.django_db(transaction=True)
def test_receiving_physician_accepts_diagnostic_follow_up(ed, lab, diagnostic_departure, live_server, settings):
    visit, _, item, _, recorded, receiver, _ = diagnostic_departure
    ok(call(
        ed, lab.doctor, "offer-result-follow-up", recorded, recipient=receiver.pk,
        detail="Synthetic diagnostic follow-up handover.",
    ))
    credentials = prepare_emergency(settings, receiver)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, "Handover offers", role="checkbox")
        press(page, "Accept diagnostic follow-up")
        with page.expect_response(lambda response: response.url.endswith("/accept-result-follow-up/")) as accepted:
            press(page, "Save")
        assert accepted.value.status == 200
        press(page, "Assigned follow-ups", role="checkbox")
        with page.expect_response(lambda response: response.url.endswith(f"/result-followups/{visit.pk}/")) as result:
            press(page, f"Patient {visit.patient_id}", exact=False)
        assert result.value.status == 200
        assert result.value.json()["laboratory"][0]["snapshot__value"] == "7.2"
        result_text = re.compile(rf"{re.escape(item.name)}\s+7\.2")
        page.locator("flt-semantics").filter(has_text=result_text).last.wait_for()
        assert result_text.search(page.locator("body").aria_snapshot())
        browser.close()


@pytest.mark.django_db(transaction=True)
def test_manager_opens_and_ends_temporary_capacity(ed, live_server, settings):
    credentials = prepare_emergency(settings, ed.manager)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, "Capacity", role="checkbox")
        press(page, "Declare capacity")
        for label, value in (
            ("Staffed bays", "2"),
            ("Temporary bay labels, one per line", "Synthetic overflow"),
            ("Expiry time with offset", (timezone.now() + timedelta(hours=1)).isoformat()),
            ("Reason", "Synthetic temporary capacity"),
        ):
            page.get_by_role("textbox", name=label, exact=True).click()
            page.keyboard.type(value)
        with page.expect_response(lambda response: response.url.endswith("/declare-capacity/")) as created:
            tap_dialog_button(page, "Save")
        assert created.value.status == 200, (created.value.text(), created.value.request.post_data)
        press(page, "End declaration")
        page.get_by_role("textbox", name="Closure reason", exact=True).click()
        page.keyboard.type("Synthetic capacity exercise complete")
        with page.expect_response(lambda response: response.url.endswith("/finish-capacity/")) as finished:
            tap_dialog_button(page, "Save")
        assert finished.value.status == 200
        press(page, "Report", role="checkbox")
        press(page, "Day-end occupancy")
        assert "Current assignments" in page.locator("body").aria_snapshot()
        browser.close()
    capacity = CapacityDeclaration.objects.get()
    assert capacity.finished_by_id == ed.manager.pk and capacity.bays.get().label == "Synthetic overflow"


@pytest.mark.django_db(transaction=True)
def test_manager_corrects_departure_from_workspace(ed, live_server, settings):
    state = arrive(ed)
    old_time = timezone.now()
    original = ok(call(
        ed, ed.nurse, "record-exceptional-departure", state, kind="patient-directed",
        departed_at=old_time, detail="Synthetic original record.",
    ))
    credentials = prepare_emergency(settings, ed.manager)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, "Departures", role="checkbox")
        press(page, "Correct departure")
        for label, value in (
            ("Actual departure time with offset", old_time.isoformat()),
            ("Correction reason", "Synthetic correction of departure type"),
        ):
            page.get_by_role("textbox", name=label, exact=True).click()
            page.keyboard.type(value)
        press(page, "Corrected departure type", exact=False)
        press(page, "Before evaluation", role="menuitem")
        with page.expect_response(lambda response: response.url.endswith("/correct-departure/")) as updated:
            tap_dialog_button(page, "Save")
        assert updated.value.status == 200
        browser.close()
    assert Event.objects.get(pk=original["event"]).fields["kind"] == "patient-directed"
    assert Event.objects.get(action="correct-departure").fields["kind"] == "before-evaluation"


@pytest.mark.django_db(transaction=True)
def test_care_team_opens_resuscitation_and_restricted_documentation(ed, live_server, settings):
    physician = ed.s.physician
    settings.ED_SAFEGUARDING_USERS = {str(ed.s.campus.pk): [physician.pk]}
    state = arrive(ed)
    visit = Visit.objects.get(pk=state["visit"])
    note = "Synthetic restricted safeguarding browser record."
    ok(call(ed, physician, "record-safeguarding", state, category="safeguarding", detail=note))
    credentials = prepare_emergency(settings, physician)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        page = open_emergency(browser, live_server.url, credentials)
        press(page, f"Patient {visit.patient_id}", exact=False)
        press(page, "Resuscitation timeline", exact=False)
        press(page, "Document episode start")
        dialog = page.get_by_role("alertdialog")
        started_at = timezone.now()
        for label, value in (
            ("Occurrence time (ISO with offset)", started_at.isoformat()),
            ("Documentation", "Synthetic browser episode start."),
        ):
            field = dialog.get_by_role("textbox", name=label, exact=True)
            field.click()
            page.keyboard.insert_text(value)
            expect(field).to_have_value(value)
        with page.expect_response(lambda response: response.url.endswith("/resuscitation-start/")) as created:
            tap_dialog_button(page, "Save")
        assert created.value.status == 200, created.value.text()
        assert note not in page.locator("body").aria_snapshot()
        with page.expect_response(lambda response: urlsplit(response.url).path.endswith("/safeguarding/")) as opened:
            press(page, "Restricted safeguarding documentation", exact=False)
        assert opened.value.ok, opened.value.text()
        assert any(record["detail"] == note for record in opened.value.json()["results"])
        note_content = page.get_by_text(note, exact=False).or_(page.get_by_label(note, exact=False))
        note_content.last.wait_for(state="attached")
        browser.close()
    event = Event.objects.get(visit=visit, action="resuscitation-start")
    assert event.actor_id == physician.pk and event.effective_at == started_at
