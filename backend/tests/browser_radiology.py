"""Real browser and same-origin Django session. Synthetic scheduler reviews an order."""
import os
import secrets
import pyotp
import pytest
from identity.services import store_factor
from .test_inpatient import ip
from .test_radiology import ris
from radiology.models import ImagingOrder


@pytest.mark.django_db(transaction=True)
def test_assigned_scheduler_cancels(ris,live_server,settings):
    from playwright.sync_api import sync_playwright
    settings.DEBUG=True
    settings.ROOT_URLCONF="config.local_urls"
    settings.SESSION_COOKIE_SECURE=settings.CSRF_COOKIE_SECURE=False
    u=ris.scheduler
    password,secret=secrets.token_urlsafe(20),pyotp.random_base32()
    u.set_password(password)
    u.save(update_fields=["password"])
    store_factor(u,secret)
    accession=ImagingOrder.objects.get(pk=ris.order).accession
    base=live_server.url
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        ctx=browser.new_context(viewport={"width":390,"height":844})
        csrf=ctx.request.get(base+"/api/v1/auth/me/").json()["csrfToken"]
        assert ctx.request.post(base+"/api/v1/auth/login/",headers={"X-CSRFToken":csrf,"Origin":base},data={
            "username":u.username,"password":password,"otp":pyotp.TOTP(secret).now()}).ok
        page=ctx.new_page()
        page.set_default_timeout(20000)
        page.goto(base+"/#/dashboard",wait_until="domcontentloaded")
        page.wait_for_function("!document.querySelector('#launch')",timeout=90000)
        page.locator("flt-semantics-placeholder").first.dispatch_event("click")
        def press(btn):
            btn.focus()
            btn.press("Enter")
        press(page.get_by_role("button",name=accession,exact=False).last)
        press(page.get_by_role("button",name="Cancel",exact=True).last)
        field=page.get_by_role("textbox",name="Reason",exact=True)
        field.focus()
        field.press_sequentially("Training cancellation")
        with page.expect_response(lambda r:r.url.endswith("/actions/cancel/")) as response:
            press(page.get_by_role("button",name="Cancel",exact=True).last)
        assert response.value.status==201
        browser.close()
    assert ImagingOrder.objects.get(pk=ris.order).state=="cancelled"
