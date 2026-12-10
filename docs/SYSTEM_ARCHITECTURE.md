# CareBridge system architecture

CareBridge's first release supports a single demonstration hospital with multiple campuses, a searchable directory, patient accounts and capacity-one appointment slots. Flutter Web provides the public and signed-in experience. Django supplies identity, workflow rules, directory data and metrics. PostgreSQL is the system of record. The development project uses synthetic information.

## Request path

| Component | Responsibility | Source |
| --- | --- | --- |
| Flutter Material 3 and GoRouter | Patient navigation, physician and department profiles, booking, account workflows and staff screens | `frontend/lib/app.dart`, `frontend/lib/features/` |
| Riverpod and Dio | Request state, same-origin JSON calls, timeouts, form errors and masked CSRF tokens | `frontend/lib/core/` |
| Django REST Framework | Validation, role and campus scoping, reporting and pagination | `backend/care/` and `backend/pharmacy_ops/` |
| Django identity | Database-backed sessions, privileged authenticator checks and email actions | `backend/identity/`, `backend/config/settings.py` |
| PostgreSQL | Directory relationships, slot capacity, appointment history, audit events and content | `backend/care/models.py` |
| Caddy and Gunicorn | Static Flutter frontend and reverse-proxied API under one origin in Compose | `compose.yaml`, `deploy/` |

A directory search asks Django for one page. The default backend page size is 24 and the cap is 100. Doctor queries join the department and location and derive availability from future unoccupied slots. The browser sends its session cookie to the same origin. Dio requests a CSRF token from the session endpoint for mutations.

## Booking

1. The patient filters physicians, opens a profile and retrieves slots.
2. The frontend submits a slot ID and contact phone. The server obtains the patient identity from the session.
3. The booking service locks the selected slot, checks its start time and checks for an active reservation.
4. Inside the same transaction it saves the appointment, history entry, audit event and patient notification. A competing booking gets a conflict response.
5. A receptionist can confirm a request at their assigned campus. Rescheduling returns an active appointment to Requested. Patients can cancel or reschedule until the configured change cutoff.

## API structure

Paths below are relative to `/api/v1/`. Consult the project's generated schema for individual fields and query parameters.

| Resource | Typical operation |
| --- | --- |
| `auth/me/`, `auth/register/`, `auth/login/`, `auth/logout/` | Establish the session, register, sign in and sign out |
| `departments/`, `doctors/`, `locations/` | Search the public directory or retrieve one record |
| `slots/?doctor=<id>&date=YYYY-MM-DD` | Retrieve a physician's available times |
| `appointments/`, `appointments/<id>/change/` | List scoped bookings, reserve, change status or reschedule |
| `pages/`, `articles/`, `settings/` | Retrieve public content and hospital branding |
| `inquiries/`, `notifications/` | Send a support inquiry or read personal notifications |
| `admin/stats/` | Retrieve role-scoped operational counts |
| `health/` | Check API and database connectivity |

## Design references

Mayo Clinic Rochester groups finding a doctor, requesting an appointment, browsing departments and planning a visit into distinct patient tasks. CareBridge makes physician lookup and booking prominent and keeps visit information accessible through navigation. [Mayo Clinic Rochester patient and visitor guide](https://www.mayoclinic.org/patient-visitor-guide/minnesota)

Shifa International Hospitals surfaces campus selection, a physician finder, patient services and information for international visitors. CareBridge uses location as a directory filter and carries the selected physician into the booking process. Diagnostic-report delivery and clinical record access are future work. [Shifa International Hospitals](https://www.shifa.com.pk/home)

Singapore General Hospital lets patients manage appointments through Health Buddy. CareBridge follows that workflow by keeping booking references, appointment status, rescheduling and cancellation together in the patient dashboard. [Singapore General Hospital appointments](https://www.sgh.com.sg/appointments)

## Deployment and growth

Run locally using the instructions in the root README. The local Python launcher can serve a compiled Flutter app through Django for development. The Compose alternative serves built frontend files through Caddy and sends API requests to Gunicorn. Its default endpoint is for loopback development. Public deployment requires the HTTPS, secret-management and operations work in SECURITY_REQUIREMENTS.md.

Measure directory latency, query plans, database connections and booking conflicts against the intended workload before adding workers. Shared sessions and transactional booking already use the database. A second web worker still shares these records. The seed catalog size measures demonstration coverage only. Traffic capacity requires an independent load test.

English is the initial application locale. Flutter's localization delegates provide a foundation for translated app strings, RTL verification and translated content. Android and iOS also need platform projects, a mobile session/authentication design, device tests and release signing. For heavily indexed public articles, a later Django-rendered HTML or Dart DOM layer could use the same published content API. [Flutter Web FAQ](https://docs.flutter.dev/platform-integration/web/faq)

## Pharmacy and hospital integration

Django records the physician's order against the hospital appointment and fixes its issuing campus. Pharmacy staff interact with the stock ledger, quantified prescription actions and supply operations through separate DRF resources. Reports aggregate records after applying campus scope. Read access alone does not grant permission to approve a purchase or dispense medicine. The browser uses the authenticated account's effective role to decide which controls to offer. The server independently checks every write.

The public and staff applications use the same API. Clients fetch paginated resources when a screen opens; inventory and orders refresh after writes. Do not cache a private response in a shared proxy. PostgreSQL row-level locks and atomic transactions protect affected batches and orders during competing operations.

Future document and laboratory services should introduce their own clinical data models, scoped access and audit trails. An interoperability service can translate explicitly consented clinical resources once governance, terminology and external message contracts are defined. No such external clinical integration is active in this release.
