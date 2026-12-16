# Radiology archive integration

CareBridge configures DICOMweb by campus through `RIS_ARCHIVES_JSON`. Set each campus entry to the authorized archive base URL and supply its authorization value through the backend configuration when required. Use HTTPS for a partner archive. HTTP is accepted for loopback fixtures.

```json
{"42":{"url":"http://127.0.0.1:18042/dicom-web"}}
```

Replace 42 with the synthetic campus ID. The archive URL and credentials stay on the Django server. The inventory and preview require a scoped radiologist or radiology technologist. CareBridge reconciles the study UID, patient identifier, and accession before inventory or retrieval. Build 50004 pages inventories by 200 entries, supports a series directory and series-specific inventories, and accepts QIDO offsets up to 10,000. The API bounds responses to 8 MiB and applies a five-second socket timeout. An authenticated preview renders one frame per request, with up to 500 previewable frames per instance. The frame count comes from archive metadata, and CareBridge checks study and series ownership before retrieving pixels. Signed reports have a separate workflow and remain accessible when archive configuration is unavailable.

## Local verification

On 13 December 2026, one live archive test passed in 62.54 seconds with Orthanc 1.12.10 and DICOMweb 1.22 from the signed Ubuntu 26.04 package repository. Chrome displayed the authorized preview on the compiled 50003 Web bundle. CareBridge decoded the 32 by 32 pixel JPEG, returned 403 for the other patient, and returned 409 for the conflicting accession. The archive shut down after the test. [Ubuntu Orthanc package](https://packages.ubuntu.com/resolute/orthanc) [Ubuntu DICOMweb package](https://packages.ubuntu.com/resolute/orthanc-dicomweb)

Build 1.6.0+50003 passed the Radiology regression suite as part of the [integration results](INTEGRATION_TEST_RESULTS.md). The live archive test uses a disposable Orthanc and DICOMweb plugin, a fabricated single-frame DICOM image, PostgreSQL, and the compiled Web bundle in Chrome. The fixture sends STOW-RS to Orthanc. CareBridge then exercises QIDO-RS reconciliation and instance inventory, WADO-RS rendered retrieval, and the authorized browser preview.

Set `RIS_TEST_ORTHANC` to the fixture's loopback base URL and `CHROMIUM_EXECUTABLE` to Chrome. Use a disposable local database and the compiled Web build when running this test from `backend`.

```powershell
python -m pytest -q tests/orthanc_radiology.py
```

## Vendor acceptance

Validate a receiving campus's PACS, supported study types, multi-frame transfer syntaxes, modality worklist, production workload and outage behavior, and user access under its approved test plan. The current preview is labeled for training. [DICOM PS3.18 Web Services](https://dicom.nema.org/medical/dicom/current/output/html/part18.html)
