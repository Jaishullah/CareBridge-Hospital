# CareBridge Hospital 1.4 Nursing test report

December 5, 2026. Reviewed source version 1.4.0+30000. All clinical records used for verification were fictional.

| Verification | Actual outcome |
|---|---|
| Full Django suite with PostgreSQL 16.2 | 90 passed in 24.00s |
| Django system checks and migration drift | No issues and no ungenerated model changes |
| Populated 1.3 upgrade | 5,315 existing rows in 57 application tables retained identical row data after nursing migrations 0001–0003 |
| Flutter analysis | No issues found |
| Flutter test suite | 37 passed, including nursing charts at 390, 768 and 1280 logical pixels |
| Release Web build | Built successfully, bundled with local CanvasKit resources |
| Mobile-width Chromium | Compiled dashboard with synthetic MFA session, assigned patient chart opened and unknown allergy status displayed |
| Android ARM64 debug build | Build attempted; SDK unavailable. No APK, signing result or device test |
| Performance | Five single-client read benchmarks. Details in docs/NURSING_PERFORMANCE.md |

## Workflow evidence

Django tests exercise scheduling conflicts and stale approvals, duty and role revocation, scoped EHR observations, note finalization and correction, separate doctor order and pharmacy dispense, structured review, manual patient and package matching, discontinued or revised orders, independent verification and entered-in-error requests. Chart access after inpatient transfer is covered. Same-key concurrent administration checks the original outcome is returned to both callers. Different-key conflicting nonadministrations, competing shift and task revisions are also covered. The browser test verifies one reading workflow. Recording medication through the full browser UI and representative load testing remain pending.

## Release and safety limits

The training gate permits only a fictional one-time medication. No physical wristband or medication scanner, clinical scoring system, validated interaction engine, production formulary or controlled medication workflow was tested. Laboratory 1.1 remains independent; seven synthetic contract cases cover absence, release visibility and mismatched context. EHR, pharmacy and reviewed Inpatient 1.3 are present. Version code 30000 follows observed codes 2002, 6001 and 20000. The Android source declares org.carebridge.hospital and minimum API 24. In-place upgrade compatibility still requires a signed APK and certificate comparison. No hardware acceptance or clinical approval is claimed.

## Reproducibility

Use a disposable PostgreSQL database with the backend requirements installed. From backend run `python manage.py check`, `python manage.py makemigrations --check --dry-run` and `pytest -q`. For a compiled Web client served by the project, run `pytest -q tests/browser_nursing.py` with CHROMIUM_EXECUTABLE pointing to an installed Chromium binary. For the serial benchmark run `pytest -qs tests/benchmark_nursing.py`. From frontend run `flutter analyze`, `flutter test` and `flutter build web --release --no-web-resources-cdn`. The tests require synthetic fixtures only.

Release decision: further synthetic integration and local acceptance testing. The master requirements remain partially implemented. See docs/CAREBRIDGE_1_4_CHECKLIST.md.
