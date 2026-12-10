# CareBridge Hospital 1.2 • build 4

The EHR runs inside the existing Django process and shares its PostgreSQL database and session middleware. Flutter Web and Android use the existing Dio client, Riverpod session provider and GoRouter dashboard. The patient and physician use **Unscheduled visits** for an outpatient consultation without a booking. Existing bookings retain their chart link. The physician selects the chart to document, request orders, assign a nurse, reconcile medicines or prepare a document. Signing releases eligible chart information to the patient.

| Boundary | Ownership and join |
|---|---|
| Identity, patient, clinician, facility | care.User, PatientProfile, Doctor and HospitalLocation. CB-prefixed patient references are formatted existing user IDs. Authorization is checked independently of the identifier. |
| Scheduling | care.Appointment and its slot. For booked encounters a unique optional link preserves the appointment and original slot. An accepted VisitRequest creates an independent encounter without either link. |
| EHR | Encounter stores patient, doctor and campus independently of scheduling. Its UUID is the stable clinical identifier. Entry stores typed documentation, correction links, authorship and recording time. Child tables own workflow state. |
| Pharmacy | care.Prescription and pharmacy transaction tables remain authoritative. MedicationReview keeps an immutable snapshot of the visible orders and IDs of immutable reported-use entries for a particular review. |
| Nursing and referrals | An active nursing assignment authorizes just its allowed inputs. A named referral recipient sees a short request and can acknowledge it. Neither relationship opens another clinician's chart. |
| Laboratory | The adapter receives already-authorized metadata, verifies identities and applies release/version rules. The installed provider returns no reports. |
| Delivery | Same-origin Web and Android session transport. Protected text is read via authenticated endpoints. Django checks the relationship on every request. |

Program entry points are backend/ehr/urls.py and frontend/lib/features/account/{ehr,ehr_workflows}.dart. Models, clinical payload validation, object access, order/document/review operations, nursing, referral and intake logic live in separate Python modules. See EHR_DATABASE_DESIGN.md, EHR_API_DOCUMENTATION.md and the permission matrix for the detailed contracts.
