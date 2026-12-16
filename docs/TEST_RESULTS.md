# Verification results

See the [current milestone audit and test results](MODERNIZATION_AUDIT.md) for the verified enterprise baseline, campus auditor and recovery changes.

## Baseline

The archived release before the enterprise changes used care migrations through 0003. Reported baseline checks include 15 PostgreSQL-backed pytest cases and six Flutter widget tests. These counts apply to the baseline only.

## Current release

| Check | Observed result |
| --- | --- |
| PostgreSQL 16.2 and Django REST API | 30 pytest tests passed in 7.58 s. The environment emitted one pytest plugin deprecation warning. |
| Database setup | Clean migration succeeded. A previous populated release database also upgraded through care 0005 and pharmacy_ops 0001. The seeded directory contains 100 departments and 624 physicians. |
| Application and API consistency | Django system check reported zero issues. Migration drift check reported no changes. OpenAPI generation and validation succeeded. |
| Stock safety | Tests cover campus permissions, expiry, holds, recalls, FEFO, competing requests, failed allocation rollback, partial issue and request replay, barcode mismatch, manager reversal and quarantining returned stock. |
| Procurement and reporting | Database-backed tests cover purchase approval and receiving, transfers, scoped operational totals, report pagination and authorization. |
| Flutter 3.38.5, Dart 3.10.4 | 11 Flutter tests passed, including mobile and desktop layouts, pharmacy manager and technician workflows, slot navigation and API validation feedback. Dart analysis reported zero issues. |
| Release packaging | Optimized Flutter web build succeeded with CanvasKit assets bundled locally. The archive includes both source and web release. |
| Browser integration | Headless Chrome 158 opened the compiled dashboard as an MFA-authenticated synthetic pharmacy manager, read stock, opened procurement, created a supplier (HTTP 201), and opened the inventory report. Real Django and PostgreSQL were used; no uncaught JavaScript errors were observed on this path. |

## Reproduction and limits

Run `python -m pytest -q` from backend/ against a disposable PostgreSQL service with the project's Django environment. The database account needs permission to create its isolated test database. Run `flutter analyze`, `flutter test` and `flutter build web --release` from frontend/. Exercise a populated prior schema before upgrading a deployed installation. Check authentication, booking, dispensing, reconciliation and transfer behavior using distinct synthetic accounts.

No throughput target, clinical validation, regulatory approval, production security assessment, WCAG conformance certification or hardware compatibility result follows from these suites.


## 11 December 2026 active development checkpoint

The 50001 extraction passed ZIP CRC and byte verification. Active backend source passed Python AST checks. The two historical Laboratory migrations match their source archive, and both merge dependencies exist. PostgreSQL 16.16 authenticated to carebridge_development on 127.0.0.1:55432. Django test and migration results are pending dependency installation. Flutter analysis, Web and Android builds require a compatible SDK. Earlier entries on this page retain their historical scope.

### PostgreSQL and API verification

| Check | Result |
|---|---|
| Pristine build 50001, python -m pytest -q -p no:cacheprovider --disable-warnings | 134 passed in 239.17 seconds |
| Merged source, run-tests.ps1 -Suite backend | 145 passed in 266.74 seconds |
| Django system checks and migration model checks | Passed for both verified migration histories |
| Management command spectacular --validate --fail-on-warn | Passed after renaming the restored Laboratory review input |
| Population check from the baseline database | 3 campuses, 100 departments and 624 doctors |
| Laboratory 6001 backup and restore plus 50001 upgrade | Passed row-preservation checks documented in the [migration report](MASTER_MIGRATION_REPORT.md) |
| Dart parser, dart format --output=none on restored Laboratory files | Parsed three files. This check covers source syntax. |

The original bundled Flutter Web asset version is 50001. A rebuilt Web bundle, full Flutter widget suite and Android APK remain pending. Browser results for the bundled Web assets appear below.

The direct Windows launcher behind the VS Code tasks passed two startup and stop cycles on a dedicated port. It preserved an unrelated listener during the port-conflict test, rejected duplicate starts, served the bundled Flutter Web shell and returned the seeded department count. A subsequent start on port 8000 opened the browser and the app requested its bundled assets, session status and directory data successfully.

