# CareBridge Hospital 1.6 acceptance criteria

| # | Acceptance criterion | Build 50000 evidence and limits |
|---:|---|---|
| 1 | Earlier CareBridge releases remain unchanged. | Verified against preserved ZIP checksums. |
| 2 | CareBridge 1.6 is correctly identified. | Verified in pubspec, Android label, Web metadata, About and docs. |
| 3 | Existing authentication works. | Verified by existing authentication regressions and signed-in browser sessions. |
| 4 | Existing EHR records remain available. | Verified by regression and restored database comparisons. |
| 5 | Existing pharmacy functionality remains operational. | Verified through the existing pharmacy regression suite. |
| 6 | Rapid emergency registration works. | Verified via API and mobile-width Chromium. |
| 7 | Temporary patient identification works. | Verified inactive account, unusable password and unique CareBridge identity. |
| 8 | Emergency visits reference correct patients. | Verified patient and encounter match with controlled reconciliation. |
| 9 | Triage documentation is implemented. | Implemented for an explicitly enabled demonstration instrument. Local approval pending. |
| 10 | Triage reassessment preserves history. | Verified original triage events survive reassessment. |
| 11 | Clinical acuity is recorded through authorized workflows. | Verified grant, role and unit controls; clinical policy pending. |
| 12 | ED arrival worklists function. | Board API, Flutter view and pagination implemented. |
| 13 | Treatment-area assignments are transaction-safe. | PostgreSQL transaction and single-space concurrency test passed. |
| 14 | Double allocation is prevented. | Partial unique constraints and competing distinct staff tested. |
| 15 | ED observations use authorized EHR records. | Verified EHR vital and note entries and revoked nursing access. |
| 16 | Physician documentation works. | Existing EHR plus ED-specific procedure and discharge-summary actions. |
| 17 | Nursing documentation works where integrated. | Verified assigned nurse documentation. ED eMAR has a separate open integration. |
| 18 | Clinical orders preserve source-module ownership. | Verified source-owned ED laboratory and imaging order APIs; medication ordering remains in original pharmacy domain. |
| 19 | Specialist consultations are traceable. | Existing EHR referral implementation retained. A complete ED-specific consultation journey is pending. |
| 20 | Ambulance handovers preserve source attribution. | Structured EMS source reference, reporter, reported time and narrative tested. External exchange pending. |
| 21 | Shift handovers record acknowledgement. | Explicit addressed handover and separate receiving acknowledgement tested. |
| 22 | Observation stays are implemented where in scope. | Observation start/end and assigned task completion tested. Dedicated observation unit capacity policy pending. |
| 23 | Disposition decisions are documented. | Verified disposition decision, correction reason and separate physical departure. |
| 24 | ED discharges are controlled. | Clinical choice requires the treating physician. Comprehensive locally approved discharge checklist pending. |
| 25 | Inpatient admission handoffs function where integrated. | Verified inpatient request, approval, receiving acknowledgement, bed placement and atomic ED departure. |
| 26 | Boarding is tracked accurately. | Verified blocked admission keeps the ED placement active. Operational boarding duration uses recorded timestamps. |
| 27 | External transfers preserve history. | Verified facility acceptance is recorded before external departure. Actual external transport untested. |
| 28 | ED locations support cleaning/turnover status. | Vacate-to-turnover and housekeeping release tested. Multi-stage inspection remains open. |
| 29 | Critical communications are traceable. | Recipient-specific internal escalation and acknowledgement exist. Verified external delivery and timing remain open. |
| 30 | Multi-campus permissions are enforced. | Server checks unit and campus. Cross-campus command denial covered. |
| 31 | Cross-patient access is blocked. | Clinical detail and nurse write paths check care relationship and active authorization. Further privacy review pending. |
| 32 | Flutter ED screens use real Django APIs. | Role-aware Flutter dashboard calls Django with session and CSRF handling. Browser-tested temporary arrival. |
| 33 | Database migrations preserve existing records. | Two source-line upgrades rehearsed with disposable PostgreSQL backup and restore. |
| 34 | Relevant automated tests have actually been executed. | See verification report for executed suites and environment. |
| 35 | Flutter Web builds where supported. | Flutter Web release compiled and exercised in Chromium. |
| 36 | Android compatibility is preserved. | Android platform source retained. APK, signing comparison and device verification pending. |
| 37 | Actual previous-module integration status is documented. | See the integration plan for source hashes, tested connections and open interfaces. |
| 38 | Unverified clinical safety dependencies are identified. | See ED_PATIENT_SAFETY_GATES.md and ED_KNOWN_LIMITATIONS.md. |
| 39 | No fabricated clinical decision-making is enabled. | No model or algorithm classifies patients, diagnoses illness or prescribes treatment. |
| 40 | Release documentation reflects the implemented source. | Status covers implemented software, actual tests and pending acceptance. |
