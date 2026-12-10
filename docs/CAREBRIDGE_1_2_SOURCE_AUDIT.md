# Baseline and development checkpoint

| Artifact | Verified identity and scope |
|---|---|
| Uploaded CareBridge 1.0.1 | 197 ZIP entries. SHA-256 a9a87c7e96e97846b63e3418a0ace10303d3410524952b7cc9727c29ce380cff. The source archive remains unchanged. |
| CareBridge 1.2 build 3 | SHA-256 3f617d64c3f939eb260430ba0f01d0eb49f81c68075fdba121aee58a2d1c9ff9. The expanded build began in a separate extraction. Build 3's original analysis and results remain in EHR_BUILD_3_ARCHITECTURE.md and EHR_BUILD_3_EVIDENCE.md. |
| CareBridge 1.2 build 4 | Shared Flutter source, Android platform files, Django care/identity/pharmacy_ops/ehr apps, PostgreSQL migrations, private clinical APIs, compiled Web and verification records. |

The earlier audit traced care.User/PatientProfile to Appointment, AppointmentSlot, Doctor, HospitalLocation, Prescription and the stock/dispensing history. Authentication combines Django sessions, CSRF, native mobile transport and privileged MFA. The original API and Flutter dashboard remain the normal entry points. Historical directory seed counts were reproduced at 100 departments and 624 fictional physicians. Existing booking, pharmacy, identity, lookup and reporting regression tests are included.

At the start of build 4, a booked outpatient chart, signed documentation, consent and limited FHIR export already existed. Missing items addressed here include unbooked intake, nursing assignments, reconciliation snapshots, versioned private text documents, orders/recipient handover, entry withdrawal, clinical search and adapter tests. The combined Laboratory branch was unavailable. No real records, outside health-system accounts or signing keys were used.
