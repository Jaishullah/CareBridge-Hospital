# CareBridge Hospital 1.2 — development release evidence

Verified in the Codex browser workspace on 3 December 2026. This is a synthetic outpatient EHR evaluation build. The original ZIP remained byte-identical. Laboratory 1.1 was not supplied or integrated.

| Check | Observed result |
|---|---|
| Original archive | 197 entries; ZIP integrity passed. SHA-256 a9a87c7e96e97846b63e3418a0ace10303d3410524952b7cc9727c29ce380cff |
| Original backend suite | 39 passed on PostgreSQL 16.2 using fresh test databases |
| Upgrade with data | Installed 1.0.1 migrations, seeded 100 departments/624 doctors, added fictional patient/clinician, completed appointment, history and prescription. Applied ehr.0001. Sorted complete-row fingerprints matched for all 5,256 rows across 32 care, identity and pharmacy_ops tables, including join tables. Infrastructure tables were outside this comparison. |
| 1.2 backend | Django 5.2.20, DRF 3.17.2, PostgreSQL 16.2. 53 tests passed, including all baseline tests. Django checks and migration drift check passed. Test setup exercised fresh installation. |
| EHR regressions | Duplicate encounter start, note required for signing, stale and concurrent writes, released versus draft visibility, correction provenance, scoped prescriptions, longitudinal findings, locked booking assignment, nonclinical roles, wrong campus and patient, consent grant and revoke, CSRF, logout, cache headers. |
| API documentation | Generated and validated docs/openapi.yaml. EHR_ARCHITECTURE.md describes the chart response, clinical payload shapes, scope and export exclusions. |
| FHIR | Official HL7 R4 4.0.1 JSON Schema accepted a representative collection and all six included resource types. API tests checked the corrected observation value, subject reference, consent, revocation and content type. No implementation-guide profile, external receiver, terminology-server or SMART certification testing. |
| Flutter | Flutter 3.38.5. Analysis found no issues. All 23 tests passed, including two EHR widget tests for doctor documentation and patient consent. |
| Web build | Rebuilt release with local Web resources. frontend/build/web/version.json reports 1.2.0 build 3. main.dart.js SHA-256 7609aef7d079d9cdf659af3205d27ace976b48b045ddb0840db7cbc006cdcafb. The compiler warned about a Cupertino icon family absent from the baseline pubspec; EHR actions use Material icons. |
| Signed-in Web workflow | Headless Chromium loaded the compiled release from Django. Browser contexts authenticated through real login/CSRF endpoints, including a doctor TOTP. A doctor opened a real encounter, saved a fictional note and signed it. A different browser context at 390 px opened the patient chart from the dashboard, authorized export, viewed the collection, revoked authorization and received HTTP 403 on a repeat export. Sign-in credentials were supplied through the HTTP login API; keyboard entry on the sign-in screen was outside this check. |
| Android | Shared Flutter source and native session configuration included. Android SDK Manager reported unaccepted licenses for Platform 36, Build Tools 35 and Platform Tools. No 1.2 APK, emulator run or physical-device result. |

## Reproduce the main checks

Use a disposable PostgreSQL database and supply DJANGO_SECRET_KEY and the normal PostgreSQL environment variables. From backend install requirements-test.txt, then run the following.

```sh
python manage.py migrate
python manage.py createcachetable
python manage.py check
python manage.py makemigrations --check --dry-run
pytest -q
python manage.py spectacular --validate --file /tmp/carebridge-schema.yaml
```

From frontend use Flutter 3.38.5 with its corresponding Dart SDK, then run flutter pub get, flutter analyze, flutter test and flutter build web --release --no-web-resources-cdn. For an optional synthetic interactive fixture, follow the top of README.md. The bundled Web release is served at the same origin as the Django API.

The required work before a combined Laboratory/EHR release is in EHR_LAB_MERGE.md. Production deployment, clinical safety review and live patient use remain outside the evidence above.
