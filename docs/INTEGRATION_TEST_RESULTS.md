# Integration test results

Build 1.6.0+50003, 13 December 2026, Asia/Kabul.

| Verification | Observed result |
| --- | --- |
| FHIR R4 structural checks on disposable PostgreSQL | Six cases passed in 34.53 seconds. EHR consented export, Laboratory released collection, and Radiology DX, CT, MR, and US report export passed. |
| EHR, Laboratory acceptance, and Radiology regression | 32 tests passed in 28.63 seconds with FHIR schema validation enabled. |
| Full Django regression | 166 tests passed in 140.69 seconds with the FHIR schema enabled. Five added cases covered ambiguous archive matches, timeouts, oversized replies, campus and credential scope, and session expiry. |
| Live DICOMweb archive | One test passed in 62.54 seconds with Orthanc 1.12.10, DICOMweb 1.22, and Chrome on the compiled 50003 Web bundle. See the [archive result](RIS_PACS_DICOM_INTEGRATION.md). |
| Platform and prior release baseline | See [test results](TEST_RESULTS.md) for the 161 Django, 49 Flutter, and 10 Chrome checks and [Android build status](ANDROID_BUILD_STATUS.md) for Android verification. |

Set `CB_FHIR_SCHEMA` to the published HL7 4.0.1 schema ZIP and make `jsonschema` available in the backend test environment. The ZIP used here has SHA-256 `75E5560DA3CF503895A44C8CA7AF17A83B4CCA6C2CB5BA1883D2AEC0D1CB5AC6`. [HL7 FHIR R4 schema downloads](https://hl7.org/fhir/R4/downloads.html)

Run the focused schema cases from `backend` against a disposable local PostgreSQL database.

```powershell
python -m pytest -q tests/test_ehr.py::test_chart_lifecycle tests/test_lab_acceptance.py::test_local_exchange_collection_resolves_released_references tests/test_radiology.py::test_reporting_chain
```

The module regression command used the same database isolation and schema.

```powershell
python -m pytest -q tests/test_ehr.py tests/test_lab_acceptance.py tests/test_radiology.py
```

See [interoperability status](INTEROPERABILITY_STATUS.md) for partner verification, [hardware acceptance](HARDWARE_ACCEPTANCE.md) for the equipment inventory and cases, and [clinical validation](CLINICAL_VALIDATION_REQUIRED.md) for the institutional review.
