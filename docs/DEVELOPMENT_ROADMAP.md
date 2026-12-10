# Development roadmap and milestone handoff

This roadmap tracks the enterprise upgrade against the archived pharmacy release. Executed verification and remaining evidence belong in TEST_RESULTS.md.

| Phase | Implementation and files | Acceptance or next work |
| --- | --- | --- |
| 1. Audit | Baseline inspected across Flutter, Django, PostgreSQL and deployment. Findings recorded in PROJECT_AUDIT.md. | Compare current suite results with the archived baseline. |
| 2. Foundation and security | care/views.py, care/pharmacy.py and identity/middleware.py implement scoped lookups, specialized pharmacy roles and controls for authenticated responses. | Exercise role and campus boundaries and retest recovery in staging. |
| 3. Hospital experience | Flutter public and dashboard components expose physician lookup, availability, appointments, reception contact searches and role-specific navigation. | Verify mobile navigation, error, empty and loading states and keyboard access. |
| 4. Inventory | PharmacyLot, BatchRecall, Store and PharmacyEvent represent balances, restrictions, receiving and transfers. Database migrations preserve central lot identity. | Compare opening and closing counts and test stock movement during competing requests. |
| 5. Dispensing | PrescriptionAction, quantified dispensing and one-to-one reversal references support review, partial quantities, corrections and history. | Test lifecycle transitions and review physical issue and return procedures with pharmacists. |
| 6. Operations | pharmacy_ops records suppliers, purchase approvals and receipts; care/pharmacy_reports.py calculates dashboard measures and seven reports. Basic barcode equality is available on dispensing. | Rehearse procurement, transfer acceptance, scanner input and reconciliation using synthetic stock. |
| 7. Hospital integration | Prescriptions reference the encounter, patient, prescribing doctor, campus and medicine; read scope follows the participant's role. | Inspect a complete appointment-to-issue journey across patient, prescriber and pharmacy roles. |
| 8. Verification | Pytest exercises PostgreSQL behavior; Flutter tests exercise interface behavior. See TEST_RESULTS.md for the exact coverage and release build. | Measure representative load, test restoration and accessibility, and document target-environment evidence. |
| 9. Release handoff | Audit, system, database, pharmacy, API, security and verification documents are included. | Obtain clinical, operational and privacy review before using real information. |

## Subsequent modules

Prioritize remaining core issues from the audit and verification report before extending the clinical record. Define encounter ownership, consent, provenance and retention before introducing EHR documents or lab results. A later phase can add radiology and inpatient ward workflows, billing and insurance contracts, patient reports, telemedicine and versioned HL7 FHIR adapters. Multi-hospital operation requires a hospital-level isolation policy and migration rehearsal beyond the current multi-campus design. Administrative AI assistance requires task-specific evaluations and human oversight.
