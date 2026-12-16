# CareBridge Hospital 1.6

CareBridge is a hospital operations platform built with Flutter, Django, and PostgreSQL. Its staff workspaces cover emergency care, electronic health records, inpatient care, nursing, laboratory, radiology, and pharmacy.

## Screenshots

The screenshots use fictional records.

**Public homepage** lets visitors search for doctors and specialties, find a campus, and start booking an appointment.

[![CareBridge public homepage with doctor search, an appointment booking button, and hospital specialties](docs/screenshots/public-homepage.png)](docs/screenshots/public-homepage.png)

### Android app

The native Android app was captured on an Android 14 phone emulator using fictional directory and appointment data.

| Home | Doctor directory | Doctor profile |
| --- | --- | --- |
| [![CareBridge on Android with doctor search and appointment booking](docs/screenshots/android-homepage.png)](docs/screenshots/android-homepage.png) | [![Android doctor directory with filters and a cardiology result](docs/screenshots/android-doctor-directory.png)](docs/screenshots/android-doctor-directory.png) | [![Android doctor profile with the next available opening and an appointment request button](docs/screenshots/android-doctor-profile.png)](docs/screenshots/android-doctor-profile.png) |

### Staff workspaces

**Physician workspace** shows a confirmed appointment with actions to open the patient chart, write a prescription, and order laboratory tests.

[![Physician workspace with the module sidebar and a confirmed appointment](docs/screenshots/physician-workspace.png)](docs/screenshots/physician-workspace.png)

| Emergency result follow-up | Pharmacy prescriptions |
| --- | --- |
| [![Emergency workspace with an assigned follow-up and a released laboratory result](docs/screenshots/emergency-result-follow-up.png)](docs/screenshots/emergency-result-follow-up.png) | [![Pharmacy view with a pending fictional prescription and its history action](docs/screenshots/pharmacy-prescription.png)](docs/screenshots/pharmacy-prescription.png) |
| The assigned physician reviews a released lab result after an emergency visit. | The physician checks the status and history of a prescription. |

### Emergency handover walkthrough

A treating physician assigns a pending lab result for follow-up. The receiving physician accepts the handover and reviews the result after it is released.

[Download the walkthrough video (WebM)](docs/screenshots/carebridge-walkthrough.webm?raw=true)

| 1. Offer handover | 2. Open the inbox | 3. Accept the handover | 4. Review the result |
| --- | --- | --- | --- |
| [![Offer diagnostic follow-up to a receiving physician](docs/screenshots/01-send-handover.png)](docs/screenshots/01-send-handover.png) | [![View an incoming handover offer](docs/screenshots/02-handover-inbox.png)](docs/screenshots/02-handover-inbox.png) | [![Accept responsibility for result follow-up](docs/screenshots/03-accept-handover.png)](docs/screenshots/03-accept-handover.png) | [![Read the released laboratory result](docs/screenshots/emergency-result-follow-up.png)](docs/screenshots/emergency-result-follow-up.png) |

**Integrated portfolio build `1.6.0+50005`** for synthetic development. The Emergency result follow-up workspace shows incoming handovers, assigned cases, and released findings. Start with [Windows development](docs/WINDOWS_DEVELOPMENT.md), the [current requirements matrix](docs/MASTER_REQUIREMENTS_MATRIX.md), and the [test results](docs/TEST_RESULTS.md). The [build 50000 verification report](CareBridge-1.6-Verification-Report.md) records historical evidence.

Use the existing Django/PostgreSQL setup below and apply migrations. On a disposable synthetic deployment, provision the existing CareBridge staff accounts and MFA as usual. Run `python manage.py configure_ed_training --help` to grant selected fictional staff a one-day unit appointment, optional demonstration triage entitlement, and named treatment spaces. Use `--area` to group the spaces listed in that command under one treatment area. Open **Emergency department** on the staff dashboard. The training command never sets account passwords.

## Historical release information

# CareBridge Hospital 1.5 — Radiology Information System

Current release: **1.5.0+40001**. Start with [build notes, archive setup and verification](BUILD_40001.md).

## Earlier build 40000

Build 1.5.0+40000 for synthetic integration and local acceptance. Start with [verification](CareBridge-1.5-Verification-Report.md), [API](docs/RIS_API_DOCUMENTATION.md), [role permissions](docs/RIS_PERMISSION_MATRIX.md) and [integration status](CareBridge-1.5-Integration-Plan.md).

Use the existing PostgreSQL backend setup below, install backend requirements, apply all migrations and provision fictional users through the existing account/MFA workflow. A campus admin configures procedures, equipment and modality credentials. A treating doctor requests an examination from an open EHR encounter. The scheduler books it, the technologist records arrival and screening, and the assigned radiologist reviews MR or contrast cases. Completed exams become available for reporting. Patient release is explicit. Browser PDF downloads require the same-origin deployment.

