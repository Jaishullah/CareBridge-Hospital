# CareBridge Hospital 1.6 — Verification report

**Development build 1.6.0+50000 · 6 December 2026.** Suitable for further integration and local synthetic acceptance testing. Clinical deployment approval remains pending.

| Check | Result |
|---|---|
| Baseline regression | 107 Django/PostgreSQL tests passed on unmodified 1.5 build 40001. |
| Integrated regression | 130 Django/PostgreSQL tests passed on the 1.6 source extracted from the packaged candidate. Django system checks passed and no ungenerated migrations were detected. |
| Concurrent writes | Competing independent bay allocations, same-key arrivals and competing assessments are exercised with independent PostgreSQL connections. |
| Flutter | 45 tests passed across the project. Flutter analysis reported no issues. ED registration form and patient-board tests ran at mobile and desktop widths. |
| Web | Release build succeeded. Compiled metadata reports 1.6.0 and build 50000. Build output includes a Cupertino font warning. |
| Chromium | Four separate integration tests passed against the extracted application: unidentified ED arrival, a laboratory order through patient PDF download, radiology cancellation, and viewing synthetic images from an isolated Orthanc/DICOMweb archive. |
| Android | Flutter debug APK build stopped because the Android platform SDK was unavailable. The installed command-line manager found the packages but declined to install platform 36, build-tools and platform-tools because the SDK license had not been accepted. Android application ID is org.carebridge.hospital and minimum SDK is 24 in source. Code 50000 exceeds baseline 40001 and LIS 6000. APK signing, in-place upgrade and device behavior remain unverified. |

## What was exercised

The ED tests cover temporary identity creation and authorized linking, revision and replay checks, assigned clinician access, triage history, nursing documentation in EHR, observation tasks, procedure and discharge notes, correction of an active disposition, prehospital source attribution, external transfer acceptance, role-based reports and FHIR encounter classification. The inpatient admission test requires receiving ward acknowledgement and checks atomic physical placement and release of the ED bay. The ED laboratory test follows a specimen through collection, receipt, review, release and amendment and verifies release visibility. The ED imaging test checks an assigned physician can request a study and a revoked unit grant blocks a new request.

The first laboratory browser run raced the confirmation dialog on a technician submission. The test now waits for the dialog, targets its confirmation control and waits for closure. The successful run still traverses the UI and verifies a downloaded PDF. Total test counts are project-wide. Full multi-role ED resuscitation, discharge and transfer journeys have not all been exercised in a browser.

## Migration verification

Restored a disposable PostgreSQL backup from 1.5 build 40001 and applied the integrated migrations. Content comparisons preserved 5,259 rows across all 97 original CareBridge application tables examined. A separate rehearsal from Laboratory 1.1 preserved 5,300 rows across all 46 original application tables examined. These are separate upgrades. Combining two independently populated live installations would require identity reconciliation and its own validation. The default Django test suite also created a fresh database. Django reported no pending model changes.

The new migration files are care.0011_alter_user_role, emergency.0001_initial, emergency.0002_visit_nursing_assignment, the preserved laboratory.0001_initial and laboratory.0002_laborder_encounter. The table checks include empty tables and compare counts and content digests using the seeded fictional datasets. Production backup recovery was outside this exercise.

## Performance sample

The synthetic ED benchmark created 600 visit rows for a single unit. Each endpoint ran 21 times on a local x86-64 Linux PostgreSQL host with nine visible logical CPUs. The first read was excluded. Times are end-to-end Django test-client request durations, excluding a physical network. Page one of the board returned 30 rows with a median of 4.06 ms and 95th percentile of 4.72 ms. Page six filtered to priority 2 returned 30 rows with a median of 3.96 ms and 95th percentile of 4.62 ms. These serial readings do not establish multi-user throughput or hospital capacity.

## Acceptance limits

No clinical triage protocol, alert threshold, treatment algorithm or real patient dataset was introduced. Local triage policy, clinical governance, safeguarding, downtime exercises, dedicated ED eMAR, verified delivery to external services, ADT exchange, representative multi-user load, accessibility review and hardware acceptance remain open. See docs/CAREBRIDGE_1_6_CHECKLIST.md for all 40 acceptance criteria and docs/CAREBRIDGE_1_6_IMPLEMENTATION_CHECKLIST.md for all 59 phases.

## Reproduction

Use a disposable PostgreSQL database, install backend/requirements-test.txt, apply migrations and run pytest -q from backend. Use the documented Flutter setup, then run flutter analyze, flutter test and flutter build web --release. Browser cases are explicitly invoked by filename and require a matching compiled Web release, Playwright, Chromium and for the archive case a local Orthanc with its DICOMweb plugin and the synthetic imaging dependencies. Raw verification logs are in docs/verification/.