The four synthetic API benchmarks passed in 102.96 seconds. The [performance report](PERFORMANCE_VERIFICATION.md) gives latency, sample sizes and dataset details. The bundled public home rendered at a true 390-pixel emulated phone viewport and requested directory data. The document and visual viewport measured 390 pixels, with a matching scroll width.

A follow-up Chrome check verified Flutter home rendering at 360, 390, 768, 1024, 1440 and 1920 CSS pixels. At each tested width the document scroll width matched its visual viewport. The browser used the bundled Web build.

### Bundled Web browser workflows

Playwright 1.66.0 drove the installed Chrome against the bundled build 50001 frontend and current Django backend. Six cases passed in 353.07 seconds across the emergency reception, inpatient, Laboratory, nursing and radiology browser test files. Tests used a disposable PostgreSQL database.

Run python -m pytest -q -p no:cacheprovider tests/browser_emergency.py tests/browser_inpatient.py tests/browser_laboratory.py tests/browser_nursing.py tests/browser_radiology.py from backend with the local database environment and CHROMIUM_EXECUTABLE configured. The browser log is .carebridge/browser-50001-current.log.

## 11 December 2026 emergency board follow-up

| Check | Observed result |
| --- | --- |
| Integrated backend before board changes, `start.py --test backend` | 145 passed on PostgreSQL 16.16. Django checks passed and migration drift was empty. |
| Updated ED backend, `python -m pytest -q -p no:cacheprovider tests/test_emergency.py` | 19 passed in 182.04 seconds. Includes assigned nurse, current bay, historical bay exclusion, overdue filtering, invalid identifiers and campus/role denials. |
| OpenAPI, `spectacular --validate --fail-on-warn` | Passed. The regenerated content matches the checked-in schema. |
| Existing emergency Chrome case, `python -m pytest -q -p no:cacheprovider tests/browser_emergency.py` | 1 passed in 167.18 seconds with the archived Web bundle. The case exercised unidentified arrival. |
| Flutter source | Dart 3.5.3 parsed the changed board source. The installed Flutter 3.24.3 is below the required 3.38.5. Widget execution, Flutter analysis, Web rebuild, and Android build remain open. |

The updated ED test confirms the API uses its own snapshot time for overdue results. The new Flutter widget case covers the filter, refresh, elapsed stay and overdue labels and awaits a compatible SDK.

## 11 December 2026 treatment areas, departures and board indicators

| Check | Observed result |
| --- | --- |
| ED and inpatient suite after exceptional departure updates | 28 passed in 163.52 seconds. |
| Full suite with ED area migration | 148 passed in 177.91 seconds. |
| Populated area migration rehearsal | Passed from emergency 0005 to 0006. Two existing bay rows and their prior fields matched, and a repeated migration preserved the new assignment. |
| Full suite with source-backed board indicators | 149 passed in 186.36 seconds. |
| API and migration checks | Django system check, model drift check and strict OpenAPI validation passed. |

The Flutter source now includes the updated board and departure controls. Application-level Flutter tests and Web and Android artifact status are tracked in the [next actions](NEXT_ACTIONS.md) and [Android status](ANDROID_BUILD_STATUS.md).

## 11 December 2026 development build 50002

| Check | Observed result |
| --- | --- |
| Django and PostgreSQL 16.16 | `python -m pytest -q` passed 155 tests in 113.77 seconds, including ED pharmacy handoff, bedside administration, refusal, independent checks, correction and transfer of diagnostic follow-up. |
| OpenAPI and migrations | `manage.py spectacular --validate --fail-on-warn` and `manage.py makemigrations --check --dry-run` passed. The populated care and nursing migration rehearsal preserved every original field across six tables. |
| Flutter 3.38.5 and Dart 3.10.4 | `flutter analyze --no-pub` reported no issues. `flutter test --no-pub` passed all 49 tests. The native TLS fixture used the installed OpenSSL executable through the test process PATH. |

The upstream Flutter archive did not match its published whole-file SHA-256. The per-entry scan found one damaged Git history pack. The toolchain used the CRC-checked SDK entries and existing metadata for Flutter framework revision `f6ff1529fd6d8af5f706051d9251ac9231c83407` and engine revision `1527ae0ec577a4ef50e65f6fefcfc1326707d9bf`.