## Historical setup and release notes

# CareBridge Hospital 1.4 — Nursing Management

Current build **1.4.0+30001**. Start with [build notes and verification](BUILD_30001.md). Earlier release instructions follow.

# CareBridge Hospital 1.4 — Nursing Management and eMAR

Development version 1.4.0+30000. Use the synthetic-data release for further integration and local acceptance testing. The Django API, PostgreSQL migrations, Flutter Web build and Android platform source are included. Start with [the test report](CareBridge-1.4-Nursing-Test-Report.md), [phase checklist](docs/CAREBRIDGE_1_4_CHECKLIST.md), [REST API](docs/NURSING_API_DOCUMENTATION.md) and [integration plan](CareBridge-1.4-Integration-Plan.md).

Use the existing local backend setup below and apply all migrations. Eligible staff open Nursing management on the authenticated dashboard. An administrator provisions the training profile and expiring competencies. A ward manager schedules duty, approves and publishes the shift, then assigns a patient after the nurse checks in. Medication administration is disabled by default. The optional NURSING_EMAR_DEMO=1 activates only the fictional training item. Set NURSING_EMAR_SECOND_CHECK=1 to require a second eligible nurse. Use only synthetic data.

## Historical release instructions

# CareBridge Hospital 1.3 — Inpatient Management

Development version 1.3.0+20000 for synthetic integration and local acceptance testing. The Flutter Web release is included. Android source is included.

Start with the [requirements audit](docs/INPATIENT_REQUIREMENTS_AUDIT.md), [inpatient verification report](docs/INPATIENT_VERIFICATION.md), [implementation record](docs/INPATIENT_PLAN.md) and [integration plan](docs/INPATIENT_INTEGRATION.md). The authenticated dashboard provides the inpatient workspace for eligible staff. Use the existing account and MFA setup. Laboratory 1.1 remains a separate release.

## Historical 1.2 EHR instructions


**December 2026 feature freeze.** See the [1.2 freeze verification report](docs/FEATURE_FREEZE.md) for release status, Android versioning and outstanding acceptance checks. Earlier build results below retain their original scope.

Synthetic outpatient EHR development release based on the supplied CareBridge 1.0.1 project. Start with [the 1.2 release evidence](docs/EHR_RELEASE.md), [source audit and API contract](docs/EHR_ARCHITECTURE.md), [master Codex prompt](docs/EHR_MASTER_PROMPT.md) and [Laboratory merge plan](docs/EHR_LAB_MERGE.md). Laboratory 1.1 is under independent development.

**Build 4** includes booked and unscheduled outpatient encounters, nursing worklists, medication reconciliation, local orders, specialist referral handover, private text document versions and a searchable timeline. Physicians and patients can also open **Dashboard → Unscheduled visits**. Nurses use **Assigned patients**; receiving physicians use **Referral inbox**. See [clinical walkthroughs](docs/EHR_CLINICAL_WORKFLOWS.md), [release notes](docs/CAREBRIDGE_1_2_RELEASE_NOTES.md) and [known limitations](docs/KNOWN_LIMITATIONS.md).

### Try the synthetic encounter

In an isolated development database run the ordinary migrations and seed command. Optionally run `python manage.py seed_ehr_training` in **backend** to add a separate fictional campus, clinician, patient and confirmed past appointment. The command refuses existing training names. Set local passwords with `python manage.py changepassword ehr-training-doctor` and `python manage.py changepassword ehr-training-patient`. Enroll the doctor through `python manage.py enroll_mfa ehr-training-doctor`. No default sign-in secret is distributed. If mandatory email verification is enabled, configure test email and verify the patient through the normal identity workflow before the walkthrough.

1. Sign in as the training doctor. In **Dashboard → Appointments**, select **Open patient chart → Open encounter**.
2. Record a clinical note and optional fictional findings. **Sign encounter** releases the documentation. Use **Correct entry** for an attributable correction; use **Signed note addendum** to append new narrative.
3. Sign in as the training patient. Open the same appointment and review the signed record. **Authorize export → View FHIR export** displays a selectable JSON collection. **Revoke export** prevents subsequent generation.
4. To compare medicines, review **Prescription history** and the separately attributed **Reported medication** entries. Earlier signed visits open from the same chart.

The following baseline instructions cover existing hospital, pharmacy and identity workflows. Earlier test reports are historical.

See the [1.0.1 stabilization results and phone checklist](docs/STABILIZATION_AND_PHONE_TEST.md).

See the [baseline milestone audit and test results](docs/MODERNIZATION_AUDIT.md) for the verified enterprise baseline, campus auditor and recovery changes.

