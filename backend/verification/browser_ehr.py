"""Run against a fresh synthetic seed_ehr_training fixture; see EHR_TEST_RESULTS.md."""

import json, os
import pyotp
from playwright.sync_api import sync_playwright
from pathlib import Path

base = os.environ["EHR_TEST_ORIGIN"].rstrip("/")
cred = {"booking": int(os.environ["EHR_TEST_BOOKING"])}


def login(c, role):
    token = c.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]
    args = dict(
        username="ehr-training-" + role, password=os.environ["EHR_TEST_" + role.upper() + "_PASSWORD"]
    )
    if role == "doctor":
        args["otp"] = pyotp.TOTP(os.environ["EHR_TEST_DOCTOR_TOTP"]).now()
    r = c.request.post(base + "/api/v1/auth/login/", data=args, headers={"X-CSRFToken": token})
    assert r.status == 200, r.status


def enable(page):
    page.wait_for_selector("flt-semantics-placeholder", state="attached", timeout=12000)
    page.locator("flt-semantics-placeholder").evaluate("(e)=>e.click()")


def click(page, name):
    page.get_by_role("button", name=name, exact=True).last.click(timeout=10000)


def page_for(browser, role, width):
    c = browser.new_context(viewport={"width": width, "height": 920})
    login(c, role)
    p = c.new_page()
    p.goto(base + "/#/dashboard")
    enable(p)
    click(p, "Open patient chart")
    return c, p


with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.environ.get("EHR_TEST_CHROMIUM"), headless=True, args=["--disable-dev-shm-usage"]
    )
    c, p = page_for(b, "doctor", 1280)
    url = base + "/api/v1/ehr/appointments/" + str(cred["booking"]) + "/"
    state = c.request.get(url).json()["visit"]
    if not state:
        click(p, "Open encounter")
        click(p, "Open encounter")
        p.get_by_role("button", name="Clinical note", exact=True).wait_for(state="attached", timeout=10000)
    if not state or not state["signed"]:
        token = c.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]

        def commit(path, data):
            current = c.request.get(url).json()
            data["revision"] = current["visit"]["revision"]
            if path == "medication-reviews/":
                data["snapshot"] = current["medication_snapshot"]
            r = c.request.post(url + path, data=data, headers={"X-CSRFToken": token})
            assert r.status == 201, (r.status, r.text())

        if not c.request.get(url).json()["visit"]["documents"]:
            commit(
                "documents/",
                {
                    "title": "Fictional patient summary",
                    "visibility": "release with signed visit",
                    "body": "Synthetic patient-facing content",
                },
            )
            commit(
                "documents/",
                {
                    "title": "Fictional private summary",
                    "visibility": "clinician",
                    "body": "Synthetic staff-only content",
                },
            )
        if not c.request.get(url).json()["visit"]["reviews"]:
            commit("medication-reviews/", {"outcome": "reviewed", "explanation": "Synthetic review"})
        click(p, "Refresh chart")

        p.get_by_role("button", name="Clinical documents 2 accessible versions").wait_for()
        click(p, "Clinical note")
        for label, txt in [
            ("Subject", "Synthetic browser visit"),
            ("Documentation", "Fictional visit documented in the browser."),
        ]:
            field = p.get_by_role("textbox", name=label, exact=True)
            field.click()
            p.wait_for_timeout(250)
            p.keyboard.insert_text(txt)
            p.wait_for_timeout(100)
        p.keyboard.press("Tab")
        click(p, "Save")
        p.wait_for_timeout(500)
        click(p, "Sign encounter")
        click(p, "Sign encounter")
        p.get_by_role("button", name="Signed note addendum", exact=True).wait_for()
    verified = c.request.get(url).json()["visit"]
    assert verified["signed"] and any(
        e["fields"].get("detail") == "Fictional visit documented in the browser."
        and e["fields"].get("subject") == "Synthetic browser visit"
        for e in verified["entries"]
    )
    c.close()
    c, p = page_for(b, "patient", 390)
    state = c.request.get(url).json()["visit"]
    assert len(state["documents"]) == 1 and state["documents"][0]["title"] == "Fictional patient summary"
    assert len(state["reviews"]) == 1
    assert (
        c.request.get(url + "documents/" + str(state["documents"][0]["id"]) + "/download/").text()
        == "Synthetic patient-facing content"
    )
    if not state["export_allowed"]:
        click(p, "Authorize export")
        click(p, "Authorize export")
    click(p, "View FHIR export")
    click(p, "Close")
    token = c.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]
    bundle = c.request.post(url + "export/", headers={"X-CSRFToken": token})
    assert bundle.status == 200
    assert bundle.json()["resourceType"] == "Bundle"
    click(p, "Revoke export")
    click(p, "Revoke export")
    p.get_by_role("button", name="Authorize export", exact=True).wait_for()
    assert c.request.post(url + "export/", headers={"X-CSRFToken": token}).status == 403
    b.close()
print("Chromium doctor chart, sign, narrow patient chart, authorize, read export and revoke passed")
