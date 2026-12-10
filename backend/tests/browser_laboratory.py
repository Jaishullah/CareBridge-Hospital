"""Optional compiled Flutter E2E. Run explicitly against a PostgreSQL test database.

From backend: pytest tests/browser_laboratory.py -q
Install the Playwright Python package and Chromium, or set CHROMIUM_EXECUTABLE.
A local Flutter web release in frontend/build/web is required.
"""
import os
import re
import secrets
from pathlib import Path

import pyotp
import pytest

from care.models import Appointment, User
from identity.services import store_factor
from laboratory.catalog_models import LabCategory, LabTest


pytestmark = pytest.mark.django_db(transaction=True)


class Portal:
    def __init__(self, browser, server, account):
        self.context = browser.new_context(viewport={"width": 390, "height": 844}, timezone_id="Asia/Kabul")
        self.api = self.context.request
        self.base = server + "/api/v1/"
        username, password, secret = account
        me = self.api.get(self.base + "auth/me/")
        assert me.ok, me.status
        body = {"username": username, "password": password}
        if secret:
            body["otp"] = pyotp.TOTP(secret).now()
        response = self.api.post(
            self.base + "auth/login/",
            data=body,
            headers={"X-CSRFToken": me.json()["csrfToken"], "Origin": server},
        )
        assert response.ok, response.status
        self.page = self.context.new_page()
        self.page.set_default_timeout(12000)
        self.page.goto(server + "/#/dashboard", wait_until="domcontentloaded")
        self.page.wait_for_function("document.querySelector('#launch') === null", timeout=90000)
        self.page.locator("flt-semantics-placeholder").first.dispatch_event("click")

    def request(self, method, path, body=None):
        csrf = self.api.get(self.base + "auth/me/").json()["csrfToken"]
        return self.api.fetch(
            self.base + "laboratory/" + path,
            method=method,
            data=body,
            headers={"X-CSRFToken": csrf},
        )

    def press(self, name):
        button = self.page.get_by_role("button", name=name, exact=True).last
        button.focus()
        button.press("Enter")

    def choose(self, name):
        choice = self.page.get_by_role("checkbox", name=name, exact=True).last
        choice.focus()
        choice.press("Space")


@pytest.fixture
def lab_browser_data(scenario):
    password = secrets.token_urlsafe(24)
    visit = Appointment.objects.create(patient=scenario.patient, slot=scenario.first, phone="5550100", status="Confirmed")
    category = LabCategory.objects.create(name="Simulation")
    item = LabTest.objects.create(
        code="BROWSER-SIM", name="Fictional specimen assessment", category=category,
        campus=scenario.campus, department=scenario.department, specimen_type="Simulation tube",
        result_type="text", requires_qc=False, method="Simulation 1",
    )
    staff = {role: User.objects.create_user(username="e2e-" + role, role=role, location=scenario.campus)
             for role in ("lab_collector", "lab_tech", "lab_reviewer")}
    users = {**staff, "doctor": scenario.physician, "patient": scenario.patient, "other": scenario.other}
    accounts = {}
    for role, user in users.items():
        user.set_password(password)
        user.save(update_fields=["password"])
        secret = None
        if role not in {"patient", "other"}:
            secret = pyotp.random_base32()
            store_factor(user, secret)
        accounts[role] = (user.username, password, secret)
    return {"accounts": accounts, "visit": visit.pk, "patient": scenario.patient.pk, "test": item.pk}


@pytest.fixture
def browser(live_server, settings):
    sync = pytest.importorskip("playwright.sync_api")
    if not (Path(__file__).resolve().parents[2] / "frontend/build/web/main.dart.js").is_file():
        pytest.skip("Build the matching Flutter web release first.")
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.local_urls"
    settings.SESSION_COOKIE_SECURE = settings.CSRF_COOKIE_SECURE = False
    with sync.sync_playwright() as playwright:
        executable = os.environ.get("CHROMIUM_EXECUTABLE")
        instance = playwright.chromium.launch(executable_path=executable, args=["--disable-dev-shm-usage"])
        try:
            yield instance
        finally:
            instance.close()


