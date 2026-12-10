"""Run explicitly against a disposable localhost Orthanc with DICOMweb and pydicom."""
import io
import os
from urllib.request import Request,urlopen
from uuid import uuid4

import pytest
from PIL import Image
from .test_inpatient import api,ip
from .test_radiology import BASE,ris,do
from radiology.models import ImagingOrder


@pytest.mark.django_db(transaction=True)
def test_live_archive(ris,settings,live_server):
    import pydicom
    from pydicom.dataset import FileDataset,FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian,SecondaryCaptureImageStorage,generate_uid
    x=ris
    host=os.environ["RIS_TEST_ORTHANC"]
    assert host.startswith("http://127.0.0.1:")
    settings.RIS_ARCHIVES={str(x.s.campus.pk):{"url":host+"/dicom-web"}}
    do(x.scheduler,"schedule",order=x.order,revision=1,**x.booking)
    order=ImagingOrder.objects.get(pk=x.order)
    order.study_uid=generate_uid()
    order.save(update_fields=["study_uid"])
    meta=FileMetaDataset()
    meta.TransferSyntaxUID=ExplicitVRLittleEndian
    meta.MediaStorageSOPClassUID=SecondaryCaptureImageStorage
    meta.MediaStorageSOPInstanceUID=generate_uid()
    ds=FileDataset(None,{},file_meta=meta,preamble=bytes(128))
    ds.SOPClassUID=meta.MediaStorageSOPClassUID
    ds.SOPInstanceUID=meta.MediaStorageSOPInstanceUID
    ds.StudyInstanceUID=order.study_uid
    ds.SeriesInstanceUID=generate_uid()
    ds.PatientName="Synthetic^Pattern"
    ds.PatientID=f"CB-{x.s.patient.pk:08d}"
    ds.AccessionNumber=order.accession
    ds.Modality="OT"
    ds.Rows=ds.Columns=32
    ds.SamplesPerPixel=1
    ds.PhotometricInterpretation="MONOCHROME2"
    ds.BitsAllocated=ds.BitsStored=8
    ds.HighBit=7
    ds.PixelRepresentation=0
    ds.PixelData=bytes(range(32))*32
    buff=io.BytesIO()
    pydicom.dcmwrite(buff,ds,enforce_file_format=True)
    boundary=uuid4().hex
    body=(f"--{boundary}\r\nContent-Type: application/dicom\r\n\r\n".encode()+buff.getvalue()+f"\r\n--{boundary}--\r\n".encode())
    req=Request(host+"/dicom-web/studies",data=body,headers={"Content-Type":f'multipart/related; type="application/dicom"; boundary={boundary}',"Accept":"application/dicom+json"})
    with urlopen(req,timeout=10) as result: assert result.status==200
    url=BASE+f"orders/{order.pk}/images/"
    response=api(x.reader).get(url)
    assert response.status_code==200,response.content
    row=response.json()["instances"][0]
    assert row=={"series":ds.SeriesInstanceUID,"instance":ds.SOPInstanceUID}
    image=url+f'{row["series"]}/{row["instance"]}/'
    resp=api(x.reader).get(image)
    assert resp.status_code==200,resp.content[:100]
    with Image.open(io.BytesIO(resp.content)) as im:
        im.load()
        assert im.format=="JPEG" and im.size==(32,32)
    assert api(x.s.other).get(image).status_code==403
    # Drive the compiled Flutter preview through a real browser session.
    from playwright.sync_api import sync_playwright
    from identity.services import store_factor
    import pyotp,secrets
    user=x.reader
    password=secrets.token_urlsafe(24)
    secret=pyotp.random_base32()
    user.set_password(password)
    user.save(update_fields=["password"])
    store_factor(user,secret)
    settings.DEBUG=True
    settings.ROOT_URLCONF="config.local_urls"
    settings.SESSION_COOKIE_SECURE=settings.CSRF_COOKIE_SECURE=False
    base=live_server.url
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        ctx=browser.new_context()
        csrf=ctx.request.get(base+"/api/v1/auth/me/").json()["csrfToken"]
        assert ctx.request.post(base+"/api/v1/auth/login/",headers={"X-CSRFToken":csrf,"Origin":base},
            data={"username":user.username,"password":password,"otp":pyotp.TOTP(secret).now()}).ok
        page=ctx.new_page()
        page.set_default_timeout(15000)
        page.goto(base+"/#/dashboard",wait_until="domcontentloaded")
        page.wait_for_function("!document.querySelector('#launch')",timeout=90000)
        page.locator("flt-semantics-placeholder").first.dispatch_event("click")
        def press(name,exact=True):
            btn=page.get_by_role("button",name=name,exact=exact).last
            btn.focus()
            btn.press("Enter")
        press(order.accession,False)
        press("View training images")
        with page.expect_response(lambda r:r.url.endswith(image)) as rendered:
            press("Instance "+str(ds.SOPInstanceUID))
        assert rendered.value.status==200
        page.get_by_label("Synthetic archive preview",exact=False).first.wait_for(state="attached")
        browser.close()
    order.accession="WRONG"
    order.save(update_fields=["accession"])
    assert api(x.reader).get(image).status_code==409
