# 1.4 requirements audit

The reviewed 1.3 foundation contains care (patients, appointments, campuses and pharmacy), identity (MFA/session controls), ehr (encounters, authored entries and nursing relationships), pharmacy_ops (procurement and inventory) and inpatient (wards, beds, stays, placement and transfers). The recovery archive already contained nursing workforce, assessment, medication and Flutter code. Version 1.4 extends that copy. Historical application migrations were retained. Flutter uses the existing Riverpod API client, Dio transport, GoRouter dashboard and Material components. Nursing shares previously implemented patient and clinician identities. Django uses PostgreSQL transactions and DRF scoped reads and explicit command actions.

Recovery ZIP SHA-256: 4b748f30ef9f339312df223c485e16a3cc9dd2e56a1acdb3909100a3bab02b90. Reviewed 1.3 SHA-256: c59e0be318c6e56cc76259878d2c0df658708cdcab4308be2fb8f746280a6a6a.

Android application ID org.carebridge.hospital, minimum SDK 24. Flutter version 1.4.0+30000 exceeds reviewed 1.3 code 20000 and Laboratory 1.1 code 6001. APK signing and update installation require the compatible historical signer and device testing.

| Phase | Area | Status | Evidence or remaining work |
|---|---|---|---|
| 0 | Source protection | Verified | Recovered CRC-tested 1.4 checkpoint. Existing 1.3 package retained. |
| 1 | Domain architecture | Implemented foundation | Django nursing app, existing users, placements and chart entries. |
| 2 | Staff and competencies | Partial | Profiles and expiring privileges; broader professional and campus records pending. |
| 3 | Shift scheduling | Partial | Approval, publication, overlap, attendance, leave and change. Swaps and overtime pending. |
| 4 | Staffing | Partial | Current occupancy and attendance counts, local policies. No validated staffing engine. |
| 5 | Patient assignment | Implemented foundation | Time-bound primary, covering and relief duty. |
| 6 | Dashboard | Partial | Role-aware worklists; cross-module notifications pending. |
| 7 | Nursing chart | Partial | Scoped patient banner, allergies, entries, placement. No live LIS summaries. |
| 8 | Assessment | Partial | Versioned text templates and finalization; validated instruments pending. |
| 9 | Observations | Partial | EHR vitals; advanced trends, device feeds and filtering pending. |
| 10 | Alerts | Partial | Synthetic source-tag rules and physician acknowledgement; no clinical scoring. |
| 11 | Nursing notes | Partial | Draft, finalize and correct; dedicated addendum flow pending. |
| 12 | Care plans | Partial | Writes EHR plans. Full review, reassignment and task-link lifecycle pending. |
| 13 | Handover | Partial | Presentation and explicit acknowledgement; correction lifecycle pending. |
| 14 | Tasks | Partial | Assigned activities and recorded transitions; advanced worklist filters and escalation pending. |
| 15 | eMAR | Implemented training subset | Structured one-time order, dispense reference and distinct outcome. |
| 16 | Dose schedules | Partial | One-time only. PRN and recurring schedules pending. |
| 17 | Safety checks | Requires clinical validation | Five explicit checks; restricted fictional product and allergy gate. |
| 18 | Barcode | Partial | Manual and simulated identifiers, failed-match history; no physical scanner. |
| 19 | Administration | Partial | Actual event with actor and occurrence time; partial administration pending. |
| 20 | Nonadministration | Partial | Separate reasoned statuses; escalation policy pending. |
| 21 | High-alert and controlled | Awaiting policy | Optional independent check demonstrator. Restricted drugs remain unavailable. |
| 22 | Corrections | Implemented foundation | Author request, distinct manager approval, original retained. |
| 23 | Pharmacy | Implemented training subset | Real pharmacy order, dispense, lot and separate nursing event. |
| 24 | Inpatient | Integrated foundation | Actual ward, stay, placement, EHR assignment and transfer. |
| 25 | Laboratory and EHR | Mixed | EHR source integrated. Laboratory typed fixtures only. |
| 26 | Incidents | Partial | Restricted activity, review and closure; corrective action tracking pending. |
| 27 | Analytics | Partial | Scoped point-in-time counts. Period, denominator and trend reports pending. |
| 28 | Flutter interfaces | Partial | Responsive shared workspace; no full calendar or bedside scanner UX. |
| 29 | REST API | Partial | Server-typed actions, scoped lists and chart. Rich sorting and full typed OpenAPI pending. |
| 30 | Database | Implemented foundation | Three additive migrations, atomic commands and unique occurrence outcomes. |
| 31 | Security | Partial | Care-scope and competency checks; independent security review pending. |
| 32 | Audit and signatures | Partial | Command receipts, activity history, author identities. No qualified signature. |
| 33 | Concurrency | Partial | Same-key administration race, conflicting outcomes, task and shift revisions. Full stress matrix pending. |
| 34 | End-to-end scenarios | Partial | Automated API coverage and compiled Web chart check. Complete UI scenario suite pending. |
| 35 | Flutter tests | Partial | Existing regression and assigned-chart widget tests. Exhaustive action and accessibility tests pending. |
| 36 | Performance | Partial | Five serial endpoint timings with tiny fixtures; multi-campus clinical workload pending. |
| 37 | FHIR | Design mapping | No nursing exchange conformance claim. |
| 38 | Quality references | Guidance only | See design references. Local clinical governance outstanding. |
| 39 | Packaging | Partial | Source plus Web and reports. Android build blocked. |
| 40 | Documentation | Implemented milestone | See audit, API, test report, integration plan and limitations. |
| 41 | Acceptance | Partial | Synthetic integration candidate; clinical and hardware acceptance pending. |
| 42 | Milestones | Partial | Working foundation through packaging, with remaining scope recorded by phase. |
