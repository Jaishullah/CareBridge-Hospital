import os
import secrets
import pyotp
import pytest
from playwright.sync_api import sync_playwright
from identity.services import store_factor
from emergency.models import Visit
from .test_inpatient import ip
from .test_emergency import ed


@pytest.mark.django_db(transaction=True)
def test_reception_records_unknown_arrival(ed, live_server, settings):
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.local_urls"
    settings.SESSION_COOKIE_SECURE = settings.CSRF_COOKIE_SECURE = False
    base = live_server.url
    user = ed.s.reception
    password, secret = secrets.token_urlsafe(20), pyotp.random_base32()
    user.set_password(password)
    user.save(update_fields=["password"])
    store_factor(user, secret)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        csrf = ctx.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]
        assert ctx.request.post(
            base + "/api/v1/auth/login/",
            headers={"X-CSRFToken": csrf, "Origin": base},
            data={
                "username": user.username,
                "password": password,
                "otp": pyotp.TOTP(secret).now(),
            },
        ).ok
        page = ctx.new_page()
        page.set_default_timeout(12000)
        page.goto(base + "/#/dashboard", wait_until="domcontentloaded")
        page.wait_for_function("!document.querySelector('#launch')", timeout=90000)
        page.locator("flt-semantics-placeholder").first.dispatch_event("click")

        def press(label):

            item = page.get_by_role(
                "checkbox" if label == "Emergency department" else "button",
                name=label,
                exact=True,
            ).last
            item.wait_for()
            item.focus()
            item.press("Enter")

        press("Emergency department")
        press("Unidentified arrival")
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
            press("Save")
        assert response.value.status == 200
        browser.close()
    visit = Visit.objects.get()
    assert visit.temporary and visit.source == "ambulance"