| Release platform check | Observed result |
| --- | --- |
| Compiled Web | `flutter build web --no-pub --release --no-web-resources-cdn` completed. The compiled bundle reports `1.6.0+50002` and includes local CanvasKit. |
| Chrome with live Django and PostgreSQL | All eight browser workflows passed across the initial and focused runs. The 50002 Web app recorded an unidentified arrival, verified identifiers and documented a synthetic ED medication administration, and accepted a diagnostic handover and displayed the released result. |
| Clean source extraction | All 155 Django tests passed from independent extraction. The generated OpenAPI matched the source package. |
| Android | Gradle reached app configuration. The licensed Android NDK 28.2.13676358 installation failed after the download connection was aborted. An independent checksum-verified transfer has been attempted. APK generation and device acceptance remain open. |

The release archives include per-file SHA-256 manifests. A separate audit matched all 19 original file hashes and verified the CRCs of the eight original ZIPs.

## 12 December 2026 development build 50003

| Check | Observed result |
| --- | --- |
| Django and PostgreSQL | 161 tests passed in an independent extraction, including six new ED workflow tests. Django system check, migration drift check and strict OpenAPI validation passed. |
| Populated ED migration | Migration `emergency.0007_capacity_and_surge_duty` preserved all original fields across the five rehearsed tables. |
| Flutter 3.38.5 | Flutter analysis reported no issues and all 49 tests passed. The compiled Web bundle reports `1.6.0+50003`. |
| Chrome | All 10 Chrome workflows passed across the complete and focused runs on the final compiled 50003 Web bundle. The focused medication run verified the exact synthetic identifiers and recorded administration. |
| Android | The official Android NDK archive matched the Google repository checksum and was installed. Gradle reached native compilation. Android build and device checks are tracked in the release verification report. |

## 13 December 2026 local interoperability checks

Six HL7 FHIR R4 schema cases passed in 34.53 seconds. The EHR, Laboratory acceptance, and Radiology regression passed 32 tests in 28.63 seconds with FHIR schema validation enabled. The full Django regression passed 166 tests in 140.69 seconds with five added archive boundary cases. A separate live Orthanc and DICOMweb test passed in 62.54 seconds, including the Chrome preview on the compiled 50003 bundle. See [integration test results](INTEGRATION_TEST_RESULTS.md) for the fixtures, commands, and archive evidence.

## 13 December 2026 development build 50004

| Check | Observed result |
| --- | --- |
| Django and PostgreSQL | 170 tests passed with the published FHIR R4 schema. Four additional cases verified the append-only resuscitation timeline, restricted safeguarding access, campus comparison scope, and named cross-campus transfer receipt. |
| Populated upgrade | Source rows matched across the five populated ED tables after applying `emergency.0008_safeguarding_record` and `emergency.0009_campus_transfer`. |
| API contract | Django system checks, migration drift, and strict OpenAPI validation passed. |
| Flutter | Flutter 3.38.5 analysis reported no issues and all 49 tests passed. The compiled Web bundle reports `1.6.0+50004`. |
| Android | Debug APK compilation and APK Signature Scheme v2 verification passed. The application contains ARM64 and x86-64 native code. |


## 13 December 2026 Android build 50004 upgrade

The released Android debug APK passed an in-place upgrade on an isolated Android 14 Desktop emulator (API 34, x86-64). `adb install -r` upgraded the configured build 50003 installation. `adb shell dumpsys package` reported version code 50004. The app reopened and contacted the packaged Django API using the saved endpoint. `adb shell am force-stop` followed by relaunch produced another HTTP 200 from `/api/v1/auth/me/`. The test used `adb reverse` and disposable PostgreSQL. Physical-device acceptance remains open.


## 13 December 2026 portfolio Web build 50005

Flutter 3.38.5 `analyze --no-pub` reported no issues and `flutter test --no-pub` passed all 49 tests. `flutter build web --no-pub --release --no-web-resources-cdn --no-wasm-dry-run --output=build/web-release-50005-final` produced build 50005. On a separate source extraction and disposable PostgreSQL, `pytest -q` passed all 12 Chrome cases in 609.07 seconds, including the existing browser workflows and a desktop run where two fictional physician accounts offered and accepted a handover and opened the released laboratory result.
