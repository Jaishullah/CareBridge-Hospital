"""Run explicitly against a disposable localhost Orthanc with DICOMweb and pydicom."""
import io
import os
from urllib.parse import urlsplit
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
        with page.expect_response(lambda r: urlsplit(r.url).path.endswith(image)) as rendered:
            press("Instance "+str(ds.SOPInstanceUID))
        assert rendered.value.status==200
        page.get_by_label("Synthetic archive preview",exact=False).first.wait_for(state="attached")
        browser.close()
    order.accession="WRONG"
    order.save(update_fields=["accession"])
    assert api(x.reader).get(image).status_code==409


@pytest.mark.django_db(transaction=True)
def test_live_multiframe_inventory(ris, settings, live_server):
    import secrets

    import pydicom
    import pyotp
    from playwright.sync_api import sync_playwright
    from pydicom.dataset import FileDataset, FileMetaDataset
    from pydicom.uid import (
        ExplicitVRLittleEndian, MultiFrameGrayscaleByteSecondaryCaptureImageStorage,
        SecondaryCaptureImageStorage, generate_uid,
    )

    from identity.services import store_factor

    host = os.environ["RIS_TEST_ORTHANC"]
    assert host.startswith("http://127.0.0.1:")
    settings.RIS_ARCHIVES = {str(ris.s.campus.pk): {"url": host + "/dicom-web"}}
    do(ris.scheduler, "schedule", order=ris.order, revision=1, **ris.booking)
    order = ImagingOrder.objects.get(pk=ris.order)
    order.study_uid = generate_uid()
    order.save(update_fields=["study_uid"])
    single_series, frame_series = generate_uid(), generate_uid()
    all_instances = set()
    frames = set()
    boundary = uuid4().hex
    multipart = []

    for number in range(202):
        multiple = number >= 200
        meta = FileMetaDataset()
        meta.TransferSyntaxUID = ExplicitVRLittleEndian
        meta.MediaStorageSOPClassUID = (
            MultiFrameGrayscaleByteSecondaryCaptureImageStorage if multiple else SecondaryCaptureImageStorage
        )
        meta.MediaStorageSOPInstanceUID = generate_uid()
        ds = FileDataset(None, {}, file_meta=meta, preamble=bytes(128))
        ds.SOPClassUID = meta.MediaStorageSOPClassUID
        ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
        ds.StudyInstanceUID = order.study_uid
        ds.SeriesInstanceUID = frame_series if multiple else single_series
        ds.PatientName = "Synthetic^Pattern"
        ds.PatientID = f"CB-{ris.s.patient.pk:08d}"
        ds.AccessionNumber = order.accession
        ds.Modality = "OT"
        ds.InstanceNumber = number + 1
        ds.Rows = ds.Columns = 16
        ds.SamplesPerPixel = 1
        ds.PhotometricInterpretation = "MONOCHROME2"
        ds.BitsAllocated = ds.BitsStored = 8
        ds.HighBit = 7
        ds.PixelRepresentation = 0
        ds.PixelData = bytes(range(256))
        if multiple:
            ds.NumberOfFrames = 2
            ds.FrameTime = 1000
            ds.FrameIncrementPointer = (0x0018, 0x1063)
            ds.PixelData += bytes(reversed(range(256)))
            frames.add(ds.SOPInstanceUID)
        all_instances.add(ds.SOPInstanceUID)
        data = io.BytesIO()
        pydicom.dcmwrite(data, ds, enforce_file_format=True)
        multipart.extend([
            f"--{boundary}\r\nContent-Type: application/dicom\r\n\r\n".encode(),
            data.getvalue(),
            b"\r\n",
        ])
    multipart.append(f"--{boundary}--\r\n".encode())
    request = Request(host + "/dicom-web/studies", data=b"".join(multipart), headers={
        "Content-Type": f'multipart/related; type="application/dicom"; boundary={boundary}',
        "Accept": "application/dicom+json",
    })
    with urlopen(request, timeout=30) as response:
        assert response.status == 200

    path = BASE + f"orders/{order.pk}/images/"
    client = api(ris.reader)
    first_response = client.get(path)
    assert first_response.status_code == 200, first_response.content[:300]
    first = first_response.json()
    assert len(first["instances"]) == 200 and first["next_offset"] == 200
    second = client.get(path, {"offset": first["next_offset"]}).json()
    assert len(second["instances"]) == 2 and second["next_offset"] is None
    assert {row["instance"] for row in first["instances"] + second["instances"]} == all_instances
    assert {row["series"] for row in client.get(path, {"view": "series"}).json()["series"]} == {
        single_series, frame_series,
    }
    series = client.get(path, {"series": frame_series}).json()
    assert {row["instance"] for row in series["instances"]} == frames
    assert all(row["frame_count"] == 2 and row["preview_frames"] == 2 for row in series["instances"])
    chosen = sorted(frames)[0]
    image_path = f"{path}{frame_series}/{chosen}/"
    images = [client.get(image_path, {"frame": number}) for number in (1, 2)]
    assert all(response.status_code == 200 for response in images), [response.status_code for response in images]
    assert images[0].content != images[1].content
    with Image.open(io.BytesIO(images[1].content)) as picture:
        assert picture.format == "JPEG" and picture.size == (16, 16)
    assert client.get(image_path, {"frame": 3}).status_code == 404
    assert client.get(image_path, {"frame": 501}).status_code == 400
    assert client.get(f"{path}{single_series}/{chosen}/").status_code == 404

    user = ris.reader
    password, secret = secrets.token_urlsafe(24), pyotp.random_base32()
    user.set_password(password)
    user.save(update_fields=["password"])
    store_factor(user, secret)
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.local_urls"
    settings.SESSION_COOKIE_SECURE = settings.CSRF_COOKIE_SECURE = False
    base = live_server.url
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ["CHROMIUM_EXECUTABLE"])
        context = browser.new_context()
        csrf = context.request.get(base + "/api/v1/auth/me/").json()["csrfToken"]
        assert context.request.post(
            base + "/api/v1/auth/login/", headers={"X-CSRFToken": csrf, "Origin": base},
            data={"username": user.username, "password": password, "otp": pyotp.TOTP(secret).now()},
        ).ok
        page = context.new_page()
        page.set_default_timeout(25_000)
        page.goto(base + "/#/dashboard", wait_until="domcontentloaded")
        page.wait_for_function("!document.querySelector('#launch')", timeout=90_000)
        page.locator("flt-semantics-placeholder").first.dispatch_event("click")

        def press(label, exact=True):
            action = page.get_by_role("button", name=label, exact=exact).last
            action.focus()
            action.press("Enter")

        press(order.accession, False)
        press("View training images")
        with page.expect_response(lambda response: "offset=200" in response.url) as next_page:
            press("Next page")
        assert next_page.value.ok
        press("Series")
        press(f"Series {frame_series}")
        press(f"Instance {chosen}")
        with page.expect_response(lambda response: response.url.endswith(image_path + "?frame=2")) as second_frame:
            press("Next frame")
        assert second_frame.value.ok
        page.get_by_text("Frame 2 of 2", exact=True).wait_for(state="attached")
        page.get_by_label("Synthetic archive preview", exact=False).first.wait_for(state="attached")
        browser.close()
