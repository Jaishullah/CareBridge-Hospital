# CareBridge 1.0.1 phone test preparation

This release uses one Flutter frontend for Web and Android and Django REST Framework with PostgreSQL. The seeded directory contains 624 fictional physicians and 100 departments across three campuses. Use fictional accounts and inventory for acceptance testing.

## Starting point and recovery

The starting release was 1.0.0, Flutter build 1 (ARM64 APK version code 2001). The preserved project ZIP has SHA-256 `05c18026038c57bae97dc80890064fad2f25a687eafe42f9eaf042da4fd42550`. Its ARM64 APK has SHA-256 `5d23417a7f29cb18e9e25e48702469503a03a8f7d44bc6e7ad5c2fe0a734fb4a`. Changes were made in a separate directory. The original source and APK remain available as rollback references.

The new build is 1.0.1, Flutter build 2 (ARM64 APK version code 2002). No database migration was added. The application migration heads remain care 0007_booking_request_key, identity 0001_initial and pharmacy_ops 0001_initial. Keep the existing database, application secret and MFA keys during an upgrade. Preserve an operator-owned database backup separately. A project ZIP contains application files and a synthetic seed command. It does not contain an existing installation's data.

## Changes to test

| Workflow | Change | Verification |
|---|---|---|
| Directory maintenance and department pharmacy setup | A campus-filtered department lookup now returns only that campus. Moving a department that has doctors or a department pharmacy returns a validation error. Related writes lock the department while validating its campus. Empty departments can still move. | Three API regressions failed on the previous source and passed on the updated source. |
| Rescheduling and staff schedules | Day boundaries use midnight in the device time zone, converted to UTC, just like public booking. Rescheduling offers a paginated slot selector. | Widget test selects a second-page slot and submits its ID. A compiled web test in the Kabul time zone rescheduled a real synthetic appointment to a second-page slot among 14 available times. Existing API tests cover inclusive and exclusive time bounds. |
| Pharmacy batch selection | Dispensing and transfers request usable batches from the stock endpoint. Inventory browsing still includes restricted stock. | Transfer chooser test checks the query. PostgreSQL tests exercise expiry, recall, hold, shortages, reversals and role checks at write time. |
| Shared staff and patient forms | A tap outside a form cannot accidentally dismiss it. While saving, the form disables text fields, Cancel and back navigation. Receipt quantity validation uses the server's range of 1 to 100,000 units. Loading records has an accessibility label. | Widget test holds a save open and sends Back. Browser test checks an invalid receipt leaves the form open and makes no stock write, then submits six units and checks the ledger. |

## Workspace test results

| Check | Observed result |
|---|---|
| Preserved baseline | 36 Django and 20 Flutter tests passed |
| Stabilized code | 39 Django tests on PostgreSQL 16.2 and 21 Flutter tests passed. Flutter analysis passed. |
| API and data | Django system check, migration consistency and OpenAPI schema validation completed. On an installation with a synthetic booking and stock receipt, the actual launcher upgrade and a separate database restore preserved the complete row contents of six appointment, notification, audit and pharmacy tables. Seed counts were 624 doctors, 100 departments, three campuses and 18 lots. |
| Browser | Release web build ran in headless Chromium at 390 × 844, Asia/Kabul time zone. Directory, profile, keyboard booking, logout, pharmacist dashboard, receipt and ledger checks passed. Browser sign-ins used the same-origin API. |
| Native session | Native Dio against live Django passed patient login, session restoration with a fresh client, CSRF, protected requests, staff TOTP and logout. This host test substitutes the secure-storage channel. Separate transport tests cover untrusted TLS, disconnected requests, lost write acknowledgement and late responses. |
| Security and concurrency | PostgreSQL-backed tests exercised competing bookings, simultaneous stock issues and transfers, partial fills, reversal, audit visibility, role restrictions and patient isolation. |
| Unverified on hardware | Android installation, first launch, keystore persistence, force-stop, system Back, TalkBack, software keyboard, rotation, USB debugging and LAN behavior require a phone. No Android device was attached. Windows and Docker Desktop were not exercised. |

The accompanying delivery report gives the measured APK size, signature, identity and SHA-256.

## Local setup for the later test

1. Extract the project ZIP to a writable folder. Keep its backend, frontend, docs, configuration example and start.py together.
2. Start the local test stack using the README instructions. With Python and Docker Desktop available on Windows, `py start.py` starts the database and serves the prebuilt web app at `http://127.0.0.1:8000/`. The README also describes `--external-db` for an existing PostgreSQL database. The launcher generates local secrets. Preserve them with the installation.
3. Open the local web app and create two fictional patients. Prepare separate role-scoped staff accounts at the appropriate campuses. Use the documented MFA enrollment flow for privileged roles.
4. For a USB-connected test phone, keep the Django server on loopback. After the phone authorizes debugging, `adb reverse tcp:8000 tcp:8000` connects the phone's loopback port to that server. In the APK's **Development server** screen enter `http://127.0.0.1:8000/api/v1/` and tap **Test and connect**. Without the reverse mapping, the phone's loopback address points back to the phone.
5. For a hosted backend, enter its operator-provided HTTPS origin with `/api/v1/` and a trusted certificate. For a permitted private LAN, use the actual private host address, a server bound to that interface, a matching Django allowed host and a firewall restricted to the test device. The default launcher listens on loopback. A public backend URL is not supplied.
6. Install the separate ARM64 debug APK on an Android 7.0+ ARM64 test device. Check the delivery report for certificate compatibility before attempting an update. Use a clean test device if the signer differs. Preserve the previous installation and data.

## On-phone acceptance checklist

Record the phone model, Android version, app version, connection method and the result for each row. Keep passwords, TOTP and personal data out of test notes.

| Check | Expected observation |
|---|---|
| First launch and recovery | Development server prompts for an address. An unreachable server gives a recoverable error. A working endpoint opens the app. |
| Directory and booking | At large text size, search by campus and department, open a profile and book one available slot. Save the reference. |
| Time zones and paging | Find a slot near local midnight. Public booking, the staff schedule and rescheduling agree on its date. A later page can be selected and saved. |
| User handoff | Sign in as patient A, force-stop and reopen. Verify A's visits. Sign out, sign in as B and use Back. A's appointments and prescriptions remain inaccessible. |
| Staff MFA and scope | Sign in as assigned staff. Verify the correct campus. Revoke or expire a synthetic session and check that a protected operation requires a fresh sign-in. |
| Pharmacy | Receive a named lot. Verify a synthetic prescription, issue part of it and reconcile ledger and remaining quantity. Attempt a held, expired or recalled batch. Verify technician and manager actions match their roles. |
| Lost connection | Disconnect during a synthetic write, restore connectivity and inspect the record and ledger before retrying. Record any ambiguous outcome. |
| Accessibility and navigation | Try TalkBack, keyboard Next/Done, Android Back, rotation and increased system text size. Confirm feedback remains readable and a pending save stays visible. |

## Next priorities

Complete the phone checklist first, especially keystore persistence and user handoff. Then repeat interrupted-write testing on a slow private network and verify recovery on the target deployment. Independent accessibility review and operational validation remain open. This cycle establishes software test evidence only.
