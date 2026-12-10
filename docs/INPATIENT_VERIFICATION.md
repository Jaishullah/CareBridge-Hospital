# CareBridge Hospital 1.3 — Inpatient verification

December 4, 2026. Development release for further integration and local acceptance testing with synthetic data. Clinical governance, production operations and device acceptance remain open.

| Check | Result | Coverage |
|---|---|---|
| Frozen 1.2 baseline | 65 Django and 25 Flutter tests passed | Before inpatient changes |
| PostgreSQL 16.2 | 72 Django tests passed | Includes hospital, pharmacy, EHR and seven inpatient regression cases |
| Concurrent requests | Passed two real database races | Two staff requests competed for one bed in assignment and reservation scenarios. Exactly one succeeded in each race. |
| Admission through discharge | Passed with synthetic patients | Requests, waiting, placement, duplicate retry, handover, cross-campus transfer, clinical approval, departure and turnover. See backend/tests/test_inpatient.py for the individual assertions. |
| Migration rehearsal | Restored populated 1.2 PostgreSQL backup and applied the 1.3 migrations, including inpatient.0003_room_maintenance | A synthetic 1.3 room and bed were also carried forward with the default maintenance flag cleared. All 5,311 existing records across 43 hospital, pharmacy, identity and EHR tables retained identical whole-row digests. A repeat migration found nothing pending. |
| Django and OpenAPI | System check, migration drift check and schema validation passed | Contract in docs/openapi.yaml |
| Flutter | 34 tests passed, analysis found no issues | Nine inpatient cases plus 25 baseline cases |
| Web | Release build succeeded | Compiled assets included under frontend/build/web |
| Chromium | Passed at 390 × 844 | Real MFA session established through Django. A bed manager created a bed with keyboard input in Flutter, reloaded the page and verified persistence. Broader clinical journeys were exercised through the API. |
| Android | The SDK manager declined package installation because the SDK licenses were unaccepted. The debug build reported no Android SDK | Source version 1.3.0+20000. APK generation, signing compatibility, in-place upgrade and device operation remain unverified. |

The [requirements audit](INPATIENT_REQUIREMENTS_AUDIT.md) maps the 37 sections to implementation, tests and acceptance limits.

## Local acceptance

Use a disposable PostgreSQL database and synthetic accounts. Follow the README for environment setup. Run Django migrations, then configure the required staff roles and campus links. Use the inpatient workspace to create a ward, room and bed. Open a synthetic encounter as its physician, request admission, have an authorized staff member approve and place the patient, then exercise transfer, handover, discharge and turnover under distinct accounts. Confirm the occupied bed stays unavailable through handover and the departed patient's bed stays unavailable through cleaning and inspection. Review the audit history and verify that housekeeping sees only operational fields. Run pytest from backend, and flutter analyze, flutter test and flutter build web --release from frontend. The additional compiled-Web check is pytest -q tests/browser_inpatient.py and requires Playwright Chromium.

## Limits to sign-off

- Human acceptance is pending for each role on desktop and mobile, assistive technology, and the complete clinical and nursing journey. A mobile browser viewport covers layout only.
- The PostgreSQL transaction lock serializes ADT writers across campuses. Throughput and latency under representative operational load have not been measured. An expired reservation stops blocking placement immediately. Status cleanup is performed on demand.
- Audit events are protected by application permissions. External immutable archival, retention policy and independent review require deployment decisions.
- The receiving operational team can acknowledge a cross-campus transfer. The named source physician retains encounter responsibility. A receiving-physician takeover requires an agreed clinical workflow.
- Completed movement history is retained. Correct an executed transfer through a new authorized movement. Reversing an executed admission or discharge requires a separately validated correction process.
- Laboratory integration, live interoperability, release signing, recovery under real operating conditions and clinical validation remain pending. The package contains synthetic development workflows and carries no approval for real patient care.