A Flutter Web front end, Django REST Framework API and PostgreSQL database for a fictional teaching hospital. Patients search departments, select a physician and request an available appointment slot. Staff work from role-specific dashboards. The app uses Riverpod, GoRouter, Dio, Material 3 and Django session cookies. The public directory and the booking system read from the same database.

## Run in VS Code on Windows

Open the folder containing `start.py`. In VS Code, press **Ctrl+Shift+B** to run **CareBridge: Start**. The task prepares Django, starts the PostgreSQL database if managed by this workspace, checks readiness and opens the compiled Flutter app at **http://127.0.0.1:8000/**. Use **CareBridge: Stop** from **Tasks: Run Task**, or press Ctrl+C in the Start terminal, to stop the server.

The Windows tasks use the Python launcher `py.exe` and require Python 3.10 or newer. If the project-local database is absent, start Docker Desktop or supply an existing synthetic PostgreSQL database. Flutter 3.38.5 or newer is required to rebuild Web assets, run Flutter checks or build Android. See the [Windows setup guide](docs/WINDOWS_DEVELOPMENT.md) for configuration and commands.

### Existing PostgreSQL instead of Docker

Create an empty database and a role that owns it. Set the connection URL in your current terminal, substituting your credentials and port. URL-encode special characters in credentials.

```powershell
$env:DATABASE_URL = 'postgresql://USER:PASSWORD@127.0.0.1:5432/hospital_platform'
py start.py --external-db
```

### Staff and administrator access

No shared administrator password is included. With the same database configuration, use a second terminal:

```powershell
py start.py --create-admin
py start.py --enroll-mfa YOUR_USERNAME
```

Sign in through the Flutter sign-in screen using the enrolled authenticator. Open Django Admin at **http://127.0.0.1:8000/admin/** with the same session. For a separately managed database, retain DATABASE_URL or add --external-db to both commands. See docs/IDENTITY.md for roles, email, enrollment and recovery. Create role-scoped synthetic accounts for staff testing.

## Enterprise pharmacy

Open **My dashboard → Pharmacy**. The seeded project includes three fictional formulary items and two stock batches per item at each of the three demo campuses.

- **Pharmacy technician** — Receive stock, request and receive purchases, and inspect scoped inventory.
- **Pharmacy manager** — Register stores and suppliers, approve a colleague’s purchase request, manage transfers, reconcile stock counts, recall batches and correct dispensing movements.
- **Pharmacist:** A system administrator assigns a registered demo account the Pharmacist role and a campus under Directory management → User accounts. Enroll the account with `py start.py --enroll-mfa USERNAME` and sign in. Use Inventory to receive stock, inspect expiries or hold a batch. Use Prescriptions to verify or decline orders, then dispense verified orders. Stock history shows each batch movement.
- **Physician:** From a confirmed or completed appointment in your own schedule, select Write prescription. Select the formulary item and enter quantity and directions.
- **Patient:** In My dashboard → Pharmacy, view your own prescriptions, pickup campus, review notes and status.
- **Administrator:** Review the prescription queue, inventory and movements within your assigned scope. A system administrator can maintain the formulary in Django Admin.

Full and partial dispensing allocate usable batches in earliest-expiry order. Dashboard counts and seven pharmacy reports read operational records. Insufficient stock rolls back the entire dispense. The workflow uses simulated records. Clinical interaction checking, controlled-drug reconciliation, insurance claims and live prescribing integrations are outside this release.

### All-container alternative

```powershell
py start.py --compose
```

Open **http://localhost:8080/**. This mode builds Flutter inside Docker. For admin setup in this mode run `docker compose exec backend python manage.py createsuperuser` and `docker compose exec backend python manage.py enroll_mfa YOUR_USERNAME`.

## Project map

| Path | Purpose |
| --- | --- |
| frontend/lib | Dart screens, routing, session state, API access and design system |
| backend/care | Directory, appointment scheduling, role-scoped operations and administrative content |
| backend/pharmacy_ops | Stores, suppliers, purchase approval and receipt, and stock transfers |
| backend/identity | MFA enrollment, email verification and password recovery |
| backend/tests | API permissions, patient journey and concurrent booking regression tests |
| docs | Architecture, database relationships, milestones, test evidence and operating instructions |
| deploy | Container images, reverse proxy and HTTPS staging configuration |

Start with the [release checklist](docs/IMPLEMENTATION_CHECKLIST.md), [test results](docs/TEST_RESULTS.md) and [pharmacy workflow guide](docs/PHARMACY_ARCHITECTURE.md). Use synthetic records for the appointment and prescription workflows. Real prescribing, clinical records and billing integrations require dedicated validation and governance.
