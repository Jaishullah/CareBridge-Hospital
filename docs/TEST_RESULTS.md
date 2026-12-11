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
