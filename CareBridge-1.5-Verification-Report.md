# CareBridge Hospital 1.5 RIS verification report

December 6, 2026. Development build 1.5.0+40000. All patient, staff, examination and diagnostic text used in verification was synthetic.

| Check | Observed outcome |
|---|---|
| Protected build 30001 baseline | 96 PostgreSQL regression tests passed before development |
| Integrated backend | 103 pytest cases passed with PostgreSQL. System checks clean; no model migration drift |
| Report exchange | Synthetic signed DiagnosticReport output checked against the available R4 JSON Schema during the four modality scenarios. No external receiver or profile certification |
| Concurrency | Two simultaneous requests for overlapping resources yielded one booking and one conflict |
| Scope and safety | Tested wrong identifier, held or absent screening, MR/contrast second review, unauthorized finalization, unreleased and wrong-patient report/PDF access |
| Release and amendments | Compared original, draft amendment and released revision through the patient and physician APIs |
| Upgrade | All 5,315 original application rows matched across 80 tables after the migrations |
| Flutter | Analysis clean. 39 tests passed including radiology worklists at 390 and 1280 logical pixels |
| Browser | Live synthetic MFA session in mobile-width Chromium, order cancellation submitted through compiled Flutter and verified in PostgreSQL |
| Release Web | Built and packaged, including local CanvasKit assets |
| Android | ARM64 debug build attempted. Android SDK missing. No APK, certificate comparison, in-place upgrade or device test |
| PACS | In-process adapter contract tested with unavailable, missing, mismatched and matching responses. No live archive or hardware run |

## Performance sample

300 synthetic orders, one scheduler, shared x86-64 cloud worker, in-process authenticated DRF requests. One warm-up and 20 timed reads per path. First worklist page median 3.41 ms and p95 14.31 ms. Filtered fifth page median 3.42 ms and p95 3.75 ms. These measurements exclude real network latency, image retrieval and representative hospital load.

## Reproduce

From backend with dependencies installed and a disposable PostgreSQL instance, run python manage.py migrate, python manage.py check, python manage.py makemigrations --check --dry-run and pytest -q. Optional CB_FHIR_SCHEMA names a ZIP containing the official R4 fhir.schema.json. After building Flutter Web, set CHROMIUM_EXECUTABLE to an installed Chromium and run pytest -q tests/browser_radiology.py. Run pytest -qs tests/benchmark_radiology.py for the small benchmark. From frontend run flutter analyze, flutter test and flutter build web --release --no-web-resources-cdn.

## Decision

Available for further synthetic integration and local acceptance. The full enterprise brief remains partial. Clinical review, live archive and scanner integration, broader browser/accessibility testing, Android signing/device acceptance and Laboratory merge remain outstanding.
