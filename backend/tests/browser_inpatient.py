"""Explicit compiled Web acceptance test with a synthetic MFA-authenticated bed manager."""
import os
import secrets
import pytest
import pyotp
from identity.services import store_factor
from .test_inpatient import ip, do


@pytest.fixture
def setup_browser(ip):
    secret=pyotp.random_base32()
    password=secrets.token_urlsafe(24)
    ip.bed.set_password(password)
    ip.bed.save(update_fields=["password"])
    store_factor(ip.bed,secret)
    room=do(ip.manager,"create-room",ward=ip.ward,number="TRAIN",kind="training",
            capacity=1,accessible=True,restricted=False)
    return ip.bed.username,password,secret,room


@pytest.mark.django_db(transaction=True)
def test_bed_board_create_persists_after_reload(setup_browser,live_server,settings):
    from playwright.sync_api import sync_playwright
    settings.DEBUG=True
    settings.ROOT_URLCONF="config.local_urls"
    settings.SESSION_COOKIE_SECURE=settings.CSRF_COOKIE_SECURE=False
    user,password,secret,room=setup_browser
    base=live_server.url
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE"),args=["--disable-dev-shm-usage"])
        context=browser.new_context(viewport={"width":390,"height":844})
        csrf=context.request.get(base+"/api/v1/auth/me/").json()["csrfToken"]
        login=context.request.post(base+"/api/v1/auth/login/",data={"username":user,"password":password,"otp":pyotp.TOTP(secret).now()},headers={"X-CSRFToken":csrf,"Origin":base})
        assert login.ok
        page=context.new_page()
        page.set_default_timeout(15000)
        page.goto(base+"/#/dashboard",wait_until="domcontentloaded")
        def semantics():
            page.wait_for_function("!document.querySelector('#launch')",timeout=90000)
            page.locator("flt-semantics-placeholder").first.dispatch_event("click")
        def press(name):
            btn=page.get_by_role("button",name=name,exact=True).last
            btn.focus()
            btn.press("Enter")
        semantics()
        press("Create bed")
        for label,text in [("Room",str(room)),("Code","BROWSER-13"),("Kind","Training")]:
            field=page.get_by_role("textbox",name=label,exact=True).last
            field.focus()
            field.press_sequentially(text)
        with page.expect_response(lambda r:r.request.method=="POST" and r.url.endswith("/actions/create-bed/")) as response:
            press("Create bed")
        assert response.value.status==201
        page.reload(wait_until="domcontentloaded")
        semantics()
        # Wait for the reloaded bed list before switching its representation.
        page.get_by_role("button",name="BROWSER-13 Synthetic Ward · Available",exact=True).wait_for()
        press("Table view")
        page.get_by_role("button",name="Card view",exact=True).wait_for()
        page.get_by_text("BROWSER-13",exact=True).last.wait_for(state="attached")
        assert context.request.get(base+"/api/v1/inpatient/beds/?search=BROWSER-13").json()["count"]==1
        browser.close()
