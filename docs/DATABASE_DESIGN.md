# Database design

PostgreSQL stores scheduling and directory records under Django migrations. `care.User` extends Django's abstract user and is configured as the authentication model. An optional campus assignment limits the working scope of receptionists and campus administrators. A public physician profile can exist before an administrator associates it with a sign-in account.

## Booking relationships

```mermaid
erDiagram
    Hospital ||--o{ HospitalLocation : operates
    HospitalLocation ||--o{ Department : houses
    Department ||--o{ Doctor : groups
    Doctor ||--o{ AppointmentSlot : offers
    HospitalLocation ||--o{ AppointmentSlot : hosts
    AppointmentSlot ||--o{ Appointment : records
    User ||--o{ Appointment : requests
    Appointment ||--o{ AppointmentStatusHistory : tracks
    User ||--o{ AppointmentStatusHistory : acts
```

A slot can accumulate historical appointments after cancellation. PostgreSQL enforces one active Requested or Confirmed appointment per slot using a conditional unique constraint. Booking and rescheduling use transactions and row locks. Doctor and slot start are unique together. A check requires the end to follow the start. Creation through the slot API also checks overlap while holding the physician row lock. Keep bulk slot importers under equivalent transaction controls.

| Model group | Purpose and invariants |
| --- | --- |
| Hospital, HospitalLocation, Department | The campus participates in staff authorization and the displayed location. Department and location names currently have global uniqueness across the demo. |
| Doctor, Specialty, DoctorSpecialty | Profiles include a primary department, clinical location, language, biography and qualifications. A unique doctor/specialty pair prevents duplicate associations. |
| DoctorAvailability, AppointmentSlot | Weekly time windows and concrete dated visits have separate representations. Date-specific slots drive the booking UI. Weekly templates require explicit slot generation before they create bookable capacity. |
| User, PatientProfile | Staff role and location reside on User. A one-to-one PatientProfile stores profile contact details. A booking captures its submitted contact phone. |
| Appointment, AppointmentStatusHistory | A UUID provides a reference. Access requires an authenticated, authorized user. History retains the actor, status transition, timestamp and slot. |
| Notification, AuditEvent | Patients receive operational messages. Audit events record actor, action, object identifiers, campus and time. Database administrator access remains a separate trust boundary. |
| Page, Article, SiteSetting | Unique slugs identify public content. Publication controls visibility. Settings include branding, contact details and the patient change cutoff in hours. |
| ContactInquiry | Receives a name, email, message and optional account link. Use fictitious contact information during evaluation. |
| Authenticator, VerifiedAddress | A one-to-one authenticator stores an encrypted secret, last accepted counter and revision. A separate record can mark an email address verified. |

## Query behavior

Foreign keys provide lookup indexes. Further indexed fields include doctor name, department group, slot start, appointment status and audit creation time. The directory uses related-object joins and a subquery on future open slots for availability. Protected foreign keys preserve links used by historical bookings. Schedule date filters use Django's configured application time zone; stored date-time fields are timezone-aware.

## Changes and restore

Generate and inspect migrations during development. Apply migrations using `python manage.py migrate` against the designated PostgreSQL database. Use separate database credentials for test, staging and production. Before schema changes, create a PostgreSQL custom-format backup and restore it to an isolated database. Verify row counts, constraints and a representative appointment history before promoting a migration.

## Pharmacy relationships and migration sequence

| Records | Invariant used by the application |
| --- | --- |
| Medicine, PharmacyLot | A medicine is identified by a unique code. A nonblank barcode must be unique. Each lot holds an integral balance in that medicine's unit. Central lots are unique per campus, medicine and batch; satellite lots are unique per store, medicine and batch. |
| Store, Supplier | A store belongs to a campus; a department store may link to its department. A campus has at most one central store. Supplier names are unique within their campus. |
| Prescription, PrescriptionAction | Each prescription references an appointment, prescriber, issuing campus and medicine. Dispensed quantity cannot exceed the ordered quantity. Each action retains the actor, timestamp and optional retry reference. |
| PharmacyEvent, BatchRecall | Each movement belongs to a lot. An issue references a prescription; a reversal references one issue exactly once. A recall identity identifies campus, medicine and batch. |
| Purchase, Transfer | Purchases link a supplier, medicine, campus, quantity and workflow actors. Transfers link a source lot and destination store. Unique requester and request-key pairs identify retries. Both workflows require positive quantities. |

Care migration 0004 reconstructs prior prescription actions from stored review and issue records. It checks that an existing completed issue reconciles with its order and aborts on inconsistent history. Investigate discrepant synthetic data in a copy before retrying. Pharmacy operations migration 0001 introduces stores, suppliers, purchases and transfers. Care migration 0005 depends on both branches and converts lot identity to store-aware uniqueness. Existing lots keep a null store, representing the campus central pharmacy. For upgrade evidence, see TEST_RESULTS.md. Take a restorable database backup before release migration.
