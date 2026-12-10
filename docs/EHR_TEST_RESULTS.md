# CareBridge Hospital 1.2 EHR test report • build 4

**December 2026 feature freeze.** See the [current verification report](FEATURE_FREEZE.md) for release status, Android versioning and outstanding acceptance checks. Earlier build results below retain their original scope.

| Check | Observed result |
|---|---|
| Django/PostgreSQL | 65 passed, 0 failed, 0 skipped. All original hospital and pharmacy regression tests included. |
| Flutter analysis and tests | No analyzer issues. 25 tests passed, 0 failed, 0 skipped. Two new widget cases exercise phone-width medication review with the displayed snapshot and patient-only document controls. |
| Migration and data preservation | Fresh installation, direct upgrade, populated build 3 backfill and pg_dump/pg_restore rehearsal. 32 baseline tables and 5,256 rows compared by full-row fingerprints. |
| Signed-in Web | Compiled release served from Django; real session/CSRF login plus doctor TOTP. A doctor opened the booked encounter and signed a note. Browser automation asserted exact saved text. The patient opened the signed chart at 390 px, saw the released text document, authorized and viewed FHIR export, revoked authorization and received 403 on a later export. The private document was excluded. Document and medication-review fixture creation used authenticated HTTP calls. |
| Clinical and security workflows | Unscheduled intake without a booking, nurse expiry/revocation/closure/campus change, specialist minimal handover, stale reconciliation digest, correction/withdrawal, upload validation, document access, concurrent chart edits, order retries, duplicate payload conflict, simulated laboratory mismatches, CSRF and logout covered in backend tests. |
| FHIR | Representative exported collection checked with the official R4 JSON Schema, including paired blood pressure. External receiver/profile certification remains pending. |
| Performance | 30 timed requests each for chart and timeline, zero errors. See EHR_PERFORMANCE_RESULTS.md for dataset, percentiles and excluded costs. |
| Android and clinical validation | Release Web compiled; Android SDK unavailable. Physical device, Keystore, clinical acceptance, regulatory validation and live Laboratory 1.1 integration remain pending. |

## Reproduction

Use a disposable PostgreSQL DB with the project's normal Django settings. From backend use python manage.py migrate, python manage.py createcachetable, python manage.py check, python manage.py makemigrations --check --dry-run, python manage.py spectacular --validate --file ../docs/openapi.yaml and pytest -q. Development dependencies are in requirements-test.txt. From frontend use flutter pub get, flutter analyze --no-pub, flutter test --no-pub and flutter build web --release --no-pub --no-web-resources-cdn with Flutter 3.38.5.

For the optional benchmark, seed a synthetic doctor linked to a staff account and run python manage.py shell -v 0 < verification/benchmark_ehr.py against a disposable database that permits testserver. The driver rolls back its synthetic load. For the optional browser journey, run verification/browser_ehr.py in an environment with Playwright, Chromium and pyotp, against a freshly seeded disposable EHR training booking and the served compiled Web app. Set EHR_TEST_ORIGIN, EHR_TEST_BOOKING, EHR_TEST_DOCTOR_PASSWORD, EHR_TEST_PATIENT_PASSWORD and EHR_TEST_DOCTOR_TOTP to that test fixture; EHR_TEST_CHROMIUM optionally points to the browser executable. Keep these values outside source control. Browser execution signs the synthetic note and changes the test encounter's consent.
