# EHR relationships and migration heads

```mermaid
erDiagram
    User ||--o{ Encounter : patient
    Doctor ||--o{ Encounter : responsible
    HospitalLocation ||--o{ Encounter : owns
    Appointment o|--o| Encounter : schedules
    VisitRequest o|--o| Encounter : opens
    Encounter ||--o{ Entry : documents
    Entry ||--o| EntryWithdrawal : withdraws
    Encounter ||--o{ ClinicalOrder : requests
    ClinicalOrder ||--o{ OrderEvent : tracks
    Encounter ||--o{ ClinicalDocument : contains
    Encounter ||--o{ MedicationReview : reconciles
    Encounter ||--o{ NursingAssignment : delegates
    Encounter ||--o{ ExportDecision : authorizes
```

The original care branch ends at 0007_booking_request_key. Build 4 adds care.0008_alter_user_role. EHR 0001 creates clinical entries, encounters and export decisions. EHR 0002 adds orders, events, medication review and private documents. EHR 0003 adds revocable nursing assignments. EHR 0004 introduces encounter identity and unscheduled intake, copies the patient, physician and campus from every historical booking, then enforces non-null foreign keys. EHR 0005 adds the specialist recipient to an order. EHR 0006 adds entry withdrawals. The identity and pharmacy_ops migration graphs are retained.

There is one encounter per booked appointment, one encounter per accepted intake request, and one child per corrected entry or revised document. Orders are unique by encounter and request key. Intake requests are unique by patient and request key. PostgreSQL row locks serialize competing writes. Cross-entity patient/campus consistency is enforced in the write services; direct database access requires separate administrative controls.
