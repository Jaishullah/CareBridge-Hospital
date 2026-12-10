"""Mobile-width compiled Web check with synthetic MFA, a live Django API and PostgreSQL."""
import os
import secrets

import pyotp
import pytest
from playwright.sync_api import sync_playwright

from identity.services import store_factor
from .test_inpatient import ip
from .test_nursing import duty, shift, med, allergies
from nursing.models import Administration


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("with_dose",[False,True])
def test_assigned_chart(request, with_dose, live_server, settings):
    duty=request.getfixturevalue("med" if with_dose else "duty")
    if with_dose:
        allergies(duty)
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.local_urls"
    settings.SESSION_COOKIE_SECURE = settings.CSRF_COOKIE_SECURE = False
    nurse = duty.nurse
    secret, password = pyotp.random_base32(), secrets.token_urlsafe(24)
    nurse.set_password(password)
    nurse.save(update_fields=["password"])
    store_factor(nurse, secret)
    base = live_server.url
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        context = browser.new_context(viewport={"width":390, "height":844})
        csrf = context.request.get(base+"/api/v1/auth/me/").json()["csrfToken"]
        response = context.request.post(base+"/api/v1/auth/login/",
            data={"username":nurse.username,"password":password,"otp":pyotp.TOTP(secret).now()},
            headers={"X-CSRFToken":csrf,"Origin":base})
        assert response.ok
        page = context.new_page()
        page.set_default_timeout(20000)
        page.goto(base+"/#/dashboard",wait_until="domcontentloaded")
        page.wait_for_function("!document.querySelector('#launch')",timeout=90000)
        page.locator("flt-semantics-placeholder").first.dispatch_event("click")
        def press(control):
            control.focus()
            control.press("Enter")
        press(page.get_by_role("checkbox",name="Nursing management",exact=True))
        press(page.get_by_role("button",name=duty.s.patient.username,exact=False).last)
        with page.expect_response(lambda r:"/api/v1/nursing/chart/" in r.url) as chart:
            press(page.get_by_role("button",name="Open nursing chart",exact=True))
        assert chart.value.status == 200
        page.get_by_role("button",name="Close chart",exact=True).wait_for()
        if with_dose:
            def button(label):
                return page.get_by_role("button",name=label,exact=True).last
            press(button("Verify identifiers"))
            for label, value in [("Wristband identifier", f"CB-{duty.s.patient.pk:08d}"),("Package identifier","SIMULATED-A")]:
                field=page.get_by_role("textbox",name=label,exact=True).last
                field.focus()
                field.press_sequentially(value)
            with page.expect_response(lambda r:r.url.endswith("/verify-dose/")) as verification:
                press(button("Verify identifiers"))
            assert verification.value.status==201
            press(button("Review dose and allergies"))
            with page.expect_response(lambda r:r.url.endswith("/record-administration/")) as recorded:
                press(button("Confirm administration"))
            assert recorded.value.status==201
        else:
            assert "Allergy status: unknown" in page.locator("body").aria_snapshot()
        browser.close()
    if with_dose:
        assert Administration.objects.filter(occurrence_id=duty.dose,status="administered").count()==1