def test_mobile_browser_doctor_order_to_patient_report(lab_browser_data, live_server, browser):

    data = lab_browser_data
    portals = {}

    def signed_in(role):
        if role not in portals:
            portals[role] = Portal(browser, live_server.url, data["accounts"][role])
        return portals[role]

    def open_item(portal):
        tile = portal.page.get_by_role("button", name=re.compile("BROWSER-SIM")).first
        tile.focus()
        tile.press("Enter")

    def workflow_action(portal, action, fields=None):
        title = action.capitalize()
        portal.press(title)
        dialog=portal.page.get_by_role("alertdialog")
        dialog.wait_for()
        for label, value in (fields or {}).items():
            field = portal.page.get_by_role("textbox", name=re.compile(re.escape(label))).last
            field.focus()
            field.press("Home")
            field.press_sequentially(str(value))
        with portal.page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith(f"/items/{item}/{action}/")) as result:
            save=dialog.get_by_role("button",name=title,exact=True)
            save.focus()
            save.press("Enter")
        assert result.value.ok, (action, result.value.status, result.value.text()[:250])
        dialog.wait_for(state="hidden")

    doctor = signed_in("doctor")
    doctor.press("Order laboratory tests")
    doctor.press("Add test")
    doctor.page.get_by_text("BROWSER-SIM · Fictional specimen assessment · East clinic", exact=True).last.click(force=True)
    doctor.press("Review order")
    with doctor.page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/laboratory/orders/")) as result:
        doctor.press("Submit order")
    assert result.value.ok, (result.value.status, result.value.text()[:250])
    order = result.value.json()
    item = order["items"][0]["id"]
    portals.pop("doctor").context.close()
    collector = signed_in("lab_collector")
    open_item(collector)
    workflow_action(collector, "collect", {"Verify patient ID":data["patient"]})
    collected = signed_in("lab_collector").request("GET", f"orders/{order['id']}/")
    assert collected.ok
    accession = collected.json()["items"][0]["specimens"][-1]["accession"]
    portals.pop("lab_collector").context.close()
    technician = signed_in("lab_tech")
    open_item(technician)
    workflow_action(technician, "receive", {"Scan or enter specimen accession":accession})
    workflow_action(technician, "enter", {"Result":"Synthetic result entered for browser QA"})
    workflow_action(technician, "submit")
    portals.pop("lab_tech").context.close()
    reviewer = signed_in("lab_reviewer")
    open_item(reviewer)
    workflow_action(reviewer, "approve")
    reviewed = signed_in("lab_reviewer").request("GET", f"orders/{order['id']}/")
    assert reviewed.ok
    report = reviewed.json()["items"][0]["reports"][0]["id"]
    patient = signed_in("patient")
    assert patient.request("GET", f"reports/{report}/").status in (403, 404)
    workflow_action(reviewer, "release")
    portals.pop("lab_reviewer").context.close()
    patient.choose("Laboratory results")
    order_tile = patient.page.get_by_role("button", name=re.compile(re.escape(str(order["reference"])))).first
    order_tile.focus()
    order_tile.press("Enter")
    test_tile = patient.page.get_by_role("button", name=re.compile("BROWSER-SIM")).first
    test_tile.focus()
    test_tile.press("Enter")
    with patient.page.expect_download() as download:
        patient.press("Download report v1")
    assert download.value.path().read_bytes().startswith(b"%PDF-")
    visible = patient.request("GET", f"reports/{report}/")
    assert visible.ok and "Synthetic result entered for browser QA" in visible.text()
    assert signed_in("other").request("GET", f"reports/{report}/").status == 404
    for portal in portals.values():
        portal.context.close()
