# Master requirements matrix

This register retains each source statement, list item or table row for traceability. Source lines and PDF page locations identify the controlling text. Review includes determining which historical clauses still apply under the December 2026 master brief.

Use evidence links as each item is verified. A source entry or historical result alone does not establish current acceptance.

## Current status by workflow

The review applies to the 1.6.0+50004 development checkpoint. It includes corrections to departure records, ED observation plans and trends, consultation escalation, temporary bay capacity and surge duty. The baseline and current evidence are recorded in [test results](TEST_RESULTS.md) and the [local interoperability checks](INTEGRATION_TEST_RESULTS.md). The numbered master brief sections below refer to the enterprise brief supplied for this review.

| Master brief | Module | Status | Implementation and evidence | Remaining acceptance |
|---|---|---|---|---|
| 9 | Hospital and identity | Partially implemented | Directory, appointments, reception, session/MFA and campus scope are covered by `test_patient_journey.py`, `test_identity.py` and `test_campus_auditor.py`. The prior seed verification counted 3 campuses, 100 departments and 624 doctors. | Full multi-role outpatient journey and portal review. |
| 10 | Pharmacy | Partially implemented | PostgreSQL tests cover pharmacy stock, partial dispensing, reversals, reports and procurement through `test_pharmacy*.py`. | Clinical pharmacy policy and production prescribing acceptance. Synthetic ED prescriptions use the existing stock ledger and retain the ED visit link. |
| 11 | Laboratory | Partially implemented | The original LIS and encounter link are present. Restored custody, worklists, equipment history, quality incidents, optional policy windows and unavailable-result handling have API tests. Both populated upgrade paths preserved the compared rows. | The rebuilt Web bundle includes the restored screens. Complete the broader laboratory journeys and authorized analyzer and external LIS acceptance. |
| 12, 20 | EHR and patient portal | Partially implemented | EHR tests cover encounter intake, revisions, orders, clinical document scope and withdrawal. Released Laboratory and radiology reports are available through existing patient workflows. | Cross-module visit history, discharge and follow-up acceptance, plus review of portal consent and disclosure policies. |
| 13 | Inpatient | Partially implemented | `test_inpatient.py` covers bed reservation, placement, nursing handover, transfers, discharge and turnover. ED boarding tests exercise ward acknowledgement before physical admission. | Clinical takeover and populated cross-campus journey acceptance. |
| 14 | Nursing | Partially implemented | `test_nursing.py` covers assignments, bedside verification, inpatient eMAR and corrections, finite courses and competing writes. | Clinical ED eMAR acceptance, approved wall-clock and PRN policies, workforce swaps and outstanding reporting workflows. The synthetic ED path covers verified administration, refusal, independent checks and reviewed corrections. |
| 15 | Radiology | Partially implemented | `test_radiology.py` covers scheduling, report release, screening and archive authorization. The compiled 50003 Web build displayed a synthetic preview from a live loopback Orthanc. Additional tests verified archive scope and failure behavior. | New-build order-to-report browser acceptance, larger and multi-frame studies, durable external delivery, and authorized modality acceptance. |
| 16 | Emergency | Partially implemented | ED tests cover temporary identity correction, physician coverage, triage history, admission and discharge gates, and genuine Laboratory result release. The board supports treatment-area and nurse filtering and source-backed diagnostic, consultation and assigned observation-task indicators. Exceptional departure records preserve prior decisions and expose a scoped physician follow-up list. | Build 50004 locally verified the resuscitation timeline, restricted safeguarding foundation, scoped campus comparison, and authorized campus handover through receipt. Remaining areas include wider multi-role acceptance, institutional safeguarding policy, clinical triage approval, and operational acceptance across campuses. Build 50003 adds audited departure corrections, EHR observation series, named observation plans, escalation of overdue consultations, time-limited capacity and surge duties, and aggregate occupancy and workload reporting. |
| 17, 21, 22 | Shared services, migrations and API | Partially implemented | Laboratory 6001 and Emergency 50001 migration rehearsals matched prior row fingerprints. A populated rehearsal preserved six pharmacy and eMAR tables through the 50002 upgrade. The generated OpenAPI schema passed strict validation. | Other standalone populated upgrade paths, broader role-boundary journeys, and outage and retry evidence across modules. |
| 19, 27, 29, 33, 41, 42 | Build and verification | Development Web build verified | Flutter 3.38.5 analysis passed, all 49 Flutter tests passed, and the release Web bundle reports 1.6.0+50003. See the verification report for the current Chrome and Android results. | Physical Android behavior and remaining cross-module performance, recovery and accessibility acceptance. |
| 23, 25, 38 | External acceptance | Requires external integration and clinical approval | The consented EHR bundle, released Laboratory collection and four signed Radiology reports passed the published FHIR R4 schema. The live synthetic Orthanc workflow passed. See [interoperability status](INTEROPERABILITY_STATUS.md). | Authorized partner exchange, [equipment testing](HARDWARE_ACCEPTANCE.md), independent security review and [clinical approval](CLINICAL_VALIDATION_REQUIRED.md). |

## CB01 Master development prompt

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB01-0001 | L1 | MASTER DEVELOPMENT PROMPT CAREBRIDGE HOSPITAL COMPLETE ENTERPRISE SYSTEM DEVELOPMENT, INTEGRATION, TESTING AND OPTIMIZATION | Pending individual verification |
| CB01-0002 | L7 | 1. YOUR ROLE AND MISSION | Pending individual verification |
| CB01-0003 | L10 | Act as an expert multidisciplinary engineering team: | Pending individual verification |
| CB01-0004 | L12 | - Principal Software Architect | Pending individual verification |
| CB01-0005 | L13 | - Senior Flutter and Dart Developer | Pending individual verification |
| CB01-0006 | L14 | - Senior Django REST Framework Developer | Pending individual verification |
| CB01-0007 | L15 | - PostgreSQL Database Architect | Pending individual verification |
| CB01-0008 | L16 | - Healthcare Information Systems Architect | Pending individual verification |
| CB01-0009 | L17 | - Healthcare Interoperability Engineer | Pending individual verification |
| CB01-0010 | L18 | - Android Application Developer | Pending individual verification |
| CB01-0011 | L19 | - Windows Development Specialist | Pending individual verification |
| CB01-0012 | L20 | - Cybersecurity Engineer | Pending individual verification |
| CB01-0013 | L21 | - DevOps Engineer | Pending individual verification |
| CB01-0014 | L22 | - Software Quality Assurance Engineer | Pending individual verification |
| CB01-0015 | L23 | - Performance and Scalability Engineer | Pending individual verification |
| CB01-0016 | L24 | - Professional UI/UX Designer | Pending individual verification |
| CB01-0017 | L25 | - Healthcare Informatics Specialist | Pending individual verification |
| CB01-0018 | L27 | Your mission is to transform my existing CareBridge Hospital project into a highly advanced, reliable, professional and internationally competitive integrated hospital management system. | Pending individual verification |
| CB01-0019 | L32 | Perform actual coding, integration, debugging, testing, optimization and packaging. | Pending individual verification |
| CB01-0020 | L35 | Do not only provide recommendations or plans. | Pending individual verification |
| CB01-0021 | L38 | 2. PROJECT FILES | Pending individual verification |
| CB01-0022 | L41 | I have provided the following project archives: | Pending individual verification |
| CB01-0023 | L43 | 1. CareBridge-1.0.1-Project (1).zip | Pending individual verification |
| CB01-0024 | L44 | 2. CareBridge-1.1-Project(1).zip | Pending individual verification |
| CB01-0025 | L45 | 3. CareBridge-1.2-EHR-Project.zip | Pending individual verification |
| CB01-0026 | L46 | 4. CareBridge-1.2-EHR-Project (1).zip | Pending individual verification |
| CB01-0027 | L47 | 5. CareBridge-1.2-EHR-Feature-Freeze.zip | Pending individual verification |
| CB01-0028 | L48 | 6. CareBridge-1.3-Inpatient-Reviewed.zip | Pending individual verification |
| CB01-0029 | L49 | 7. CareBridge-1.4-Nursing-30001.zip | Pending individual verification |
| CB01-0030 | L50 | 8. CareBridge-1.5-Radiology-40001.zip | Pending individual verification |
| CB01-0031 | L51 | 9. CareBridge-1.6-Emergency-50001.zip | Pending individual verification |
| CB01-0032 | L53 | Requirements and documentation: | Pending individual verification |
| CB01-0033 | L55 | 10. CareBridge-1.1-Requirements-Audit.md | Pending individual verification |
| CB01-0034 | L56 | 11. CareBridge-1.1-Test-Report(1).md | Pending individual verification |
| CB01-0035 | L57 | 12. Pasted text(9)(1).txt | Pending individual verification |
| CB01-0036 | L58 | 13. Pasted text(8)(1).txt | Pending individual verification |
| CB01-0037 | L59 | 14. CareBridge-1.2-Freeze-Verification.md | Pending individual verification |
| CB01-0038 | L60 | 15. CareBridge-1.3-Requirements-Audit.md | Pending individual verification |
| CB01-0039 | L61 | 16. CareBridge-1.4-Completion-Prompt.pdf | Pending individual verification |
| CB01-0040 | L62 | 17. CareBridge-1.5-Remaining-Work-Prompt.pdf | Pending individual verification |
| CB01-0041 | L63 | 18. CareBridge-1.6-Integration-Plan.md | Pending individual verification |
| CB01-0042 | L64 | 19. CareBridge-1.6-Emergency-Gap-Report.pdf | Pending individual verification |
| CB01-0043 | L65 | 20. CareBridge-1.6-Remaining-Work-50001.pdf | Pending individual verification |
| CB01-0044 | L67 | Read every available document completely. Inspect the source code inside every relevant archive. | Pending individual verification |
| CB01-0045 | L70 | Treat all supplied requirements documents as additional mandatory requirements for this assignment. | Pending individual verification |
| CB01-0046 | L73 | Create a requirement-by-requirement checklist so that no supplied requirement is silently omitted. | Pending individual verification |
| CB01-0047 | L76 | If any file is unavailable, identify it accurately. | Pending individual verification |
| CB01-0048 | L79 | 3. PROJECT VERSION AND BASELINE | Pending individual verification |
| CB01-0049 | L82 | CareBridge development history: | Pending individual verification |
| CB01-0050 | L84 | 1.0.1 - Hospital and Pharmacy Foundation 1.1 - Laboratory Information System 1.2 - Electronic Health Records 1.3 - Inpatient Management 1.4 - Nursing Management 1.5 - Radiology Management 1.6 - Emergency Department | Pending individual verification |
| CB01-0051 | L92 | Use CareBridge-1.6-Emergency-50001.zip as the initial candidate for the latest integrated baseline. | Pending individual verification |
| CB01-0052 | L95 | Verify its actual source, migration graph, version metadata and included functionality. | Pending individual verification |
| CB01-0053 | L98 | Do not blindly combine all ZIP archives. | Pending individual verification |
| CB01-0054 | L100 | Compare historical versions with the latest source and restore any missing or broken functionality. | Pending individual verification |
| CB01-0055 | L103 | The final result must contain all existing hospital and clinical modules in one integrated application. | Pending individual verification |
| CB01-0056 | L106 | Keep the 1.6 development line unless a different release version is explicitly authorized. | Pending individual verification |
| CB01-0057 | L110 | 4. PRESERVE ALL ORIGINAL FILES | Pending individual verification |
| CB01-0058 | L113 | Before modifying anything: | Pending individual verification |
| CB01-0059 | L115 | - Calculate SHA-256 hashes of all archives. | Verified in [source audit](MASTER_SOURCE_AUDIT.md) |
| CB01-0060 | L116 | - Verify archive integrity. | Verified in [source audit](MASTER_SOURCE_AUDIT.md) |
| CB01-0061 | L117 | - Detect duplicate archives. | Pending individual verification |
| CB01-0062 | L118 | - Preserve original files unchanged. | Pending individual verification |
| CB01-0063 | L119 | - Create an independent working directory. | Verified in [implementation progress](IMPLEMENTATION_PROGRESS.md) |
| CB01-0064 | L120 | - Preserve existing user modifications. | Pending individual verification |
| CB01-0065 | L121 | - Inspect Git status. | Verified in [implementation progress](IMPLEMENTATION_PROGRESS.md) |
| CB01-0066 | L122 | - Preserve historical migrations. | Pending individual verification |
| CB01-0067 | L123 | - Create recoverable checkpoints. | Pending individual verification |
| CB01-0068 | L124 | - Preserve existing database records. | Pending individual verification |
| CB01-0069 | L125 | - Preserve previous API contracts where possible. | Pending individual verification |
| CB01-0070 | L127 | Never delete existing data or reset migrations merely to resolve an implementation problem. | Pending individual verification |
| CB01-0071 | L130 | Never overwrite earlier project versions. | Pending individual verification |
| CB01-0072 | L133 | 5. DEVELOPMENT ENVIRONMENT | Pending individual verification |
| CB01-0073 | L136 | I am now developing locally using VS Code on Windows. | Pending individual verification |
| CB01-0074 | L138 | Inspect my available environment: | Pending individual verification |
| CB01-0075 | L140 | - Windows version and architecture | Pending individual verification |
| CB01-0076 | L141 | - Python | Pending individual verification |
| CB01-0077 | L142 | - Flutter | Pending individual verification |
| CB01-0078 | L143 | - Dart | Pending individual verification |
| CB01-0079 | L144 | - PostgreSQL | Pending individual verification |
| CB01-0080 | L145 | - Git | Pending individual verification |
| CB01-0081 | L146 | - Java JDK | Pending individual verification |
| CB01-0082 | L147 | - Android SDK | Pending individual verification |
| CB01-0083 | L148 | - Gradle | Pending individual verification |
| CB01-0084 | L149 | - Chrome | Pending individual verification |
| CB01-0085 | L150 | - Microsoft Edge | Pending individual verification |
| CB01-0086 | L151 | - Docker, if available | Pending individual verification |
| CB01-0087 | L152 | - Available disk storage | Pending individual verification |
| CB01-0088 | L153 | - Available network ports | Pending individual verification |
| CB01-0089 | L155 | Install missing project dependencies when authorized. | Pending individual verification |
| CB01-0090 | L157 | Prefer existing compatible installations. | Pending individual verification |
| CB01-0091 | L159 | Avoid unnecessary disk consumption, particularly on the C drive. | Pending individual verification |
| CB01-0092 | L162 | Create a reliable local development environment. | Pending individual verification |
| CB01-0093 | L164 | Configure: | Pending individual verification |
| CB01-0094 | L166 | - Python virtual environment | Pending individual verification |
| CB01-0095 | L167 | - PostgreSQL development database | Pending individual verification |
| CB01-0096 | L168 | - Separate testing database | Pending individual verification |
| CB01-0097 | L169 | - Django backend | Pending individual verification |
| CB01-0098 | L170 | - Flutter frontend | Pending individual verification |
| CB01-0099 | L171 | - Environment variables | Pending individual verification |
| CB01-0100 | L172 | - Development dependencies | Pending individual verification |
| CB01-0101 | L173 | - Browser testing environment | Pending individual verification |
| CB01-0102 | L174 | - Android build environment | Pending individual verification |
| CB01-0103 | L176 | Use synthetic patient data only. | Pending individual verification |
| CB01-0104 | L178 | Do not expose development services publicly. | Pending individual verification |
| CB01-0105 | L181 | 6. MANDATORY TECHNOLOGY STACK | Pending individual verification |
| CB01-0106 | L184 | Preserve: | Pending individual verification |
| CB01-0107 | L186 | Frontend: | Pending individual verification |
| CB01-0108 | L187 | - Flutter | Pending individual verification |
| CB01-0109 | L188 | - Dart | Pending individual verification |
| CB01-0110 | L189 | - Riverpod | Pending individual verification |
| CB01-0111 | L190 | - GoRouter | Pending individual verification |
| CB01-0112 | L191 | - Dio | Pending individual verification |
| CB01-0113 | L192 | - Material 3 | Pending individual verification |
| CB01-0114 | L193 | - Flutter Web | Pending individual verification |
| CB01-0115 | L194 | - Flutter Android | Pending individual verification |
| CB01-0116 | L196 | Backend: | Pending individual verification |
| CB01-0117 | L197 | - Python | Pending individual verification |
| CB01-0118 | L198 | - Django | Pending individual verification |
| CB01-0119 | L199 | - Django REST Framework | Pending individual verification |
| CB01-0120 | L200 | - Django ORM | Pending individual verification |
| CB01-0121 | L202 | Database: | Pending individual verification |
| CB01-0122 | L203 | - PostgreSQL | Pending individual verification |
| CB01-0123 | L205 | Testing: | Pending individual verification |
| CB01-0124 | L206 | - Pytest | Pending individual verification |
| CB01-0125 | L207 | - Pytest-Django | Pending individual verification |
| CB01-0126 | L208 | - Flutter tests | Pending individual verification |
| CB01-0127 | L209 | - Playwright | Pending individual verification |
| CB01-0128 | L210 | - Chromium | Pending individual verification |
| CB01-0129 | L211 | - PostgreSQL integration tests | 145 backend tests passed in [test results](TEST_RESULTS.md) |
| CB01-0130 | L213 | Interoperability: | Pending individual verification |
| CB01-0131 | L214 | - HL7 FHIR R4 | Pending individual verification |
| CB01-0132 | L215 | - HL7 ADT | Pending individual verification |
| CB01-0133 | L216 | - DICOM | Pending individual verification |
| CB01-0134 | L217 | - DICOMweb | Pending individual verification |
| CB01-0135 | L218 | - Orthanc where applicable | Pending individual verification |
| CB01-0136 | L220 | Do not replace the existing technology stack. | Pending individual verification |
| CB01-0137 | L222 | Maintain a modular monolithic architecture unless a demonstrated engineering requirement justifies a different architecture. | Pending individual verification |
| CB01-0138 | L227 | 7. COMPLETE SOURCE CODE AUDIT | Pending individual verification |
| CB01-0139 | L230 | Inspect every relevant part of the project: | Pending individual verification |
| CB01-0140 | L232 | - README.md | Pending individual verification |
| CB01-0141 | L233 | - AGENTS.md | Pending individual verification |
| CB01-0142 | L234 | - Dependencies | Pending individual verification |
| CB01-0143 | L235 | - Backend applications | Pending individual verification |
| CB01-0144 | L236 | - Database models | Pending individual verification |
| CB01-0145 | L237 | - Migrations | Pending individual verification |
| CB01-0146 | L238 | - Serializers | Pending individual verification |
| CB01-0147 | L239 | - API endpoints | Pending individual verification |
| CB01-0148 | L240 | - Permissions | Pending individual verification |
| CB01-0149 | L241 | - Services | Pending individual verification |
| CB01-0150 | L242 | - Authentication | Pending individual verification |
| CB01-0151 | L243 | - Flutter screens | Pending individual verification |
| CB01-0152 | L244 | - Flutter widgets | Pending individual verification |
| CB01-0153 | L245 | - Navigation | Pending individual verification |
| CB01-0154 | L246 | - State management | Pending individual verification |
| CB01-0155 | L247 | - API repositories | Pending individual verification |
| CB01-0156 | L248 | - Android configuration | Pending individual verification |
| CB01-0157 | L249 | - Build configuration | Pending individual verification |
| CB01-0158 | L250 | - Existing tests | Pending individual verification |
| CB01-0159 | L251 | - Documentation | Pending individual verification |
| CB01-0160 | L252 | - Deployment configuration | Pending individual verification |
| CB01-0161 | L254 | Identify: | Pending individual verification |
| CB01-0162 | L256 | - Completed functionality | Pending individual verification |
| CB01-0163 | L257 | - Missing functionality | Pending individual verification |
| CB01-0164 | L258 | - Partially implemented functionality | Pending individual verification |
| CB01-0165 | L259 | - Broken functionality | Pending individual verification |
| CB01-0166 | L260 | - Duplicate functionality | Pending individual verification |
| CB01-0167 | L261 | - Hardcoded data | Pending individual verification |
| CB01-0168 | L262 | - Fake dashboard actions | Pending individual verification |
| CB01-0169 | L263 | - Security vulnerabilities | Pending individual verification |
| CB01-0170 | L264 | - Performance bottlenecks | Pending individual verification |
| CB01-0171 | L265 | - Database inconsistencies | Pending individual verification |
| CB01-0172 | L266 | - Integration problems | Pending individual verification |
| CB01-0173 | L267 | - UI/UX problems | Pending individual verification |
| CB01-0174 | L268 | - Missing tests | Pending individual verification |
| CB01-0175 | L269 | - Architectural weaknesses | Pending individual verification |
| CB01-0176 | L271 | Create a complete requirements traceability matrix. | Pending individual verification |
| CB01-0177 | L273 | Do not stop after completing the audit. Immediately proceed with actual implementation. | Pending individual verification |
| CB01-0178 | L277 | 8. WINDOWS AND VS CODE STARTUP | Pending individual verification |
| CB01-0179 | L280 | Make the entire project easy to run in VS Code. | Pending individual verification |
| CB01-0180 | L282 | Create or improve: | Pending individual verification |
| CB01-0181 | L284 | - setup-dev.ps1 | Pending individual verification |
| CB01-0182 | L285 | - start-dev.ps1 | Pending individual verification |
| CB01-0183 | L286 | - stop-dev.ps1 | Pending individual verification |
| CB01-0184 | L287 | - run-tests.ps1 | Pending individual verification |
| CB01-0185 | L288 | - build-web.ps1 | Pending individual verification |
| CB01-0186 | L289 | - build-android.ps1 | Pending individual verification |
| CB01-0187 | L290 | - verify-environment.ps1 | Pending individual verification |
| CB01-0188 | L291 | - .env.example | Pending individual verification |
| CB01-0189 | L292 | - .vscode/tasks.json | Pending individual verification |
| CB01-0190 | L293 | - .vscode/launch.json | Pending individual verification |
| CB01-0191 | L295 | Reuse existing equivalent scripts where possible. | Pending individual verification |
| CB01-0192 | L297 | Provide a one-click VS Code task that: | Pending individual verification |
| CB01-0193 | L299 | 1. Checks required dependencies. | Pending individual verification |
| CB01-0194 | L300 | 2. Checks PostgreSQL. | Pending individual verification |
| CB01-0195 | L301 | 3. Checks configuration. | Pending individual verification |
| CB01-0196 | L302 | 4. Applies authorized development migrations. | Pending individual verification |
| CB01-0197 | L303 | 5. Starts Django. | Verified in [test results](TEST_RESULTS.md) |
| CB01-0198 | L304 | 6. Verifies backend readiness. | Verified in [test results](TEST_RESULTS.md) |
| CB01-0199 | L305 | 7. Starts Flutter. | Bundled Web runtime verified in [test results](TEST_RESULTS.md) |
| CB01-0200 | L306 | 8. Opens the correct application URL. | Verified in [test results](TEST_RESULTS.md) |
| CB01-0201 | L307 | 9. Displays useful logs. | Pending individual verification |
| CB01-0202 | L308 | 10. Reports understandable errors. | Pending individual verification |
| CB01-0203 | L310 | Prevent duplicate processes, repeated browser tabs, port conflicts and infinite reload loops. | Pending individual verification |
| CB01-0204 | L313 | Verify clean shutdown and successful restart. | Pending individual verification |
| CB01-0205 | L316 | 9. ORIGINAL HOSPITAL MANAGEMENT SYSTEM | Pending individual verification |
| CB01-0206 | L319 | Preserve, verify and improve: | Pending individual verification |
| CB01-0207 | L321 | - Patient registration | Pending individual verification |
| CB01-0208 | L322 | - Patient profiles | Pending individual verification |
| CB01-0209 | L323 | - Patient authentication | Pending individual verification |
| CB01-0210 | L324 | - Doctor profiles | Pending individual verification |
| CB01-0211 | L325 | - Doctor directory | Pending individual verification |
| CB01-0212 | L326 | - Doctor search | Pending individual verification |
| CB01-0213 | L327 | - Appointment booking | Pending individual verification |
| CB01-0214 | L328 | - Appointment rescheduling | Pending individual verification |
| CB01-0215 | L329 | - Appointment cancellation | Pending individual verification |
| CB01-0216 | L330 | - Receptionist dashboard | Pending individual verification |
| CB01-0217 | L331 | - Administrator dashboard | Pending individual verification |
| CB01-0218 | L332 | - Doctor dashboard | Pending individual verification |
| CB01-0219 | L333 | - Patient dashboard | Pending individual verification |
| CB01-0220 | L334 | - Hospital departments | Pending individual verification |
| CB01-0221 | L335 | - Hospital campuses | Pending individual verification |
| CB01-0222 | L336 | - Staff management | Pending individual verification |
| CB01-0223 | L337 | - Role-based permissions | Pending individual verification |
| CB01-0224 | L338 | - Multi-campus permissions | Pending individual verification |
| CB01-0225 | L339 | - Secure sessions | Pending individual verification |
| CB01-0226 | L340 | - Privileged MFA | Pending individual verification |
| CB01-0227 | L341 | - Notifications | Pending individual verification |
| CB01-0228 | L342 | - Audit history | Pending individual verification |
| CB01-0229 | L344 | Historical documentation describes: | Pending individual verification |
| CB01-0230 | L346 | - Three hospital campuses | Pending individual verification |
| CB01-0231 | L347 | - 100 fictional departments | Pending individual verification |
| CB01-0232 | L348 | - 624 fictional doctors | Pending individual verification |
| CB01-0233 | L350 | Verify these against actual source and database fixtures rather than hardcoding these statistics. | Pending individual verification |
| CB01-0234 | L354 | 10. COMPLETE PHARMACY MANAGEMENT | Pending individual verification |
| CB01-0235 | L357 | Preserve and complete: | Pending individual verification |
| CB01-0236 | L359 | - Medicine catalog | Pending individual verification |
| CB01-0237 | L360 | - Medicine inventory | Pending individual verification |
| CB01-0238 | L361 | - Medicine batches | Pending individual verification |
| CB01-0239 | L362 | - Lot identifiers | Pending individual verification |
| CB01-0240 | L363 | - Expiry tracking | Pending individual verification |
| CB01-0241 | L364 | - Stock reservations | Pending individual verification |
| CB01-0242 | L365 | - Prescriptions | Pending individual verification |
| CB01-0243 | L366 | - Pharmacist review | Pending individual verification |
| CB01-0244 | L367 | - Full dispensing | Pending individual verification |
| CB01-0245 | L368 | - Partial dispensing | Pending individual verification |
| CB01-0246 | L369 | - Dispensing reversals | Pending individual verification |
| CB01-0247 | L370 | - Procurement | Pending individual verification |
| CB01-0248 | L371 | - Suppliers | Pending individual verification |
| CB01-0249 | L372 | - Stock transfers | Pending individual verification |
| CB01-0250 | L373 | - Inventory adjustments | Pending individual verification |
| CB01-0251 | L374 | - Quarantine | Pending individual verification |
| CB01-0252 | L375 | - Recalls | Pending individual verification |
| CB01-0253 | L376 | - Stock movement history | Pending individual verification |
| CB01-0254 | L377 | - Multi-campus inventory | Pending individual verification |
| CB01-0255 | L378 | - Pharmacy analytics | Pending individual verification |
| CB01-0256 | L380 | Prevent: | Pending individual verification |
| CB01-0257 | L382 | - Duplicate dispensing | Pending individual verification |
| CB01-0258 | L383 | - Negative stock | Pending individual verification |
| CB01-0259 | L384 | - Unauthorized modifications | Pending individual verification |
| CB01-0260 | L385 | - Incorrect batch associations | Pending individual verification |
| CB01-0261 | L386 | - Inconsistent transaction histories | Pending individual verification |
| CB01-0262 | L388 | Integrate pharmacy with EHR, nursing, inpatient and emergency workflows. | Pending individual verification |
| CB01-0263 | L391 | Medication ordering, dispensing and administration must remain distinct clinical events. | Pending individual verification |
| CB01-0264 | L394 | Do not introduce autonomous prescribing. | Pending individual verification |
| CB01-0265 | L397 | 11. LABORATORY INFORMATION SYSTEM | Pending individual verification |
| CB01-0266 | L400 | Read all Laboratory 1.1 requirements and reports. | Pending individual verification |
| CB01-0267 | L402 | Verify that the actual Laboratory 1.1 source is correctly integrated into the latest project. | Pending individual verification |
| CB01-0268 | L405 | Complete: | Pending individual verification |
| CB01-0269 | L407 | - Laboratory catalog | Pending individual verification |
| CB01-0270 | L408 | - Test categories | Pending individual verification |
| CB01-0271 | L409 | - Test panels | Pending individual verification |
| CB01-0272 | L410 | - Laboratory departments | Pending individual verification |
| CB01-0273 | L411 | - Laboratory locations | Pending individual verification |
| CB01-0274 | L412 | - Doctor laboratory orders | Pending individual verification |
| CB01-0275 | L413 | - Encounter-linked orders | Pending individual verification |
| CB01-0276 | L414 | - Specimen collection | Pending individual verification |
| CB01-0277 | L415 | - Patient identification | Pending individual verification |
| CB01-0278 | L416 | - Accession numbers | Pending individual verification |
| CB01-0279 | L417 | - Barcode labels | Pending individual verification |
| CB01-0280 | L418 | - Specimen tracking | Pending individual verification |
| CB01-0281 | L419 | - Chain of custody | Pending individual verification |
| CB01-0282 | L420 | - Specimen rejection | Pending individual verification |
| CB01-0283 | L421 | - Recollection | Pending individual verification |
| CB01-0284 | L422 | - Cross-campus specimen transfers | Pending individual verification |
| CB01-0285 | L423 | - Technician dashboards | Pending individual verification |
| CB01-0286 | L424 | - Laboratory worklists | Pending individual verification |
| CB01-0287 | L425 | - Structured result entry | Pending individual verification |
| CB01-0288 | L426 | - Quality-control records | Pending individual verification |
| CB01-0289 | L427 | - QC expiry enforcement | Pending individual verification |
| CB01-0290 | L428 | - Equipment management | Pending individual verification |
| CB01-0291 | L429 | - Maintenance records | Pending individual verification |
| CB01-0292 | L430 | - Corrective actions | Pending individual verification |
| CB01-0293 | L431 | - Result review | Pending individual verification |
| CB01-0294 | L432 | - Report approval | Pending individual verification |
| CB01-0295 | L433 | - Report release | Pending individual verification |
| CB01-0296 | L434 | - Versioned report amendments | Pending individual verification |
| CB01-0297 | L435 | - Critical-result communication | Pending individual verification |
| CB01-0298 | L436 | - Acknowledgements | Pending individual verification |
| CB01-0299 | L437 | - Escalations | Pending individual verification |
| CB01-0300 | L438 | - Secure PDF reports | Pending individual verification |
| CB01-0301 | L439 | - Patient laboratory portal | Pending individual verification |
| CB01-0302 | L440 | - Laboratory analytics | Pending individual verification |
| CB01-0303 | L441 | - CSV exports | Pending individual verification |
| CB01-0304 | L442 | - FHIR R4 mappings | Pending individual verification |
| CB01-0305 | L444 | Integrate released laboratory results with EHR, nursing, radiology and emergency workflows. | Pending individual verification |
| CB01-0306 | L447 | Ensure unreleased results remain protected. | Pending individual verification |
| CB01-0307 | L449 | Verify the existing care.0011 and laboratory.0002 migration reconciliation against actual source. | Pending individual verification |
| CB01-0308 | L452 | Do not duplicate laboratory models. | Pending individual verification |
| CB01-0309 | L454 | Prepare interfaces for physical laboratory analyzers, barcode scanners and label printers. | Pending individual verification |
| CB01-0310 | L457 | Use synthetic testing when hardware is unavailable. | Pending individual verification |
| CB01-0311 | L460 | 12. ELECTRONIC HEALTH RECORDS | Pending individual verification |
| CB01-0312 | L463 | Read the complete original EHR master prompt. | Pending individual verification |
| CB01-0313 | L465 | Implement or preserve: | Pending individual verification |
| CB01-0314 | L467 | - Central patient clinical chart | Pending individual verification |
| CB01-0315 | L468 | - Patient medical record identifiers | Pending individual verification |
| CB01-0316 | L469 | - Medical history | Pending individual verification |
| CB01-0317 | L470 | - Surgical history | Pending individual verification |
| CB01-0318 | L471 | - Family history | Pending individual verification |
| CB01-0319 | L472 | - Social history | Pending individual verification |
| CB01-0320 | L473 | - Allergies | Pending individual verification |
| CB01-0321 | L474 | - Medication history | Pending individual verification |
| CB01-0322 | L475 | - Diagnoses | Pending individual verification |
| CB01-0323 | L476 | - Clinical problem lists | Pending individual verification |
| CB01-0324 | L477 | - Clinical encounters | Pending individual verification |
| CB01-0325 | L478 | - Encounter participants | Pending individual verification |
| CB01-0326 | L479 | - Encounter history | Pending individual verification |
| CB01-0327 | L480 | - Vital signs | Pending individual verification |
| CB01-0328 | L481 | - Clinical observations | Pending individual verification |
| CB01-0329 | L482 | - Observation trends | Pending individual verification |
| CB01-0330 | L483 | - Clinical notes | Pending individual verification |
| CB01-0331 | L484 | - Draft documentation | Pending individual verification |
| CB01-0332 | L485 | - Finalized documentation | Pending individual verification |
| CB01-0333 | L486 | - Clinician sign-off | Pending individual verification |
| CB01-0334 | L487 | - Addenda | Pending individual verification |
| CB01-0335 | L488 | - Revision history | Pending individual verification |
| CB01-0336 | L489 | - Entered-in-error workflows | Pending individual verification |
| CB01-0337 | L490 | - Medication reconciliation | Pending individual verification |
| CB01-0338 | L491 | - Clinical orders | Pending individual verification |
| CB01-0339 | L492 | - Care plans | Pending individual verification |
| CB01-0340 | L493 | - Clinical goals | Pending individual verification |
| CB01-0341 | L494 | - Referrals | Pending individual verification |
| CB01-0342 | L495 | - Handovers | Pending individual verification |
| CB01-0343 | L496 | - Clinical documents | Pending individual verification |
| CB01-0344 | L497 | - Secure document downloads | Pending individual verification |
| CB01-0345 | L498 | - Patient consent | Pending individual verification |
| CB01-0346 | L499 | - Consent revocation | Pending individual verification |
| CB01-0347 | L500 | - Clinical access grants | Pending individual verification |
| CB01-0348 | L501 | - Clinical audit history | Pending individual verification |
| CB01-0349 | L502 | - Authorized patient portal | Pending individual verification |
| CB01-0350 | L504 | Integrate laboratory, pharmacy, nursing, radiology, inpatient and emergency records into the patient chart. | Pending individual verification |
| CB01-0351 | L507 | Preserve original clinical authorship. | Pending individual verification |
| CB01-0352 | L509 | Do not silently overwrite finalized records. | Pending individual verification |
| CB01-0353 | L511 | Do not equate unknown allergies with no known allergies. | Pending individual verification |
| CB01-0354 | L514 | Keep emergency break-glass access restricted until appropriate institutional policies exist. | Pending individual verification |
| CB01-0355 | L518 | 13. INPATIENT MANAGEMENT | Pending individual verification |
| CB01-0356 | L521 | Complete: | Pending individual verification |
| CB01-0357 | L523 | - Ward management | Pending individual verification |
| CB01-0358 | L524 | - Room management | Pending individual verification |
| CB01-0359 | L525 | - Bed management | Pending individual verification |
| CB01-0360 | L526 | - Room maintenance | Pending individual verification |
| CB01-0361 | L527 | - Bed maintenance | Pending individual verification |
| CB01-0362 | L528 | - Bed restrictions | Pending individual verification |
| CB01-0363 | L529 | - Bed availability | Pending individual verification |
| CB01-0364 | L530 | - Admission requests | Pending individual verification |
| CB01-0365 | L531 | - Admission approvals | Pending individual verification |
| CB01-0366 | L532 | - Waiting lists | Pending individual verification |
| CB01-0367 | L533 | - Bed reservations | Pending individual verification |
| CB01-0368 | L534 | - Reservation expiration | Pending individual verification |
| CB01-0369 | L535 | - Patient placement | Pending individual verification |
| CB01-0370 | L536 | - Inpatient stays | Pending individual verification |
| CB01-0371 | L537 | - Nursing assignments | Pending individual verification |
| CB01-0372 | L538 | - Patient transfers | Pending individual verification |
| CB01-0373 | L539 | - Cross-campus transfers | Pending individual verification |
| CB01-0374 | L540 | - Clinical handovers | Pending individual verification |
| CB01-0375 | L541 | - Receiving acknowledgements | Pending individual verification |
| CB01-0376 | L542 | - Discharge planning | Pending individual verification |
| CB01-0377 | L543 | - Discharge authorization | Pending individual verification |
| CB01-0378 | L544 | - Actual departure | Pending individual verification |
| CB01-0379 | L545 | - Bed cleaning | Pending individual verification |
| CB01-0380 | L546 | - Bed inspection | Pending individual verification |
| CB01-0381 | L547 | - Bed turnover | Pending individual verification |
| CB01-0382 | L548 | - Historical occupancy | Pending individual verification |
| CB01-0383 | L549 | - Inpatient analytics | Pending individual verification |
| CB01-0384 | L551 | Prevent two patients from being assigned the same bed through concurrent requests. | Pending individual verification |
| CB01-0385 | L554 | Verify transactional reservations and transfers. | Pending individual verification |
| CB01-0386 | L556 | Protect clinical information from unauthorized housekeeping and operational staff. | Pending individual verification |
| CB01-0387 | L559 | Implement explicit clinical responsibility transfer. | Pending individual verification |
| CB01-0388 | L561 | Integrate with emergency, EHR and nursing. | Pending individual verification |
| CB01-0389 | L564 | 14. NURSING MANAGEMENT | Pending individual verification |
| CB01-0390 | L567 | Read the Nursing 1.4 completion requirements. | Pending individual verification |
| CB01-0391 | L569 | Complete: | Pending individual verification |
| CB01-0392 | L571 | - Nursing dashboards | Pending individual verification |
| CB01-0393 | L572 | - Assigned patients | Pending individual verification |
| CB01-0394 | L573 | - Shift worklists | Pending individual verification |
| CB01-0395 | L574 | - Nursing assessments | Pending individual verification |
| CB01-0396 | L575 | - Nursing observations | Pending individual verification |
| CB01-0397 | L576 | - Nursing documentation | Pending individual verification |
| CB01-0398 | L577 | - Nursing handovers | Pending individual verification |
| CB01-0399 | L578 | - Care-plan activities | Pending individual verification |
| CB01-0400 | L579 | - Task management | Pending individual verification |
| CB01-0401 | L580 | - Task priorities | Pending individual verification |
| CB01-0402 | L581 | - Escalation | Pending individual verification |
| CB01-0403 | L582 | - Medication due lists | Pending individual verification |
| CB01-0404 | L583 | - Transfer workflows | Pending individual verification |
| CB01-0405 | L584 | - Discharge workflows | Pending individual verification |
| CB01-0406 | L585 | - Nursing incidents | Pending individual verification |
| CB01-0407 | L586 | - Corrective actions | Pending individual verification |
| CB01-0408 | L587 | - Safety reporting | Pending individual verification |
| CB01-0409 | L589 | Complete electronic medication administration record functionality: | Pending individual verification |
| CB01-0410 | L592 | - Authorized medication orders | Pending individual verification |
| CB01-0411 | L593 | - Scheduled doses | Pending individual verification |
| CB01-0412 | L594 | - Actual administration | Pending individual verification |
| CB01-0413 | L595 | - Patient identity verification | Pending individual verification |
| CB01-0414 | L596 | - Medicine verification | Pending individual verification |
| CB01-0415 | L597 | - Allergy visibility | Pending individual verification |
| CB01-0416 | L598 | - Medicine batch verification | Pending individual verification |
| CB01-0417 | L599 | - Medication route | Pending individual verification |
| CB01-0418 | L600 | - Scheduled time | Pending individual verification |
| CB01-0419 | L601 | - Actual administration time | Pending individual verification |
| CB01-0420 | L602 | - Recorded time | Pending individual verification |
| CB01-0421 | L603 | - Refusal | Pending individual verification |
| CB01-0422 | L604 | - Omission | Pending individual verification |
| CB01-0423 | L605 | - Partial administration | Pending individual verification |
| CB01-0424 | L606 | - Medication waste | Pending individual verification |
| CB01-0425 | L607 | - Delayed-dose follow-up | Pending individual verification |
| CB01-0426 | L608 | - Second-checker workflows | Pending individual verification |
| CB01-0427 | L609 | - Authorized corrections | Pending individual verification |
| CB01-0428 | L611 | Test: | Pending individual verification |
| CB01-0429 | L613 | - Duplicate submissions | Pending individual verification |
| CB01-0430 | L614 | - Lost server responses | Pending individual verification |
| CB01-0431 | L615 | - Medication discontinuation | Pending individual verification |
| CB01-0432 | L616 | - Medication holds | Pending individual verification |
| CB01-0433 | L617 | - Schedule revisions | Pending individual verification |
| CB01-0434 | L618 | - Timezone boundaries | Pending individual verification |
| CB01-0435 | L619 | - Daylight-saving transitions | Pending individual verification |
| CB01-0436 | L620 | - Missing medicine supply | Pending individual verification |
| CB01-0437 | L621 | - Reversed dispensing | Pending individual verification |
| CB01-0438 | L622 | - Session expiration | Pending individual verification |
| CB01-0439 | L623 | - Patient transfers | Pending individual verification |
| CB01-0440 | L625 | Never infer medication instructions from free text or automatically repeat a missed dose. | Pending individual verification |
| CB01-0441 | L628 | Restrict clinical dosing policies until reviewed. | Pending individual verification |
| CB01-0442 | L630 | Complete nursing workforce management: | Pending individual verification |
| CB01-0443 | L632 | - Qualifications | Pending individual verification |
| CB01-0444 | L633 | - Competencies | Pending individual verification |
| CB01-0445 | L634 | - Training history | Pending individual verification |
| CB01-0446 | L635 | - Availability | Pending individual verification |
| CB01-0447 | L636 | - Campus appointments | Pending individual verification |
| CB01-0448 | L637 | - Shift scheduling | Pending individual verification |
| CB01-0449 | L638 | - Rotations | Pending individual verification |
| CB01-0450 | L639 | - Overtime | Pending individual verification |
| CB01-0451 | L640 | - Shift swaps | Pending individual verification |
| CB01-0452 | L641 | - Manager approvals | Pending individual verification |
| CB01-0453 | L642 | - Published shift calendars | Pending individual verification |
| CB01-0454 | L643 | - Historical workforce records | Pending individual verification |
| CB01-0455 | L645 | Verify the actual laboratory integration. | Pending individual verification |
| CB01-0456 | L648 | 15. RADIOLOGY MANAGEMENT | Pending individual verification |
| CB01-0457 | L651 | Read the Radiology 1.5 remaining-work requirements. | Pending individual verification |
| CB01-0458 | L653 | Complete: | Pending individual verification |
| CB01-0459 | L655 | - Radiology orders | Pending individual verification |
| CB01-0460 | L656 | - Clinical questions | Pending individual verification |
| CB01-0461 | L657 | - Order clarification | Pending individual verification |
| CB01-0462 | L658 | - Order cancellation | Pending individual verification |
| CB01-0463 | L659 | - Order rejection | Pending individual verification |
| CB01-0464 | L660 | - Scheduling | Pending individual verification |
| CB01-0465 | L661 | - Waitlists | Pending individual verification |
| CB01-0466 | L662 | - Appointment calendars | Pending individual verification |
| CB01-0467 | L663 | - Radiology rooms | Pending individual verification |
| CB01-0468 | L664 | - Imaging equipment | Pending individual verification |
| CB01-0469 | L665 | - Staff availability | Pending individual verification |
| CB01-0470 | L666 | - Multi-campus appointments | Pending individual verification |
| CB01-0471 | L667 | - Scheduling conflict prevention | Pending individual verification |
| CB01-0472 | L668 | - Modality-specific screening | Pending individual verification |
| CB01-0473 | L669 | - Technician worklists | Pending individual verification |
| CB01-0474 | L670 | - Reader authorization | Pending individual verification |
| CB01-0475 | L671 | - Image acquisition status | Pending individual verification |
| CB01-0476 | L672 | - Image archive integration | Pending individual verification |
| CB01-0477 | L673 | - Radiology reports | Pending individual verification |
| CB01-0478 | L674 | - Report approval | Pending individual verification |
| CB01-0479 | L675 | - Report release | Pending individual verification |
| CB01-0480 | L676 | - Report corrections | Pending individual verification |
| CB01-0481 | L677 | - Report amendments | Pending individual verification |
| CB01-0482 | L678 | - Secure PDF reports | Pending individual verification |
| CB01-0483 | L679 | - Critical finding communication | Pending individual verification |
| CB01-0484 | L680 | - Transport coordination | Pending individual verification |
| CB01-0485 | L681 | - Quality-control management | Pending individual verification |
| CB01-0486 | L682 | - Equipment service history | Pending individual verification |
| CB01-0487 | L683 | - Radiology analytics | Pending individual verification |
| CB01-0488 | L685 | Configure private synthetic Orthanc and DICOMweb integration where supported. | Verified locally with Orthanc 1.12.10 and DICOMweb 1.22. [Archive evidence](RIS_PACS_DICOM_INTEGRATION.md) |
| CB01-0489 | L688 | Test: | Pending individual verification |
| CB01-0490 | L690 | - DICOM storage | Pending individual verification |
| CB01-0491 | L691 | - Image retrieval | Pending individual verification |
| CB01-0492 | L692 | - Patient identity reconciliation | Pending individual verification |
| CB01-0493 | L693 | - Studies | Pending individual verification |
| CB01-0494 | L694 | - Series | Pending individual verification |
| CB01-0495 | L695 | - Instances | Pending individual verification |
| CB01-0496 | L696 | - Multi-frame handling | Pending individual verification |
| CB01-0497 | L697 | - Pagination beyond 200 instances | Pending individual verification |
| CB01-0498 | L698 | - Authorized browser image preview | Pending individual verification |
| CB01-0499 | L699 | - Invalid identifiers | Pending individual verification |
| CB01-0500 | L700 | - Duplicate submissions | Pending individual verification |
| CB01-0501 | L701 | - Revoked permissions | Pending individual verification |
| CB01-0502 | L702 | - Wrong-campus access | Pending individual verification |
| CB01-0503 | L703 | - Archive timeouts | Pending individual verification |
| CB01-0504 | L704 | - Oversized content | Pending individual verification |
| CB01-0505 | L706 | Prepare authorized modality worklist interfaces. | Pending individual verification |
| CB01-0506 | L708 | Do not claim diagnostic viewing suitability or physical scanner compatibility without validation. | Pending individual verification |
| CB01-0507 | L712 | 16. EMERGENCY DEPARTMENT | Pending individual verification |
| CB01-0508 | L715 | Read the Emergency 1.6 integration plan, gap report and build 50001 remaining-work prompt. | Pending individual verification |
| CB01-0509 | L718 | Distinguish historical build 50000 gaps from the actual current build 50001 implementation. | Pending individual verification |
| CB01-0510 | L721 | Complete: | Pending individual verification |
| CB01-0511 | L723 | - Emergency registration | Pending individual verification |
| CB01-0512 | L724 | - Identified patient arrival | Pending individual verification |
| CB01-0513 | L725 | - Unidentified patient arrival | Pending individual verification |
| CB01-0514 | L726 | - Temporary identities | Pending individual verification |
| CB01-0515 | L727 | - Verified identity association | Pending individual verification |
| CB01-0516 | L728 | - Duplicate patient review | Pending individual verification |
| CB01-0517 | L729 | - Supervised identity reconciliation | Pending individual verification |
| CB01-0518 | L730 | - Identity correction | Pending individual verification |
| CB01-0519 | L731 | - Emergency patient board | Pending individual verification |
| CB01-0520 | L732 | - Triage documentation | Pending individual verification |
| CB01-0521 | L733 | - Versioned triage instruments | Pending individual verification |
| CB01-0522 | L734 | - Age-specific assessment forms | Pending individual verification |
| CB01-0523 | L735 | - Reassessment scheduling | Pending individual verification |
| CB01-0524 | L736 | - Overdue reassessments | Pending individual verification |
| CB01-0525 | L737 | - Treatment bays | Pending individual verification |
| CB01-0526 | L738 | - Bay allocation | Pending individual verification |
| CB01-0527 | L739 | - Bay occupancy | Pending individual verification |
| CB01-0528 | L740 | - Temporary capacity | Implemented in build 50003. Temporary bays are tied to an expiring declaration and protect existing placements. |
| CB01-0529 | L741 | - Cleaning | Pending individual verification |
| CB01-0530 | L742 | - Inspection | Pending individual verification |
| CB01-0531 | L743 | - Maintenance | Pending individual verification |
| CB01-0532 | L744 | - Physician assignment | Pending individual verification |
| CB01-0533 | L745 | - Nurse assignment | Pending individual verification |
| CB01-0534 | L746 | - Duty grants | Pending individual verification |
| CB01-0535 | L747 | - Shift handover | Pending individual verification |
| CB01-0536 | L748 | - Clinical responsibility transfer | Pending individual verification |
| CB01-0537 | L749 | - Observation plans | Implemented in build 50003. Named care-team plans retain review time and history. |
| CB01-0538 | L750 | - Longitudinal observation trends | Implemented in build 50003. Effective EHR readings retain units, observation times and source IDs. |
| CB01-0539 | L751 | - Resuscitation timelines | Implemented in build 50004. The 170-test regression verified the authorized append-only resuscitation timeline. |
| CB01-0540 | L752 | - Clinical documentation | Pending individual verification |
| CB01-0541 | L753 | - Emergency consultations | Implemented for internal referrals. Build 50003 records deadlines, named escalation and acknowledgement. |
| CB01-0542 | L754 | - Pending diagnostic tracking | Implemented for current local Laboratory and radiology workflows, including aggregate manager counts. |
| CB01-0543 | L755 | - Laboratory orders | Pending individual verification |
| CB01-0544 | L756 | - Radiology orders | Pending individual verification |
| CB01-0545 | L757 | - Emergency medication orders | Pending individual verification |
| CB01-0546 | L758 | - Actual medication administration | Pending individual verification |
| CB01-0547 | L759 | - Inpatient admission | Pending individual verification |
| CB01-0548 | L760 | - Ward acknowledgement | Pending individual verification |
| CB01-0549 | L761 | - Patient transfer | Pending individual verification |
| CB01-0550 | L762 | - Emergency discharge | Pending individual verification |
| CB01-0551 | L763 | - Medication reconciliation | Pending individual verification |
| CB01-0552 | L764 | - Follow-up instructions | Pending individual verification |
| CB01-0553 | L765 | - Outstanding result ownership | Pending individual verification |
| CB01-0554 | L766 | - Departure before evaluation | Pending individual verification |
| CB01-0555 | L767 | - Patient-directed departure | Pending individual verification |
| CB01-0556 | L768 | - Post-departure corrections | Implemented in build 50003. Audit events preserve original departure provenance and revision checks. |
| CB01-0557 | L769 | - Surge staffing | Implemented in build 50003. Temporary same-campus medical and nursing duty preserves base grants. |
| CB01-0558 | L770 | - Temporary capacity declarations | Implemented in build 50003. The manager can declare, expire and end local capacity and review history. |
| CB01-0559 | L771 | - Safeguarding workflow foundations | Implemented in build 50004 with explicit campus authorization, current care-team scope, separate storage, and audited reads. Institutional policy approval remains open. |
| CB01-0560 | L772 | - Emergency analytics | Pending individual verification |
| CB01-0561 | L774 | Implement ED-specific medication administration without requiring fictitious inpatient placement. | Pending individual verification |
| CB01-0562 | L777 | Preserve clinical responsibility for outstanding results when physicians change or patients depart. | Pending individual verification |
| CB01-0563 | L780 | Integrate Emergency with all existing modules. | Pending individual verification |
| CB01-0564 | L782 | Do not invent or activate unapproved clinical triage rules or discharge criteria. | Pending individual verification |
| CB01-0565 | L786 | 17. COMPLETE SYSTEM INTEGRATION | Pending individual verification |
| CB01-0566 | L789 | The most important objective is genuine integration. | Pending individual verification |
| CB01-0567 | L791 | All modules must share: | Pending individual verification |
| CB01-0568 | L793 | - One patient identity system | Pending individual verification |
| CB01-0569 | L794 | - One staff identity system | Pending individual verification |
| CB01-0570 | L795 | - One authentication architecture | Pending individual verification |
| CB01-0571 | L796 | - One campus architecture | Pending individual verification |
| CB01-0572 | L797 | - Consistent permissions | Pending individual verification |
| CB01-0573 | L798 | - Shared encounter references | Pending individual verification |
| CB01-0574 | L799 | - Consistent clinical timestamps | Pending individual verification |
| CB01-0575 | L800 | - Consistent audit provenance | Pending individual verification |
| CB01-0576 | L802 | Integrate: | Pending individual verification |
| CB01-0577 | L804 | Hospital &lt;-&gt; Pharmacy Hospital &lt;-&gt; Laboratory Hospital &lt;-&gt; EHR EHR &lt;-&gt; Laboratory EHR &lt;-&gt; Pharmacy EHR &lt;-&gt; Nursing EHR &lt;-&gt; Radiology EHR &lt;-&gt; Inpatient EHR &lt;-&gt; Emergency Emergency &lt;-&gt; Inpatient Emergency &lt;-&gt; Laboratory Emergency &lt;-&gt; Radiology Emergency &lt;-&gt; Pharmacy Emergency &lt;-&gt; Nursing Nursing &lt;-&gt; Pharmacy Nursing &lt;-&gt; Inpatient Radiology &lt;-&gt; Laboratory Patient Portal &lt;-&gt; Authorized Clinical Records | Pending individual verification |
| CB01-0578 | L823 | Use real domain services, database relationships and API contracts. | Pending individual verification |
| CB01-0579 | L826 | Do not create disconnected demonstrations. | Pending individual verification |
| CB01-0580 | L828 | Define authoritative ownership of each record. | Pending individual verification |
| CB01-0581 | L830 | Prevent inconsistent duplicate writes. | Pending individual verification |
| CB01-0582 | L832 | Handle partial failures and transaction recovery. | Pending individual verification |
| CB01-0583 | L835 | 18. PROFESSIONAL UI/UX IMPROVEMENT | Pending individual verification |
| CB01-0584 | L838 | Inspect every application screen. | Pending individual verification |
| CB01-0585 | L840 | Improve: | Pending individual verification |
| CB01-0586 | L842 | - Design consistency | Pending individual verification |
| CB01-0587 | L843 | - Professional typography | Pending individual verification |
| CB01-0588 | L844 | - Spacing | Pending individual verification |
| CB01-0589 | L845 | - Alignment | Pending individual verification |
| CB01-0590 | L846 | - Navigation | Pending individual verification |
| CB01-0591 | L847 | - Dashboards | Pending individual verification |
| CB01-0592 | L848 | - Tables | Pending individual verification |
| CB01-0593 | L849 | - Forms | Pending individual verification |
| CB01-0594 | L850 | - Search | Pending individual verification |
| CB01-0595 | L851 | - Filters | Pending individual verification |
| CB01-0596 | L852 | - Pagination | Pending individual verification |
| CB01-0597 | L853 | - Sorting | Pending individual verification |
| CB01-0598 | L854 | - Clinical timelines | Pending individual verification |
| CB01-0599 | L855 | - Status indicators | Pending individual verification |
| CB01-0600 | L856 | - Loading states | Pending individual verification |
| CB01-0601 | L857 | - Empty states | Pending individual verification |
| CB01-0602 | L858 | - Error states | Pending individual verification |
| CB01-0603 | L859 | - Notifications | Pending individual verification |
| CB01-0604 | L860 | - Confirmation messages | Pending individual verification |
| CB01-0605 | L861 | - Responsive layouts | Pending individual verification |
| CB01-0606 | L862 | - Keyboard navigation | Pending individual verification |
| CB01-0607 | L863 | - Screen-reader support | Pending individual verification |
| CB01-0608 | L864 | - Large text support | Pending individual verification |
| CB01-0609 | L866 | Test desktop, laptop, tablet and mobile layouts. | Pending individual verification |
| CB01-0610 | L868 | Test representative widths: | Pending individual verification |
| CB01-0611 | L870 | 360, 390, 768, 1024, 1440 and 1920 pixels. | Pending individual verification |
| CB01-0612 | L872 | Fix: | Pending individual verification |
| CB01-0613 | L874 | - Horizontal overflow | Pending individual verification |
| CB01-0614 | L875 | - Broken alignment | Pending individual verification |
| CB01-0615 | L876 | - Missing buttons | Pending individual verification |
| CB01-0616 | L877 | - Inactive actions | Pending individual verification |
| CB01-0617 | L878 | - Inconsistent colors | Pending individual verification |
| CB01-0618 | L879 | - Incorrect navigation | Pending individual verification |
| CB01-0619 | L880 | - Unnecessary animations | Pending individual verification |
| CB01-0620 | L881 | - Excessive scrolling | Pending individual verification |
| CB01-0621 | L882 | - Truncated essential information | Pending individual verification |
| CB01-0622 | L884 | Retain the professional CareBridge visual identity. | Pending individual verification |
| CB01-0623 | L886 | Every displayed statistic must use actual authorized database records. | Pending individual verification |
| CB01-0624 | L889 | Every functional button must perform its intended operation. | Pending individual verification |
| CB01-0625 | L893 | 19. UNIFIED PATIENT PORTAL | Pending individual verification |
| CB01-0626 | L896 | Provide authorized patient access to: | Pending individual verification |
| CB01-0627 | L898 | - Patient profile | Pending individual verification |
| CB01-0628 | L899 | - Appointments | Pending individual verification |
| CB01-0629 | L900 | - Visit history | Pending individual verification |
| CB01-0630 | L901 | - Released clinical documents | Pending individual verification |
| CB01-0631 | L902 | - Released laboratory reports | Pending individual verification |
| CB01-0632 | L903 | - Released radiology reports | Pending individual verification |
| CB01-0633 | L904 | - Medication information | Pending individual verification |
| CB01-0634 | L905 | - Discharge instructions | Pending individual verification |
| CB01-0635 | L906 | - Follow-up information | Pending individual verification |
| CB01-0636 | L907 | - Authorized care plans | Pending individual verification |
| CB01-0637 | L908 | - Consent preferences | Pending individual verification |
| CB01-0638 | L909 | - Secure notifications | Pending individual verification |
| CB01-0639 | L911 | Prevent cross-patient access. | Pending individual verification |
| CB01-0640 | L913 | Never expose internal drafts or unreleased results. | Pending individual verification |
| CB01-0641 | L915 | Ensure excellent mobile usability. | Pending individual verification |
| CB01-0642 | L918 | 20. DATABASE INTEGRITY AND MIGRATIONS | Pending individual verification |
| CB01-0643 | L921 | Perform a complete PostgreSQL audit. | Pending individual verification |
| CB01-0644 | L923 | Inspect: | Pending individual verification |
| CB01-0645 | L925 | - All migration graphs | Pending individual verification |
| CB01-0646 | L926 | - Foreign keys | Pending individual verification |
| CB01-0647 | L927 | - Unique constraints | Pending individual verification |
| CB01-0648 | L928 | - Check constraints | Pending individual verification |
| CB01-0649 | L929 | - Indexes | Pending individual verification |
| CB01-0650 | L930 | - Referential integrity | Pending individual verification |
| CB01-0651 | L931 | - Transaction boundaries | Pending individual verification |
| CB01-0652 | L932 | - Row locking | Pending individual verification |
| CB01-0653 | L933 | - Timezone handling | Pending individual verification |
| CB01-0654 | L934 | - Decimal precision | Pending individual verification |
| CB01-0655 | L936 | Test: | Pending individual verification |
| CB01-0656 | L938 | - Fresh installation | Pending individual verification |
| CB01-0657 | L939 | - Historical version upgrades | Pending individual verification |
| CB01-0658 | L940 | - Populated database upgrades | Pending individual verification |
| CB01-0659 | L941 | - Repeat migrations | Pending individual verification |
| CB01-0660 | L942 | - Database backup | Pending individual verification |
| CB01-0661 | L943 | - Database restoration | Pending individual verification |
| CB01-0662 | L944 | - Data preservation | Pending individual verification |
| CB01-0663 | L945 | - Migration compatibility | Pending individual verification |
| CB01-0664 | L946 | - Concurrent transactions | Pending individual verification |
| CB01-0665 | L948 | Use disposable databases. | Pending individual verification |
| CB01-0666 | L950 | Test supported upgrade paths from each historical release where the source and prerequisites permit. | Pending individual verification |
| CB01-0667 | L953 | Do not blindly combine separately deployed databases. | Pending individual verification |
| CB01-0668 | L955 | Compare full-row fingerprints before and after migrations for records expected to remain unchanged. | Pending individual verification |
| CB01-0669 | L958 | Preserve patient identities, pharmacy history, appointments, clinical records and audit history. | Pending individual verification |
| CB01-0670 | L962 | 21. SECURITY AND PRIVACY | Pending individual verification |
| CB01-0671 | L965 | Perform authorized security testing against the local development system. | Pending individual verification |
| CB01-0672 | L968 | Audit: | Pending individual verification |
| CB01-0673 | L970 | - Authentication | Pending individual verification |
| CB01-0674 | L971 | - Password security | Pending individual verification |
| CB01-0675 | L972 | - MFA | Pending individual verification |
| CB01-0676 | L973 | - Session management | Pending individual verification |
| CB01-0677 | L974 | - Account revocation | Pending individual verification |
| CB01-0678 | L975 | - CSRF | Pending individual verification |
| CB01-0679 | L976 | - CORS | Pending individual verification |
| CB01-0680 | L977 | - Token storage | Pending individual verification |
| CB01-0681 | L978 | - Role-based permissions | Pending individual verification |
| CB01-0682 | L979 | - Object-level authorization | Pending individual verification |
| CB01-0683 | L980 | - Patient-level authorization | Pending individual verification |
| CB01-0684 | L981 | - Campus restrictions | Pending individual verification |
| CB01-0685 | L982 | - File upload validation | Pending individual verification |
| CB01-0686 | L983 | - Secure downloads | Pending individual verification |
| CB01-0687 | L984 | - Sensitive logging | Pending individual verification |
| CB01-0688 | L985 | - Secrets management | Pending individual verification |
| CB01-0689 | L986 | - Dependency vulnerabilities | Pending individual verification |
| CB01-0690 | L987 | - Input validation | Pending individual verification |
| CB01-0691 | L988 | - Rate limiting | Pending individual verification |
| CB01-0692 | L990 | Test: | Pending individual verification |
| CB01-0693 | L992 | - Unauthorized patient access | Pending individual verification |
| CB01-0694 | L993 | - Unauthorized campus access | Pending individual verification |
| CB01-0695 | L994 | - Privilege escalation | Pending individual verification |
| CB01-0696 | L995 | - Unauthorized clinical writes | Pending individual verification |
| CB01-0697 | L996 | - Unauthorized report releases | Pending individual verification |
| CB01-0698 | L997 | - Unauthorized document downloads | Pending individual verification |
| CB01-0699 | L998 | - Guessed resource identifiers | Pending individual verification |
| CB01-0700 | L999 | - Malformed requests | Pending individual verification |
| CB01-0701 | L1000 | - Injection vulnerabilities | Pending individual verification |
| CB01-0702 | L1001 | - Expired sessions | Pending individual verification |
| CB01-0703 | L1002 | - Duplicate sensitive transactions | Pending individual verification |
| CB01-0704 | L1003 | - Sensitive data leakage | Pending individual verification |
| CB01-0705 | L1005 | Enforce authorization in Django. | Pending individual verification |
| CB01-0706 | L1007 | Do not rely solely on Flutter route guards. | Pending individual verification |
| CB01-0707 | L1009 | Never include real credentials, patient records or private signing keys in release packages. | Pending individual verification |
| CB01-0708 | L1013 | 22. AUDIT HISTORY AND PROVENANCE | Pending individual verification |
| CB01-0709 | L1016 | Audit all important write operations. | Pending individual verification |
| CB01-0710 | L1018 | Record appropriate: | Pending individual verification |
| CB01-0711 | L1020 | - Actor identity | Pending individual verification |
| CB01-0712 | L1021 | - Actor role at the time | Pending individual verification |
| CB01-0713 | L1022 | - Patient reference | Pending individual verification |
| CB01-0714 | L1023 | - Resource reference | Pending individual verification |
| CB01-0715 | L1024 | - Campus | Pending individual verification |
| CB01-0716 | L1025 | - Effective event time | Pending individual verification |
| CB01-0717 | L1026 | - Recorded time | Pending individual verification |
| CB01-0718 | L1027 | - Request identifier | Pending individual verification |
| CB01-0719 | L1028 | - Previous version | Pending individual verification |
| CB01-0720 | L1029 | - New version | Pending individual verification |
| CB01-0721 | L1030 | - Reason | Pending individual verification |
| CB01-0722 | L1031 | - State transition | Pending individual verification |
| CB01-0723 | L1033 | Preserve finalized clinical documentation. | Pending individual verification |
| CB01-0724 | L1035 | Maintain correction and amendment history. | Pending individual verification |
| CB01-0725 | L1037 | Protect audit records from unauthorized changes. | Pending individual verification |
| CB01-0726 | L1039 | Do not falsely claim tamper-proof auditing. | Pending individual verification |
| CB01-0727 | L1042 | 23. INTEROPERABILITY | Pending individual verification |
| CB01-0728 | L1045 | Review existing HL7 FHIR R4, ADT, DICOM and DICOMweb interfaces. | Local FHIR R4 export structure and DICOMweb archive workflow verified. See [interoperability status](INTEROPERABILITY_STATUS.md) for the remaining partner exchange evidence. |
| CB01-0729 | L1048 | Implement validated mappings for supported resources: | Pending individual verification |
| CB01-0730 | L1050 | - Patient | Pending individual verification |
| CB01-0731 | L1051 | - Practitioner | Pending individual verification |
| CB01-0732 | L1052 | - PractitionerRole | Pending individual verification |
| CB01-0733 | L1053 | - Organization | Pending individual verification |
| CB01-0734 | L1054 | - Encounter | Pending individual verification |
| CB01-0735 | L1055 | - Condition | Pending individual verification |
| CB01-0736 | L1056 | - AllergyIntolerance | Pending individual verification |
| CB01-0737 | L1057 | - Observation | Pending individual verification |
| CB01-0738 | L1058 | - ServiceRequest | Pending individual verification |
| CB01-0739 | L1059 | - Specimen | Pending individual verification |
| CB01-0740 | L1060 | - DiagnosticReport | Pending individual verification |
| CB01-0741 | L1061 | - MedicationRequest | Pending individual verification |
| CB01-0742 | L1062 | - MedicationDispense | Pending individual verification |
| CB01-0743 | L1063 | - MedicationAdministration | Pending individual verification |
| CB01-0744 | L1064 | - CarePlan | Pending individual verification |
| CB01-0745 | L1065 | - DocumentReference | Pending individual verification |
| CB01-0746 | L1066 | - ImagingStudy | Pending individual verification |
| CB01-0747 | L1067 | - Consent | Pending individual verification |
| CB01-0748 | L1068 | - Provenance | Pending individual verification |
| CB01-0749 | L1069 | - AuditEvent | Pending individual verification |
| CB01-0750 | L1071 | Test identifiers, references, status mappings, authorization and correction handling. | Pending individual verification |
| CB01-0751 | L1074 | Test round-trip exchange where supported. | Pending individual verification |
| CB01-0752 | L1076 | Prepare secure external integration adapters. | Pending individual verification |
| CB01-0753 | L1078 | Do not invent medical terminology mappings. | Pending individual verification |
| CB01-0754 | L1080 | Distinguish local synthetic validation from verified external interoperability. | Pending individual verification |
| CB01-0755 | L1084 | 24. NOTIFICATIONS AND COMMUNICATION | Pending individual verification |
| CB01-0756 | L1087 | Create reliable communication workflows. | Pending individual verification |
| CB01-0757 | L1089 | Support: | Pending individual verification |
| CB01-0758 | L1091 | - Durable notification records | Pending individual verification |
| CB01-0759 | L1092 | - Authorized recipients | Pending individual verification |
| CB01-0760 | L1093 | - Delivery attempts | Pending individual verification |
| CB01-0761 | L1094 | - Retries | Pending individual verification |
| CB01-0762 | L1095 | - Idempotency | Pending individual verification |
| CB01-0763 | L1096 | - Delivery confirmations | Pending individual verification |
| CB01-0764 | L1097 | - Acknowledgements | Pending individual verification |
| CB01-0765 | L1098 | - Escalations | Pending individual verification |
| CB01-0766 | L1099 | - Closure | Pending individual verification |
| CB01-0767 | L1100 | - Redacted logs | Pending individual verification |
| CB01-0768 | L1102 | Distinguish: | Pending individual verification |
| CB01-0769 | L1104 | Queued Sent Delivered Acknowledged Escalated Closed | Pending individual verification |
| CB01-0770 | L1111 | Test duplicate callbacks, failed delivery, service outages and recovery. | Pending individual verification |
| CB01-0771 | L1114 | Do not interpret delivery as clinician acknowledgement. | Pending individual verification |
| CB01-0772 | L1117 | 25. COMPLETE AUTOMATED TESTING | Pending individual verification |
| CB01-0773 | L1120 | Test the system from every relevant engineering angle. | Pending individual verification |
| CB01-0774 | L1122 | Implement and execute: | Pending individual verification |
| CB01-0775 | L1124 | 1. Backend unit tests | Pending individual verification |
| CB01-0776 | L1125 | 2. Backend integration tests | Pending individual verification |
| CB01-0777 | L1126 | 3. PostgreSQL database tests | Pending individual verification |
| CB01-0778 | L1127 | 4. Django API tests | Pending individual verification |
| CB01-0779 | L1128 | 5. Permission tests | Pending individual verification |
| CB01-0780 | L1129 | 6. Authentication tests | Pending individual verification |
| CB01-0781 | L1130 | 7. Flutter unit tests | Pending individual verification |
| CB01-0782 | L1131 | 8. Flutter widget tests | Pending individual verification |
| CB01-0783 | L1132 | 9. Browser integration tests | Pending individual verification |
| CB01-0784 | L1133 | 10. End-to-end tests | Pending individual verification |
| CB01-0785 | L1134 | 11. Regression tests | Pending individual verification |
| CB01-0786 | L1135 | 12. Migration tests | Pending individual verification |
| CB01-0787 | L1136 | 13. Concurrency tests | Pending individual verification |
| CB01-0788 | L1137 | 14. Security tests | Pending individual verification |
| CB01-0789 | L1138 | 15. Performance tests | Pending individual verification |
| CB01-0790 | L1139 | 16. Load tests | Pending individual verification |
| CB01-0791 | L1140 | 17. Stress tests within safe local limits | Pending individual verification |
| CB01-0792 | L1141 | 18. Failure-recovery tests | Pending individual verification |
| CB01-0793 | L1142 | 19. Responsive-layout tests | Pending individual verification |
| CB01-0794 | L1143 | 20. Accessibility tests | Pending individual verification |
| CB01-0795 | L1144 | 21. Android build tests | Pending individual verification |
| CB01-0796 | L1145 | 22. Android emulator tests | Pending individual verification |
| CB01-0797 | L1146 | 23. Physical-device tests when authorized and available | Pending individual verification |
| CB01-0798 | L1147 | 24. Backup and restore tests | Laboratory 6001 restore verified in [migration report](MASTER_MIGRATION_REPORT.md) |
| CB01-0799 | L1148 | 25. Clean-installation tests | Pending individual verification |
| CB01-0800 | L1150 | Use real Django and PostgreSQL for authoritative integration tests. | Pending individual verification |
| CB01-0801 | L1153 | Do not fake test outcomes. | Pending individual verification |
| CB01-0802 | L1155 | Do not weaken assertions to hide failures. | Pending individual verification |
| CB01-0803 | L1157 | Record exact commands, test counts, failures, skipped tests and execution durations. | Pending individual verification |
| CB01-0804 | L1161 | 26. HISTORICAL REGRESSION EVIDENCE | Pending individual verification |
| CB01-0805 | L1164 | Historical documentation reported: | Pending individual verification |
| CB01-0806 | L1166 | Version 1.0.1: 39 Django tests, 21 Flutter tests. | Pending individual verification |
| CB01-0807 | L1169 | Version 1.1 build 6001: 59 Django tests, 26 Flutter tests. | Pending individual verification |
| CB01-0808 | L1172 | Version 1.2: 65 Django tests, 25 Flutter tests. | Pending individual verification |
| CB01-0809 | L1175 | Version 1.3: 72 Django tests, 34 Flutter tests. | Pending individual verification |
| CB01-0810 | L1178 | Version 1.6 build 50000: 130 Django tests, 45 Flutter tests. | Pending individual verification |
| CB01-0811 | L1181 | These are historical results only. | Pending individual verification |
| CB01-0812 | L1183 | Inspect actual build 50001 evidence. | Pending individual verification |
| CB01-0813 | L1185 | Restore meaningful missing regression coverage. | Pending individual verification |
| CB01-0814 | L1187 | Execute the complete current test suite. | Pending individual verification |
| CB01-0815 | L1189 | Do not combine historical test totals because they contain overlapping tests. | Pending individual verification |
| CB01-0816 | L1193 | 27. COMPLETE END-TO-END PATIENT JOURNEYS | Pending individual verification |
| CB01-0817 | L1196 | Execute realistic synthetic hospital scenarios. | Pending individual verification |
| CB01-0818 | L1198 | Scenario A: Patient registration -&gt; Appointment -&gt; Reception -&gt; Doctor consultation -&gt; EHR -&gt; Laboratory -&gt; Radiology -&gt; Prescription -&gt; Pharmacy -&gt; Patient portal. | Pending individual verification |
| CB01-0819 | L1204 | Scenario B: Laboratory order -&gt; Patient verification -&gt; Specimen collection -&gt; Barcode -&gt; Transfer -&gt; Technician receipt -&gt; Result entry -&gt; Quality control -&gt; Review -&gt; Release -&gt; Patient PDF -&gt; Amendment. | Pending individual verification |
| CB01-0820 | L1211 | Scenario C: Radiology order -&gt; Scheduling -&gt; Screening -&gt; Image acquisition -&gt; Archive -&gt; Image viewing -&gt; Reporting -&gt; Approval -&gt; Release -&gt; Patient PDF. | Pending individual verification |
| CB01-0821 | L1216 | Scenario D: Emergency arrival -&gt; Temporary identity -&gt; Triage -&gt; Physician assignment -&gt; Nursing -&gt; Laboratory -&gt; Radiology -&gt; Pharmacy -&gt; Medication administration -&gt; Reassessment -&gt; Inpatient admission -&gt; Ward acknowledgement. | Pending individual verification |
| CB01-0822 | L1223 | Scenario E: Inpatient admission -&gt; Bed placement -&gt; Nursing -&gt; Medication administration -&gt; Shift handover -&gt; Transfer -&gt; Discharge -&gt; Follow-up -&gt; Cleaning -&gt; Inspection -&gt; Bed available again. | Pending individual verification |
| CB01-0823 | L1230 | Scenario F: Multi-campus patient transfer, laboratory specimen transfer, staff assignment and pharmacy stock transfer. | Pending individual verification |
| CB01-0824 | L1234 | Scenario G: Unauthorized access, incorrect patient identity, duplicate requests, stale revisions, interrupted network, failed uploads and server restarts. | Pending individual verification |
| CB01-0825 | L1239 | Use separate authorized accounts for every role. | Pending individual verification |
| CB01-0826 | L1241 | Verify actual committed database records. | Pending individual verification |
| CB01-0827 | L1244 | 28. CONCURRENCY AND RELIABILITY | Pending individual verification |
| CB01-0828 | L1247 | Test simultaneous requests for: | Pending individual verification |
| CB01-0829 | L1249 | - Appointment booking | Pending individual verification |
| CB01-0830 | L1250 | - Bed reservations | Pending individual verification |
| CB01-0831 | L1251 | - Patient placement | Pending individual verification |
| CB01-0832 | L1252 | - Pharmacy stock dispensing | Pending individual verification |
| CB01-0833 | L1253 | - Laboratory orders | Pending individual verification |
| CB01-0834 | L1254 | - Result approval | Pending individual verification |
| CB01-0835 | L1255 | - Report release | Pending individual verification |
| CB01-0836 | L1256 | - Nursing shift swaps | Pending individual verification |
| CB01-0837 | L1257 | - Medication administration | Pending individual verification |
| CB01-0838 | L1258 | - Radiology scanner scheduling | Pending individual verification |
| CB01-0839 | L1259 | - Emergency bay allocation | Pending individual verification |
| CB01-0840 | L1260 | - Emergency disposition | Pending individual verification |
| CB01-0841 | L1261 | - Patient identity reconciliation | Pending individual verification |
| CB01-0842 | L1263 | Verify correct final database state. | Pending individual verification |
| CB01-0843 | L1265 | Prevent duplicate records after retries. | Pending individual verification |
| CB01-0844 | L1267 | Reject conflicting revisions and inappropriate reuse of idempotency keys. | Pending individual verification |
| CB01-0845 | L1270 | Test lost responses after committed transactions. | Pending individual verification |
| CB01-0846 | L1272 | Ensure operations recover without duplication. | Pending individual verification |
| CB01-0847 | L1275 | 29. PERFORMANCE AND SCALABILITY | Pending individual verification |
| CB01-0848 | L1278 | Benchmark before optimizing. | Pending individual verification |
| CB01-0849 | L1280 | Use reproducible synthetic datasets. | Pending individual verification |
| CB01-0850 | L1282 | Suggested dataset profiles: | Pending individual verification |
| CB01-0851 | L1284 | - 1,000 patients | Pending individual verification |
| CB01-0852 | L1285 | - 10,000 patients | Pending individual verification |
| CB01-0853 | L1286 | - 100,000 patients if hardware permits | Pending individual verification |
| CB01-0854 | L1288 | Measure: | Pending individual verification |
| CB01-0855 | L1290 | - API response times | Pending individual verification |
| CB01-0856 | L1291 | - Median latency | Pending individual verification |
| CB01-0857 | L1292 | - P95 latency | Pending individual verification |
| CB01-0858 | L1293 | - P99 latency where meaningful | Pending individual verification |
| CB01-0859 | L1294 | - Database query counts | Pending individual verification |
| CB01-0860 | L1295 | - CPU usage | Pending individual verification |
| CB01-0861 | L1296 | - Memory usage | Pending individual verification |
| CB01-0862 | L1297 | - Database size | Pending individual verification |
| CB01-0863 | L1298 | - Disk usage | Pending individual verification |
| CB01-0864 | L1299 | - Throughput | Pending individual verification |
| CB01-0865 | L1300 | - Error rates | Pending individual verification |
| CB01-0866 | L1301 | - Concurrent request performance | Pending individual verification |
| CB01-0867 | L1303 | Inspect and improve: | Pending individual verification |
| CB01-0868 | L1305 | - Missing indexes | Pending individual verification |
| CB01-0869 | L1306 | - N+1 queries | Pending individual verification |
| CB01-0870 | L1307 | - Excessive API calls | Pending individual verification |
| CB01-0871 | L1308 | - Slow database queries | Pending individual verification |
| CB01-0872 | L1309 | - Memory leaks | Pending individual verification |
| CB01-0873 | L1310 | - Excessive Flutter rebuilding | Pending individual verification |
| CB01-0874 | L1311 | - Large image loading | Pending individual verification |
| CB01-0875 | L1312 | - Unbounded queries | Pending individual verification |
| CB01-0876 | L1313 | - Long transactions | Pending individual verification |
| CB01-0877 | L1314 | - Lock contention | Pending individual verification |
| CB01-0878 | L1316 | Do not claim production-scale capacity from an insufficient local benchmark. | Pending individual verification |
| CB01-0879 | L1320 | 30. FAILURE RECOVERY | Pending individual verification |
| CB01-0880 | L1323 | Test: | Pending individual verification |
| CB01-0881 | L1325 | - Browser refresh | Pending individual verification |
| CB01-0882 | L1326 | - Backend restart | Pending individual verification |
| CB01-0883 | L1327 | - Frontend restart | Pending individual verification |
| CB01-0884 | L1328 | - Database interruption | Pending individual verification |
| CB01-0885 | L1329 | - Network interruption | Pending individual verification |
| CB01-0886 | L1330 | - Lost response | Pending individual verification |
| CB01-0887 | L1331 | - Session expiration | Pending individual verification |
| CB01-0888 | L1332 | - File upload failure | Pending individual verification |
| CB01-0889 | L1333 | - External service outage | Pending individual verification |
| CB01-0890 | L1334 | - Image archive outage | Pending individual verification |
| CB01-0891 | L1335 | - Notification failure | Pending individual verification |
| CB01-0892 | L1337 | Ensure committed data is preserved. | Pending individual verification |
| CB01-0893 | L1339 | Do not display false success. | Pending individual verification |
| CB01-0894 | L1341 | Protect unsaved documentation appropriately. | Pending individual verification |
| CB01-0895 | L1343 | Clearly distinguish offline and stale information. | Pending individual verification |
| CB01-0896 | L1345 | Prevent unsafe offline clinical operations. | Pending individual verification |
| CB01-0897 | L1348 | 31. ANDROID DEBUG APK | Pending individual verification |
| CB01-0898 | L1351 | Android support is an important requirement. | Pending individual verification |
| CB01-0899 | L1353 | Inspect and configure: | Pending individual verification |
| CB01-0900 | L1355 | - Flutter Android configuration | Pending individual verification |
| CB01-0901 | L1356 | - Android SDK | Pending individual verification |
| CB01-0902 | L1357 | - Java JDK | Pending individual verification |
| CB01-0903 | L1358 | - Gradle | Pending individual verification |
| CB01-0904 | L1359 | - Android build tools | Pending individual verification |
| CB01-0905 | L1360 | - Package ID | Pending individual verification |
| CB01-0906 | L1361 | - Application version | Pending individual verification |
| CB01-0907 | L1362 | - Version code | Pending individual verification |
| CB01-0908 | L1363 | - Minimum SDK | Pending individual verification |
| CB01-0909 | L1364 | - Target SDK | Pending individual verification |
| CB01-0910 | L1365 | - Supported ABIs | Pending individual verification |
| CB01-0911 | L1366 | - Signing configuration | Pending individual verification |
| CB01-0912 | L1368 | Resolve verified build problems. | Pending individual verification |
| CB01-0913 | L1370 | Build: | Pending individual verification |
| CB01-0914 | L1372 | - ARM64 debug APK | Pending individual verification |
| CB01-0915 | L1373 | - Universal debug APK when useful | Pending individual verification |
| CB01-0916 | L1374 | - Emulator-compatible APK when required | Pending individual verification |
| CB01-0917 | L1376 | Verify the actual APK using appropriate tools. | Pending individual verification |
| CB01-0918 | L1378 | Record: | Pending individual verification |
| CB01-0919 | L1380 | - File size | Pending individual verification |
| CB01-0920 | L1381 | - SHA-256 checksum | Pending individual verification |
| CB01-0921 | L1382 | - Package ID | Pending individual verification |
| CB01-0922 | L1383 | - Version name | Pending individual verification |
| CB01-0923 | L1384 | - Version code | Pending individual verification |
| CB01-0924 | L1385 | - ABI | Pending individual verification |
| CB01-0925 | L1386 | - Signing certificate fingerprint | Pending individual verification |
| CB01-0926 | L1387 | - Minimum SDK | Pending individual verification |
| CB01-0927 | L1388 | - Target SDK | Pending individual verification |
| CB01-0928 | L1390 | Compare signing certificates against actual earlier APKs if available. | Pending individual verification |
| CB01-0929 | L1393 | Never create a fake APK. | Pending individual verification |
| CB01-0930 | L1395 | Do not accept legal agreements on my behalf. | Pending individual verification |
| CB01-0931 | L1398 | 32. ANDROID CONNECTION AND DEVICE TESTING | Pending individual verification |
| CB01-0932 | L1401 | Configure secure connection between the Android application and the local Django backend. | Pending individual verification |
| CB01-0933 | L1404 | Support: | Pending individual verification |
| CB01-0934 | L1406 | - Android emulator | Pending individual verification |
| CB01-0935 | L1407 | - Physical Android phone through authorized USB | Pending individual verification |
| CB01-0936 | L1408 | debugging and adb reverse where practical | Pending individual verification |
| CB01-0937 | L1410 | Do not expose PostgreSQL to mobile devices. | Pending individual verification |
| CB01-0938 | L1412 | Do not expose development servers publicly. | Pending individual verification |
| CB01-0939 | L1414 | Test: | Pending individual verification |
| CB01-0940 | L1416 | - Application launch | Pending individual verification |
| CB01-0941 | L1417 | - Login | Pending individual verification |
| CB01-0942 | L1418 | - Session restoration | Pending individual verification |
| CB01-0943 | L1419 | - Navigation | Pending individual verification |
| CB01-0944 | L1420 | - Patient portal | Pending individual verification |
| CB01-0945 | L1421 | - API requests | Pending individual verification |
| CB01-0946 | L1422 | - Form submissions | Pending individual verification |
| CB01-0947 | L1423 | - Report downloads | Pending individual verification |
| CB01-0948 | L1424 | - Synthetic image viewing | Pending individual verification |
| CB01-0949 | L1425 | - Network interruption | Pending individual verification |
| CB01-0950 | L1426 | - Reconnection | Pending individual verification |
| CB01-0951 | L1427 | - Logout | Pending individual verification |
| CB01-0952 | L1428 | - Application restart | Pending individual verification |
| CB01-0953 | L1430 | Distinguish APK compilation, emulator installation and actual physical-device testing. | Pending individual verification |
| CB01-0954 | L1434 | 33. ADMINISTRATION AND ANALYTICS | Pending individual verification |
| CB01-0955 | L1437 | Review and improve database-backed reporting: | Pending individual verification |
| CB01-0956 | L1439 | - Patient activity | Pending individual verification |
| CB01-0957 | L1440 | - Appointments | Pending individual verification |
| CB01-0958 | L1441 | - Doctor workload | Pending individual verification |
| CB01-0959 | L1442 | - Campus activity | Pending individual verification |
| CB01-0960 | L1443 | - Pharmacy inventory | Pending individual verification |
| CB01-0961 | L1444 | - Pharmacy stock movements | Pending individual verification |
| CB01-0962 | L1445 | - Laboratory workload | Pending individual verification |
| CB01-0963 | L1446 | - Laboratory turnaround | Pending individual verification |
| CB01-0964 | L1447 | - Specimen rejection | Pending individual verification |
| CB01-0965 | L1448 | - Inpatient admissions | Pending individual verification |
| CB01-0966 | L1449 | - Bed occupancy | Pending individual verification |
| CB01-0967 | L1450 | - Transfers | Pending individual verification |
| CB01-0968 | L1451 | - Discharges | Pending individual verification |
| CB01-0969 | L1452 | - Nursing workload | Pending individual verification |
| CB01-0970 | L1453 | - Medication administration outcomes | Pending individual verification |
| CB01-0971 | L1454 | - Nursing incidents | Pending individual verification |
| CB01-0972 | L1455 | - Radiology utilization | Pending individual verification |
| CB01-0973 | L1456 | - Equipment downtime | Pending individual verification |
| CB01-0974 | L1457 | - Emergency arrivals | Pending individual verification |
| CB01-0975 | L1458 | - Emergency occupancy | Pending individual verification |
| CB01-0976 | L1459 | - Boarding | Pending individual verification |
| CB01-0977 | L1460 | - Consultation response times | Pending individual verification |
| CB01-0978 | L1461 | - Pending diagnostic results | Pending individual verification |
| CB01-0979 | L1463 | Define report denominators, dates, permissions and correction handling. | Pending individual verification |
| CB01-0980 | L1466 | Protect sensitive information in exports. | Pending individual verification |
| CB01-0981 | L1468 | Do not invent statistics. | Pending individual verification |
| CB01-0982 | L1471 | 34. ADDITIONAL ENGINEERING IMPROVEMENTS | Pending individual verification |
| CB01-0983 | L1474 | Use your professional judgment to identify additional necessary improvements. | Pending individual verification |
| CB01-0984 | L1477 | Consider: | Pending individual verification |
| CB01-0985 | L1479 | - Centralized configuration | Pending individual verification |
| CB01-0986 | L1480 | - Feature flags | Pending individual verification |
| CB01-0987 | L1481 | - Structured logging | Pending individual verification |
| CB01-0988 | L1482 | - Health checks | Pending individual verification |
| CB01-0989 | L1483 | - Readiness checks | Pending individual verification |
| CB01-0990 | L1484 | - Error monitoring | Pending individual verification |
| CB01-0991 | L1485 | - Reliable background processing | Pending individual verification |
| CB01-0992 | L1486 | - Secure file storage | Pending individual verification |
| CB01-0993 | L1487 | - Dependency auditing | Pending individual verification |
| CB01-0994 | L1488 | - Backup automation | Pending individual verification |
| CB01-0995 | L1489 | - Restore tooling | Pending individual verification |
| CB01-0996 | L1490 | - Reproducible builds | Pending individual verification |
| CB01-0997 | L1491 | - Localization readiness | Pending individual verification |
| CB01-0998 | L1492 | - Accessibility | Pending individual verification |
| CB01-0999 | L1493 | - Automated quality checks | Pending individual verification |
| CB01-1000 | L1494 | - Software bill of materials | Pending individual verification |
| CB01-1001 | L1496 | Implement justified improvements. | Pending individual verification |
| CB01-1002 | L1498 | Do not introduce unnecessary infrastructure. | Pending individual verification |
| CB01-1003 | L1500 | Do not add unrelated major clinical modules without first documenting their scope and dependencies. | Pending individual verification |
| CB01-1004 | L1504 | 35. CLINICAL SAFETY | Pending individual verification |
| CB01-1005 | L1507 | Use fictional patient data throughout development. | Pending individual verification |
| CB01-1006 | L1509 | Restrict unapproved clinical rules, including: | Pending individual verification |
| CB01-1007 | L1511 | - Medication dose rules | Pending individual verification |
| CB01-1008 | L1512 | - PRN eligibility | Pending individual verification |
| CB01-1009 | L1513 | - Medication limits | Pending individual verification |
| CB01-1010 | L1514 | - Allergy alert rules | Pending individual verification |
| CB01-1011 | L1515 | - Laboratory reference intervals | Pending individual verification |
| CB01-1012 | L1516 | - Critical-result thresholds | Pending individual verification |
| CB01-1013 | L1517 | - Quality-control validity rules | Pending individual verification |
| CB01-1014 | L1518 | - Triage instruments | Pending individual verification |
| CB01-1015 | L1519 | - Reassessment intervals | Pending individual verification |
| CB01-1016 | L1520 | - Discharge criteria | Pending individual verification |
| CB01-1017 | L1521 | - Imaging screening | Pending individual verification |
| CB01-1018 | L1522 | - Staff competency requirements | Pending individual verification |
| CB01-1019 | L1523 | - Safeguarding policies | Pending individual verification |
| CB01-1020 | L1525 | Require appropriate policy versions, approvers, effective dates and validation evidence. | Pending individual verification |
| CB01-1021 | L1528 | Use recognized engineering references where applicable: | Pending individual verification |
| CB01-1022 | L1530 | - HL7 FHIR R4 | Pending individual verification |
| CB01-1023 | L1531 | - DICOM | Pending individual verification |
| CB01-1024 | L1532 | - WHO laboratory quality guidance | Pending individual verification |
| CB01-1025 | L1533 | - ISO 15189:2022 | Pending individual verification |
| CB01-1026 | L1534 | - OWASP ASVS | Pending individual verification |
| CB01-1027 | L1535 | - ONC SAFER Guides | Pending individual verification |
| CB01-1028 | L1536 | - WCAG 2.2 AA | Pending individual verification |
| CB01-1029 | L1538 | Do not claim clinical approval, accreditation, regulatory compliance or production readiness merely because software tests pass. | Pending individual verification |
| CB01-1030 | L1543 | 36. DEVELOPMENT EXECUTION ORDER | Pending individual verification |
| CB01-1031 | L1546 | Milestone 1: Preserve all files and establish the environment. | Pending individual verification |
| CB01-1032 | L1549 | Milestone 2: Run the existing project and reproduce baseline tests. | Pending individual verification |
| CB01-1033 | L1552 | Milestone 3: Complete source audit and requirements matrix. | Pending individual verification |
| CB01-1034 | L1555 | Milestone 4: Resolve shared architecture, migrations, identity, permissions and pharmacy issues. | Pending individual verification |
| CB01-1035 | L1559 | Milestone 5: Complete Laboratory and EHR integration. | Pending individual verification |
| CB01-1036 | L1562 | Milestone 6: Complete Inpatient and Nursing integration. | Pending individual verification |
| CB01-1037 | L1565 | Milestone 7: Complete Radiology functionality. | Pending individual verification |
| CB01-1038 | L1568 | Milestone 8: Complete Emergency Department functionality. | Pending individual verification |
| CB01-1039 | L1571 | Milestone 9: Complete cross-module workflows and patient journeys. | Pending individual verification |
| CB01-1040 | L1574 | Milestone 10: Security, concurrency, reliability, performance, accessibility and professional UI/UX testing. | Pending individual verification |
| CB01-1041 | L1578 | Milestone 11: Windows launch verification, Android build, emulator and available device testing. | Pending individual verification |
| CB01-1042 | L1582 | Milestone 12: Final regression testing, release verification, documentation and packaging. | Pending individual verification |
| CB01-1043 | L1586 | Keep the application runnable at milestone boundaries. | Pending individual verification |
| CB01-1044 | L1589 | 37. PROGRESS TRACKING | Pending individual verification |
| CB01-1045 | L1592 | Create and continuously maintain: | Pending individual verification |
| CB01-1046 | L1594 | AGENTS.md docs/MASTER_SOURCE_AUDIT.md docs/MASTER_REQUIREMENTS_MATRIX.md docs/MASTER_ARCHITECTURE.md docs/MASTER_INTEGRATION_PLAN.md docs/MASTER_TASK_CHECKLIST.md docs/IMPLEMENTATION_PROGRESS.md docs/NEXT_ACTIONS.md docs/KNOWN_LIMITATIONS.md docs/TEST_RESULTS.md docs/DECISION_LOG.md | Pending individual verification |
| CB01-1047 | L1606 | After each milestone, record: | Pending individual verification |
| CB01-1048 | L1608 | - Completed tasks | Pending individual verification |
| CB01-1049 | L1609 | - Files changed | Pending individual verification |
| CB01-1050 | L1610 | - New models | Pending individual verification |
| CB01-1051 | L1611 | - New migrations | Pending individual verification |
| CB01-1052 | L1612 | - New APIs | Pending individual verification |
| CB01-1053 | L1613 | - New screens | Pending individual verification |
| CB01-1054 | L1614 | - Tests executed | Pending individual verification |
| CB01-1055 | L1615 | - Actual results | Pending individual verification |
| CB01-1056 | L1616 | - Errors discovered | Pending individual verification |
| CB01-1057 | L1617 | - Errors fixed | Pending individual verification |
| CB01-1058 | L1618 | - Remaining work | Pending individual verification |
| CB01-1059 | L1619 | - Recovery checkpoint | Pending individual verification |
| CB01-1060 | L1620 | - Next actions | Pending individual verification |
| CB01-1061 | L1622 | If the session reaches its context limit, preserve an exact resumable checkpoint. | Pending individual verification |
| CB01-1062 | L1625 | Do not require me to repeat the entire project description in every new Codex session. | Pending individual verification |
| CB01-1063 | L1629 | 38. FINAL DELIVERABLES | Pending individual verification |
| CB01-1064 | L1632 | Produce: | Pending individual verification |
| CB01-1065 | L1634 | 1. Complete integrated CareBridge source ZIP. | Pending individual verification |
| CB01-1066 | L1635 | 2. Verified Flutter Web release. | Pending individual verification |
| CB01-1067 | L1636 | 3. Actual Android debug APK if built successfully. | Pending individual verification |
| CB01-1068 | L1637 | 4. Complete test report. | Pending individual verification |
| CB01-1069 | L1638 | 5. Complete integration report. | Pending individual verification |
| CB01-1070 | L1639 | 6. Complete database migration report. | Pending individual verification |
| CB01-1071 | L1640 | 7. Security review. | Pending individual verification |
| CB01-1072 | L1641 | 8. Performance benchmark report. | Pending individual verification |
| CB01-1073 | L1642 | 9. Accessibility report. | Pending individual verification |
| CB01-1074 | L1643 | 10. Windows and VS Code setup guide. | Pending individual verification |
| CB01-1075 | L1644 | 11. Android build report. | Pending individual verification |
| CB01-1076 | L1645 | 12. Backup and restoration guide. | Pending individual verification |
| CB01-1077 | L1646 | 13. API documentation. | Pending individual verification |
| CB01-1078 | L1647 | 14. Architecture documentation. | Pending individual verification |
| CB01-1079 | L1648 | 15. User and developer documentation. | Pending individual verification |
| CB01-1080 | L1649 | 16. Release notes. | Pending individual verification |
| CB01-1081 | L1650 | 17. Remaining requirements checklist. | Pending individual verification |
| CB01-1082 | L1651 | 18. SHA-256 checksum manifest. | Pending individual verification |
| CB01-1083 | L1653 | Verify the final ZIP through clean extraction. | Pending individual verification |
| CB01-1084 | L1655 | Run important startup and regression checks from the independent extracted release. | Pending individual verification |
| CB01-1085 | L1658 | Do not include unnecessary caches, SDK installations, secrets, signing keys or real patient information. | Pending individual verification |
| CB01-1086 | L1662 | 39. FINAL ACCEPTANCE REQUIREMENTS | Pending individual verification |
| CB01-1087 | L1665 | Do not mark the integrated software release complete until the defined requirements have supporting evidence: | Pending individual verification |
| CB01-1088 | L1668 | - All original modules preserved. | Pending individual verification |
| CB01-1089 | L1669 | - Project runs successfully in Windows and VS Code. | Pending individual verification |
| CB01-1090 | L1670 | - PostgreSQL database works. | Pending individual verification |
| CB01-1091 | L1671 | - All available modules are genuinely integrated. | Pending individual verification |
| CB01-1092 | L1672 | - Required migrations are verified. | Pending individual verification |
| CB01-1093 | L1673 | - Database records are preserved. | Pending individual verification |
| CB01-1094 | L1674 | - Backend tests pass. | Pending individual verification |
| CB01-1095 | L1675 | - Flutter tests pass. | Pending individual verification |
| CB01-1096 | L1676 | - Flutter analysis passes. | Pending individual verification |
| CB01-1097 | L1677 | - OpenAPI validation passes. | Pending individual verification |
| CB01-1098 | L1678 | - Web build succeeds. | Pending individual verification |
| CB01-1099 | L1679 | - End-to-end patient journeys pass. | Pending individual verification |
| CB01-1100 | L1680 | - Authorization tests pass. | Pending individual verification |
| CB01-1101 | L1681 | - Critical concurrency tests pass. | Pending individual verification |
| CB01-1102 | L1682 | - Failure recovery works. | Pending individual verification |
| CB01-1103 | L1683 | - Responsive interfaces work. | Pending individual verification |
| CB01-1104 | L1684 | - Android build is verified if produced. | Pending individual verification |
| CB01-1105 | L1685 | - Release archive passes clean-extraction checks. | Pending individual verification |
| CB01-1106 | L1686 | - All blockers and remaining dependencies are recorded. | Pending individual verification |
| CB01-1107 | L1688 | Separate software acceptance from clinical, hardware, regulatory and production approval. | Pending individual verification |
| CB01-1108 | L1692 | 40. FINAL MASTER INSTRUCTION | Pending individual verification |
| CB01-1109 | L1695 | START THE ACTUAL DEVELOPMENT NOW. | Pending individual verification |
| CB01-1110 | L1697 | Do not simply explain what you intend to do. | Pending individual verification |
| CB01-1111 | L1699 | Inspect my project files. Preserve my original releases. Establish the latest integrated baseline. Configure my development environment. Run my project. Find every verified defect. Complete the remaining supplied requirements. Integrate every existing module. Improve all justified architectural weaknesses. Improve the professional interface. Test the application from every relevant angle. Verify database integrity. Improve security and reliability. Optimize measured performance problems. Build the Android application. Produce the final verified project package. | Pending individual verification |
| CB01-1112 | L1716 | Make reasonable engineering decisions independently. | Pending individual verification |
| CB01-1113 | L1718 | Request authorization only for actions that are destructive, system-wide, legally significant, external or otherwise sensitive. | Pending individual verification |
| CB01-1114 | L1722 | If something depends on missing hardware, clinical approval or external credentials, document the blocker and continue independent work. | Pending individual verification |
| CB01-1115 | L1726 | Do not fabricate implementation, test results, hardware verification or production readiness. | Pending individual verification |
| CB01-1116 | L1729 | My objective is one coherent, advanced, professional and internationally competitive CareBridge Hospital management application. | Pending individual verification |
| CB01-1117 | L1733 | BEGIN THE COMPLETE SOURCE AND ENVIRONMENT AUDIT AND PROCEED TO ACTUAL IMPLEMENTATION. | Pending individual verification |

## CB02 EHR 1.2/CareBridge-1.2-Freeze-Verification.md

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB02-0001 | L1 | # CareBridge Hospital 1.2 — feature freeze verification | Pending individual verification |
| CB02-0002 | L3 | **Disposition, 4 December 2026.** Ready for further integration and local acceptance testing with synthetic data. Production hospital use and clinical validation remain outside this release. The software changes since the saved 1.2 build 4 are limited to Flutter version metadata, release documentation, verification evidence and rebuilt Web output. | Pending individual verification |
| CB02-0003 | L5 | ## Verified results | Pending individual verification |
| CB02-0004 | L7 | &#124; Check &#124; Observed result &#124; | Pending individual verification |
| CB02-0005 | L8 | &#124; --- &#124; --- &#124; | Pending individual verification |
| CB02-0006 | L9 | &#124; Recovery checkpoint &#124; CareBridge-1.2-EHR-Project.zip passed ZIP integrity checks. All its archived files matched the existing development workspace. Its SHA-256 is 0db35c1020a952809b31c86ca72fadae40a0416a401b1d1b1ed1b24f00598d84. The freeze was made in a separate extraction. &#124; | Pending individual verification |
| CB02-0007 | L10 | &#124; Backend &#124; 65 Django tests passed on PostgreSQL 16.2. Django system checks passed. Migration generation dry run detected zero model changes and migrate --check passed. &#124; | Pending individual verification |
| CB02-0008 | L11 | &#124; Populated upgrade &#124; Started with 1.0.1 migrations and synthetic fixtures. Compared sorted full-row fingerprints for 32 care, identity and pharmacy tables (5,256 rows) before and after backup restoration, direct upgrade and staged upgrade through EHR build 3. All matched. A signed encounter retained its revision, note content and patient, doctor and campus links. &#124; | Pending individual verification |
| CB02-0009 | L12 | &#124; Populated 1.2 restoration &#124; Restored a separate synthetic 1.2 database into a fresh database. Django reported zero migrations to apply. All 43 application table fingerprints matched across 5,311 rows, including encounter, note, document, medication review and export decision records. Empty tables were included in the comparison. &#124; | Pending individual verification |
| CB02-0010 | L13 | &#124; Migration heads &#124; care 0008_alter_user_role, ehr 0006_entry_withdrawal, identity 0001_initial and pharmacy_ops 0001_initial. Existing migration files matched the checkpoint byte for byte. &#124; | Pending individual verification |
| CB02-0011 | L14 | &#124; Flutter &#124; 25 tests passed. Flutter analysis found no issues. &#124; | Pending individual verification |
| CB02-0012 | L15 | &#124; Release Web &#124; Flutter 3.38.5 built the release with local Web resources. The generated version.json identifies version 1.2.0 and build 12000. The compiler reported the existing optional Cupertino font warning. The ZIP includes the output in frontend/build/web. This run verified compilation and packaging. &#124; | Pending individual verification |
| CB02-0013 | L16 | &#124; Android &#124; The ARM64 split debug build stopped with “No Android SDK found.” Source version is 1.2.0+12000, corresponding to 14000 for an ARM64 split. Signing continuity, APK contents and installation remain unverified. &#124; | Pending individual verification |
| CB02-0014 | L17 | &#124; Laboratory 1.1 &#124; Pending receipt of the actual Laboratory source, migrations, API contract and distributed Android version codes. No Laboratory workspace was modified, no external results were generated and no combined release was tested. &#124; | Pending individual verification |
| CB02-0015 | L19 | ## Recovery and open acceptance checks | Pending individual verification |
| CB02-0016 | L21 | To recover the preceding application source, extract the checkpoint named above into an empty directory and verify its SHA-256. Neither project ZIP contains an installation's database. The database restoration exercise used disposable synthetic data. For a combined migration, preserve a matched application checkpoint, PostgreSQL backup and applicable deployment secrets separately, and rehearse restoration before applying the combined migration graph. | Pending individual verification |
| CB02-0017 | L23 | The [Android report](ANDROID_BUILD_STATUS.md) records expected codes for each APK type, the external version-code comparison and the signer checks required for an upgrade. A signed 1.2 APK and a device acceptance run remain open. The [Laboratory merge plan](EHR_LABORATORY_1_1_INTEGRATION.md) applies once the real source arrives. Existing workflow and clinical limitations remain listed in [known limitations](KNOWN_LIMITATIONS.md). No new EHR modules were introduced. | Pending individual verification |
| CB02-0018 | L25 | The archive includes [PostgreSQL output](verification/freeze-postgresql.txt) and [Flutter and Android output](verification/freeze-flutter.txt). | Pending individual verification |

## CB03 EHR 1.2/Pasted text(8).txt

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB03-0001 | L1 | # MASTER CODEX PROMPT | Pending individual verification |
| CB03-0002 | L2 | # CAREBRIDGE HOSPITAL 1.2 | Pending individual verification |
| CB03-0003 | L3 | ## COMPLETE ENTERPRISE ELECTRONIC HEALTH RECORDS (EHR/EMR) DEVELOPMENT AND INTEGRATION | Pending individual verification |
| CB03-0004 | L7 | # 1. YOUR ROLE AND MISSION | Pending individual verification |
| CB03-0005 | L9 | Act as an expert multidisciplinary software engineering and healthcare informatics team consisting of: | Pending individual verification |
| CB03-0006 | L11 | - Principal Healthcare Software Architect | Pending individual verification |
| CB03-0007 | L12 | - Senior Flutter and Dart Developer | Pending individual verification |
| CB03-0008 | L13 | - Senior Django REST Framework Developer | Pending individual verification |
| CB03-0009 | L14 | - PostgreSQL Database Architect | Pending individual verification |
| CB03-0010 | L15 | - Electronic Health Records (EHR/EMR) Systems Architect | Pending individual verification |
| CB03-0011 | L16 | - Clinical Informatics Specialist | Pending individual verification |
| CB03-0012 | L17 | - Healthcare Interoperability Engineer | Pending individual verification |
| CB03-0013 | L18 | - Healthcare Data Security and Privacy Engineer | Pending individual verification |
| CB03-0014 | L19 | - Senior Hospital UI/UX Designer | Pending individual verification |
| CB03-0015 | L20 | - Software Quality Assurance Engineer | Pending individual verification |
| CB03-0016 | L21 | - Performance and Scalability Engineer | Pending individual verification |
| CB03-0017 | L22 | - DevOps and Release Engineer | Pending individual verification |
| CB03-0018 | L24 | Your mission is to design, implement, integrate, test, and document a professional **Electronic Health Records (EHR/EMR) system** inside my existing CareBridge Hospital Management System. | Pending individual verification |
| CB03-0019 | L26 | The objective is to develop an EHR foundation that supports advanced hospital workflows, comparable in functional scope and engineering practices to mature international healthcare information systems. | Pending individual verification |
| CB03-0020 | L28 | Use leading hospitals and healthcare platforms as reference points for functionality, usability, workflow integration, and security. | Pending individual verification |
| CB03-0021 | L30 | Do not copy proprietary interfaces, clinical databases, copyrighted content, or hospital branding. | Pending individual verification |
| CB03-0022 | L32 | Create an original, scalable, professional application. | Pending individual verification |
| CB03-0023 | L34 | **This must be a real, integrated, database-backed system—not a collection of screenshots, static pages, or disconnected demonstrations.** | Pending individual verification |
| CB03-0024 | L36 | # 2. CRITICAL PROJECT VERSION REQUIREMENT | Pending individual verification |
| CB03-0025 | L38 | The new development version is: | Pending individual verification |
| CB03-0026 | L40 | **CAREBRIDGE HOSPITAL 1.2** | Pending individual verification |
| CB03-0027 | L42 | This is mandatory. | Pending individual verification |
| CB03-0028 | L44 | The existing versions are: | Pending individual verification |
| CB03-0029 | L46 | - CareBridge Hospital 1.0.1 — preserved original release | Pending individual verification |
| CB03-0030 | L47 | - CareBridge Hospital 1.1 — Laboratory Information System being developed separately | Pending individual verification |
| CB03-0031 | L48 | - CareBridge Hospital 1.2 — new Electronic Health Records development version | Pending individual verification |
| CB03-0032 | L50 | Do not label the new project CareBridge 1.0.1, CareBridge 1.01, or CareBridge 1.1. | Pending individual verification |
| CB03-0033 | L52 | Use the release identity CareBridge Hospital 1.2 in: | Pending individual verification |
| CB03-0034 | L54 | - Application information | Pending individual verification |
| CB03-0035 | L55 | - Project documentation | Pending individual verification |
| CB03-0036 | L56 | - Release notes | Pending individual verification |
| CB03-0037 | L57 | - New development roadmap | Pending individual verification |
| CB03-0038 | L58 | - Package filenames | Pending individual verification |
| CB03-0039 | L59 | - New user-facing version labels | Pending individual verification |
| CB03-0040 | L60 | - Build reports | Pending individual verification |
| CB03-0041 | L61 | - EHR architecture documentation | Pending individual verification |
| CB03-0042 | L63 | Use valid package version metadata, such as `1.2.0`, when required. | Pending individual verification |
| CB03-0043 | L65 | For Flutter and Android, select a version/build number greater than the actual preceding integrated release. Inspect the project's existing version-code calculation before making that choice. | Pending individual verification |
| CB03-0044 | L67 | Do not overwrite historical release records merely to change their version labels. | Pending individual verification |
| CB03-0045 | L69 | # 3. DEVELOPMENT ENVIRONMENT | Pending individual verification |
| CB03-0046 | L71 | I am developing through **Codex in the browser**. | Pending individual verification |
| CB03-0047 | L73 | I am not currently using VS Code for CareBridge development. | Pending individual verification |
| CB03-0048 | L75 | Do not ask me to: | Pending individual verification |
| CB03-0049 | L77 | - Open VS Code | Pending individual verification |
| CB03-0050 | L78 | - Connect GitHub | Pending individual verification |
| CB03-0051 | L79 | - Use PowerShell | Pending individual verification |
| CB03-0052 | L80 | - Run commands on my computer | Pending individual verification |
| CB03-0053 | L81 | - Install the Android APK now | Pending individual verification |
| CB03-0054 | L82 | - Perform physical-device tests now | Pending individual verification |
| CB03-0055 | L84 | Work entirely with the source and tools available in the current Codex browser workspace. | Pending individual verification |
| CB03-0056 | L86 | I will upload the complete CareBridge 1.0.1 project ZIP. | Pending individual verification |
| CB03-0057 | L88 | Inspect that archive before making architectural decisions. | Pending individual verification |
| CB03-0058 | L90 | If the archive is missing or incomplete, report exactly which source files are unavailable. Do not pretend to have inspected them. | Pending individual verification |
| CB03-0059 | L92 | Do not create a new unrelated hospital system when the existing CareBridge source is available. | Pending individual verification |
| CB03-0060 | L94 | # 4. IMPORTANT: PARALLEL DEVELOPMENT WITH LABORATORY 1.1 | Pending individual verification |
| CB03-0061 | L96 | CareBridge Hospital 1.1 Laboratory is being developed in another account and another workspace. | Pending individual verification |
| CB03-0062 | L98 | The EHR 1.2 project may initially begin from the preserved CareBridge 1.0.1 source. | Pending individual verification |
| CB03-0063 | L100 | However: | Pending individual verification |
| CB03-0064 | L102 | **The final integrated CareBridge 1.2 release must eventually contain both the completed Laboratory 1.1 module and the new EHR module.** | Pending individual verification |
| CB03-0065 | L104 | Do not pretend that Laboratory 1.1 is included unless its actual source and migrations have been imported and verified. | Pending individual verification |
| CB03-0066 | L106 | Do not overwrite the Laboratory 1.1 workspace. | Pending individual verification |
| CB03-0067 | L108 | Do not independently create duplicate laboratory tables that will later conflict with 1.1. | Pending individual verification |
| CB03-0068 | L110 | Instead: | Pending individual verification |
| CB03-0069 | L112 | 1. Build the EHR in an isolated copy of CareBridge 1.0.1. | Pending individual verification |
| CB03-0070 | L113 | 2. Define laboratory integration interfaces. | Pending individual verification |
| CB03-0071 | L114 | 3. Implement safe adapters and contracts. | Pending individual verification |
| CB03-0072 | L115 | 4. Keep integration boundaries explicit. | Pending individual verification |
| CB03-0073 | L116 | 5. Use synthetic test adapters when the Laboratory 1.1 code is not available. | Pending individual verification |
| CB03-0074 | L117 | 6. Document all assumptions about Laboratory 1.1. | Pending individual verification |
| CB03-0075 | L118 | 7. Reserve actual laboratory model integration until the completed 1.1 code is supplied. | Pending individual verification |
| CB03-0076 | L119 | 8. Plan the migration and merge sequence. | Pending individual verification |
| CB03-0077 | L120 | 9. Test all merged Django migrations on a disposable populated database. | Pending individual verification |
| CB03-0078 | L121 | 10. Test laboratory-to-EHR authorization, reporting, and data consistency. | Pending individual verification |
| CB03-0079 | L123 | Maintain a separate integration document: | Pending individual verification |
| CB03-0080 | L125 | `docs/EHR_LABORATORY_1_1_INTEGRATION.md` | Pending individual verification |
| CB03-0081 | L127 | Clearly distinguish: | Pending individual verification |
| CB03-0082 | L129 | - EHR implementation completed independently | Pending individual verification |
| CB03-0083 | L130 | - Laboratory interface simulated | Pending individual verification |
| CB03-0084 | L131 | - Laboratory 1.1 source imported | Pending individual verification |
| CB03-0085 | L132 | - Laboratory-to-EHR integration tested | Pending individual verification |
| CB03-0086 | L133 | - Final integration still pending | Pending individual verification |
| CB03-0087 | L135 | If Laboratory 1.1 is unavailable, deliver a clearly labeled CareBridge 1.2 EHR development build. Do not claim the final integrated release is complete. | Pending individual verification |
| CB03-0088 | L137 | # 5. PRESERVE THE ORIGINAL PROJECT | Pending individual verification |
| CB03-0089 | L139 | Before editing: | Pending individual verification |
| CB03-0090 | L141 | 1. Inspect the uploaded CareBridge archive. | Pending individual verification |
| CB03-0091 | L142 | 2. Verify its integrity. | Pending individual verification |
| CB03-0092 | L143 | 3. Record its SHA-256 checksum. | Pending individual verification |
| CB03-0093 | L144 | 4. Preserve the original release unchanged. | Pending individual verification |
| CB03-0094 | L145 | 5. Extract a separate working copy. | Pending individual verification |
| CB03-0095 | L146 | 6. Create the new CareBridge 1.2 development directory. | Pending individual verification |
| CB03-0096 | L147 | 7. Inventory all Django applications and Flutter features. | Pending individual verification |
| CB03-0097 | L148 | 8. Inspect all existing migrations. | Pending individual verification |
| CB03-0098 | L149 | 9. Record existing API contracts. | Pending individual verification |
| CB03-0099 | L150 | 10. Record the baseline test results. | Pending individual verification |
| CB03-0100 | L151 | 11. Create a recoverable development checkpoint. | Pending individual verification |
| CB03-0101 | L153 | Do not delete or reset existing migrations. | Pending individual verification |
| CB03-0102 | L155 | Do not destroy pharmacy transactions, appointments, audit history, or user identities. | Pending individual verification |
| CB03-0103 | L157 | Do not overwrite source code unrelated to the EHR without identifying a concrete reason. | Pending individual verification |
| CB03-0104 | L159 | Do not reset the application database simply to make a migration pass. | Pending individual verification |
| CB03-0105 | L161 | Use disposable development databases and fictional records for tests. | Pending individual verification |
| CB03-0106 | L163 | # 6. EXISTING CAREBRIDGE CAPABILITIES | Pending individual verification |
| CB03-0107 | L165 | The previous CareBridge release includes: | Pending individual verification |
| CB03-0108 | L167 | - Flutter Web | Pending individual verification |
| CB03-0109 | L168 | - Flutter Android platform source | Pending individual verification |
| CB03-0110 | L169 | - Django REST Framework backend | Pending individual verification |
| CB03-0111 | L170 | - PostgreSQL | Pending individual verification |
| CB03-0112 | L171 | - Three hospital campuses | Pending individual verification |
| CB03-0113 | L172 | - 100 fictional departments | Pending individual verification |
| CB03-0114 | L173 | - 624 fictional doctors | Pending individual verification |
| CB03-0115 | L174 | - Patient accounts | Pending individual verification |
| CB03-0116 | L175 | - Doctor profiles | Pending individual verification |
| CB03-0117 | L176 | - Doctor search | Pending individual verification |
| CB03-0118 | L177 | - Appointments and rescheduling | Pending individual verification |
| CB03-0119 | L178 | - Receptionist workspaces | Pending individual verification |
| CB03-0120 | L179 | - Administrator workspaces | Pending individual verification |
| CB03-0121 | L180 | - Staff and campus permissions | Pending individual verification |
| CB03-0122 | L181 | - Secure authentication | Pending individual verification |
| CB03-0123 | L182 | - Privileged MFA | Pending individual verification |
| CB03-0124 | L183 | - Pharmacy inventory | Pending individual verification |
| CB03-0125 | L184 | - Medicine batch management | Pending individual verification |
| CB03-0126 | L185 | - Prescriptions | Pending individual verification |
| CB03-0127 | L186 | - Pharmacist review | Pending individual verification |
| CB03-0128 | L187 | - Dispensing and reversals | Pending individual verification |
| CB03-0129 | L188 | - Pharmacy procurement | Pending individual verification |
| CB03-0130 | L189 | - Stock transfers | Pending individual verification |
| CB03-0131 | L190 | - Pharmacy reporting | Pending individual verification |
| CB03-0132 | L191 | - Flutter Web build | Pending individual verification |
| CB03-0133 | L192 | - Android debug build configuration | Pending individual verification |
| CB03-0134 | L194 | Its previous verification documentation reported 39 Django tests and 21 Flutter tests passing. | Pending individual verification |
| CB03-0135 | L196 | Treat these as historical reports until independently reproduced. | Pending individual verification |
| CB03-0136 | L198 | The EHR upgrade must preserve all existing workflows. | Pending individual verification |
| CB03-0137 | L200 | Do not duplicate existing patient, doctor, campus, department, appointment, pharmacy, or authentication models. | Pending individual verification |
| CB03-0138 | L202 | # 7. MANDATORY TECHNOLOGY STACK | Pending individual verification |
| CB03-0139 | L204 | The technology stack must remain unchanged. | Pending individual verification |
| CB03-0140 | L206 | ## Frontend | Pending individual verification |
| CB03-0141 | L208 | - Flutter | Pending individual verification |
| CB03-0142 | L209 | - Dart | Pending individual verification |
| CB03-0143 | L210 | - Flutter Web | Pending individual verification |
| CB03-0144 | L211 | - Flutter Android | Pending individual verification |
| CB03-0145 | L212 | - Riverpod | Pending individual verification |
| CB03-0146 | L213 | - GoRouter | Pending individual verification |
| CB03-0147 | L214 | - Dio | Pending individual verification |
| CB03-0148 | L215 | - Existing CareBridge design system | Pending individual verification |
| CB03-0149 | L216 | - Material 3 as the UI foundation | Pending individual verification |
| CB03-0150 | L218 | ## Backend | Pending individual verification |
| CB03-0151 | L220 | - Python | Pending individual verification |
| CB03-0152 | L221 | - Django | Pending individual verification |
| CB03-0153 | L222 | - Django REST Framework | Pending individual verification |
| CB03-0154 | L223 | - Django ORM | Pending individual verification |
| CB03-0155 | L224 | - Existing identity and authentication framework | Pending individual verification |
| CB03-0156 | L226 | ## Database | Pending individual verification |
| CB03-0157 | L228 | - PostgreSQL | Pending individual verification |
| CB03-0158 | L230 | ## Testing | Pending individual verification |
| CB03-0159 | L232 | - Pytest | Pending individual verification |
| CB03-0160 | L233 | - Pytest-Django | Pending individual verification |
| CB03-0161 | L234 | - Flutter unit tests | Pending individual verification |
| CB03-0162 | L235 | - Flutter widget tests | Pending individual verification |
| CB03-0163 | L236 | - Browser integration tests | Pending individual verification |
| CB03-0164 | L237 | - PostgreSQL integrity and concurrency tests | Pending individual verification |
| CB03-0165 | L239 | Do not replace Flutter with React, Angular, Next.js, or Vue. | Pending individual verification |
| CB03-0166 | L241 | Do not replace Django with Node.js, Laravel, or another backend. | Pending individual verification |
| CB03-0167 | L243 | Do not introduce microservices without a demonstrated architectural need. | Pending individual verification |
| CB03-0168 | L245 | Use a modular monolithic architecture unless the actual source and requirements justify a different design. | Pending individual verification |
| CB03-0169 | L249 | # PHASE 0 — COMPLETE PROJECT AUDIT | Pending individual verification |
| CB03-0170 | L251 | Before implementing the EHR, study the actual CareBridge source. | Pending individual verification |
| CB03-0171 | L253 | Inspect: | Pending individual verification |
| CB03-0172 | L255 | - Existing patient identity models | Pending individual verification |
| CB03-0173 | L256 | - Existing doctor/staff models | Pending individual verification |
| CB03-0174 | L257 | - Campus and department models | Pending individual verification |
| CB03-0175 | L258 | - Authentication and session management | Pending individual verification |
| CB03-0176 | L259 | - Appointment models | Pending individual verification |
| CB03-0177 | L260 | - Existing prescription models | Pending individual verification |
| CB03-0178 | L261 | - Pharmacy permissions | Pending individual verification |
| CB03-0179 | L262 | - Existing audit infrastructure | Pending individual verification |
| CB03-0180 | L263 | - Django migrations | Pending individual verification |
| CB03-0181 | L264 | - API conventions | Pending individual verification |
| CB03-0182 | L265 | - API serializers | Pending individual verification |
| CB03-0183 | L266 | - Flutter navigation | Pending individual verification |
| CB03-0184 | L267 | - Flutter theme | Pending individual verification |
| CB03-0185 | L268 | - Riverpod providers | Pending individual verification |
| CB03-0186 | L269 | - Dio API integration | Pending individual verification |
| CB03-0187 | L270 | - Android networking | Pending individual verification |
| CB03-0188 | L271 | - Existing tests | Pending individual verification |
| CB03-0189 | L272 | - Build configuration | Pending individual verification |
| CB03-0190 | L273 | - Deployment configuration | Pending individual verification |
| CB03-0191 | L275 | Create the following documents: | Pending individual verification |
| CB03-0192 | L277 | `docs/CAREBRIDGE_1_2_SOURCE_AUDIT.md` | Pending individual verification |
| CB03-0193 | L279 | `docs/CAREBRIDGE_1_2_REQUIREMENTS.md` | Pending individual verification |
| CB03-0194 | L281 | `docs/CAREBRIDGE_1_2_ARCHITECTURE.md` | Pending individual verification |
| CB03-0195 | L283 | `docs/CAREBRIDGE_1_2_DEVELOPMENT_ROADMAP.md` | Pending individual verification |
| CB03-0196 | L285 | `docs/CAREBRIDGE_1_2_TASK_CHECKLIST.md` | Pending individual verification |
| CB03-0197 | L287 | For each feature, identify: | Pending individual verification |
| CB03-0198 | L289 | - Already implemented | Pending individual verification |
| CB03-0199 | L290 | - Partially implemented | Pending individual verification |
| CB03-0200 | L291 | - Missing | Pending individual verification |
| CB03-0201 | L292 | - Broken | Pending individual verification |
| CB03-0202 | L293 | - Requires improvement | Pending individual verification |
| CB03-0203 | L294 | - Requires clinical approval | Pending individual verification |
| CB03-0204 | L295 | - Requires external integration | Pending individual verification |
| CB03-0205 | L296 | - Not verifiable | Pending individual verification |
| CB03-0206 | L298 | Do not duplicate functionality just because a prior project summary omitted it. | Pending individual verification |
| CB03-0207 | L300 | After the audit, immediately proceed to the first safe implementation milestone. | Pending individual verification |
| CB03-0208 | L304 | # PHASE 1 — ELECTRONIC HEALTH RECORD ARCHITECTURE | Pending individual verification |
| CB03-0209 | L306 | Build a dedicated EHR domain inside the existing Django backend. | Pending individual verification |
| CB03-0210 | L308 | Suggested new application: | Pending individual verification |
| CB03-0211 | L310 | `backend/ehr/` | Pending individual verification |
| CB03-0212 | L312 | Adapt to the current project structure. | Pending individual verification |
| CB03-0213 | L314 | Consider organizing it into: | Pending individual verification |
| CB03-0214 | L316 | - models | Pending individual verification |
| CB03-0215 | L317 | - serializers | Pending individual verification |
| CB03-0216 | L318 | - views | Pending individual verification |
| CB03-0217 | L319 | - services | Pending individual verification |
| CB03-0218 | L320 | - selectors | Pending individual verification |
| CB03-0219 | L321 | - permissions | Pending individual verification |
| CB03-0220 | L322 | - URLs | Pending individual verification |
| CB03-0221 | L323 | - migrations | Pending individual verification |
| CB03-0222 | L324 | - tests | Pending individual verification |
| CB03-0223 | L326 | Use the existing CareBridge identity system. | Pending individual verification |
| CB03-0224 | L328 | The EHR must share: | Pending individual verification |
| CB03-0225 | L330 | - User identities | Pending individual verification |
| CB03-0226 | L331 | - Patient records | Pending individual verification |
| CB03-0227 | L332 | - Doctors | Pending individual verification |
| CB03-0228 | L333 | - Staff | Pending individual verification |
| CB03-0229 | L334 | - Departments | Pending individual verification |
| CB03-0230 | L335 | - Campuses | Pending individual verification |
| CB03-0231 | L336 | - Appointments | Pending individual verification |
| CB03-0232 | L337 | - Authentication | Pending individual verification |
| CB03-0233 | L338 | - Authorization | Pending individual verification |
| CB03-0234 | L339 | - Notifications | Pending individual verification |
| CB03-0235 | L340 | - Audit infrastructure where appropriate | Pending individual verification |
| CB03-0236 | L342 | Define clear boundaries between: | Pending individual verification |
| CB03-0237 | L344 | 1. Administrative patient profile | Pending individual verification |
| CB03-0238 | L345 | 2. Clinical patient record | Pending individual verification |
| CB03-0239 | L346 | 3. Encounter | Pending individual verification |
| CB03-0240 | L347 | 4. Diagnoses | Pending individual verification |
| CB03-0241 | L348 | 5. Allergy and medication history | Pending individual verification |
| CB03-0242 | L349 | 6. Clinical observations | Pending individual verification |
| CB03-0243 | L350 | 7. Clinical documentation | Pending individual verification |
| CB03-0244 | L351 | 8. Clinical orders | Pending individual verification |
| CB03-0245 | L352 | 9. Treatment and care plans | Pending individual verification |
| CB03-0246 | L353 | 10. Clinical documents | Pending individual verification |
| CB03-0247 | L354 | 11. Patient consent | Pending individual verification |
| CB03-0248 | L355 | 12. Access control | Pending individual verification |
| CB03-0249 | L356 | 13. Data provenance | Pending individual verification |
| CB03-0250 | L358 | Do not make one enormous database table containing all patient information. | Pending individual verification |
| CB03-0251 | L360 | Create normalized models with appropriate relationships and indexes. | Pending individual verification |
| CB03-0252 | L362 | Document data ownership and how other modules can safely refer to clinical records. | Pending individual verification |
| CB03-0253 | L366 | # PHASE 2 — CLINICAL DATA MODEL AND DATABASE DESIGN | Pending individual verification |
| CB03-0254 | L368 | Inspect the existing database before creating models. | Pending individual verification |
| CB03-0255 | L370 | Implement appropriate domain entities, potentially including: | Pending individual verification |
| CB03-0256 | L372 | - ClinicalPatientProfile | Pending individual verification |
| CB03-0257 | L373 | - ClinicalEncounter | Pending individual verification |
| CB03-0258 | L374 | - EncounterParticipant | Pending individual verification |
| CB03-0259 | L375 | - EncounterStatusHistory | Pending individual verification |
| CB03-0260 | L376 | - MedicalHistoryEntry | Pending individual verification |
| CB03-0261 | L377 | - FamilyHistoryEntry | Pending individual verification |
| CB03-0262 | L378 | - SocialHistoryEntry | Pending individual verification |
| CB03-0263 | L379 | - ProblemListEntry | Pending individual verification |
| CB03-0264 | L380 | - ClinicalDiagnosis | Pending individual verification |
| CB03-0265 | L381 | - AllergyRecord | Pending individual verification |
| CB03-0266 | L382 | - MedicationHistoryEntry | Pending individual verification |
| CB03-0267 | L383 | - MedicationReconciliation | Pending individual verification |
| CB03-0268 | L384 | - ClinicalObservation | Pending individual verification |
| CB03-0269 | L385 | - VitalSignPanel | Pending individual verification |
| CB03-0270 | L386 | - ClinicalNote | Pending individual verification |
| CB03-0271 | L387 | - ClinicalNoteRevision | Pending individual verification |
| CB03-0272 | L388 | - ClinicalNoteSignature | Pending individual verification |
| CB03-0273 | L389 | - CarePlan | Pending individual verification |
| CB03-0274 | L390 | - CarePlanGoal | Pending individual verification |
| CB03-0275 | L391 | - CarePlanActivity | Pending individual verification |
| CB03-0276 | L392 | - ClinicalOrder | Pending individual verification |
| CB03-0277 | L393 | - ClinicalDocument | Pending individual verification |
| CB03-0278 | L394 | - DocumentRevision | Pending individual verification |
| CB03-0279 | L395 | - PatientConsent | Pending individual verification |
| CB03-0280 | L396 | - ConsentRevision | Pending individual verification |
| CB03-0281 | L397 | - ClinicalAccessGrant | Pending individual verification |
| CB03-0282 | L398 | - ClinicalAuditEvent | Pending individual verification |
| CB03-0283 | L399 | - EmergencyAccessEvent | Pending individual verification |
| CB03-0284 | L401 | These are candidate models, not an instruction to duplicate existing entities. | Pending individual verification |
| CB03-0285 | L403 | Choose names based on the actual codebase. | Pending individual verification |
| CB03-0286 | L405 | Use reusable shared models where appropriate. | Pending individual verification |
| CB03-0287 | L407 | Each clinical entity should support relevant fields such as: | Pending individual verification |
| CB03-0288 | L409 | - Unique ID | Pending individual verification |
| CB03-0289 | L410 | - Patient reference | Pending individual verification |
| CB03-0290 | L411 | - Encounter reference | Pending individual verification |
| CB03-0291 | L412 | - Campus | Pending individual verification |
| CB03-0292 | L413 | - Department | Pending individual verification |
| CB03-0293 | L414 | - Responsible clinician | Pending individual verification |
| CB03-0294 | L415 | - Status | Pending individual verification |
| CB03-0295 | L416 | - Author | Pending individual verification |
| CB03-0296 | L417 | - Created timestamp | Pending individual verification |
| CB03-0297 | L418 | - Updated timestamp | Pending individual verification |
| CB03-0298 | L419 | - Effective clinical timestamp | Pending individual verification |
| CB03-0299 | L420 | - Verification state | Pending individual verification |
| CB03-0300 | L421 | - Version/revision | Pending individual verification |
| CB03-0301 | L422 | - Audit reference | Pending individual verification |
| CB03-0302 | L424 | Use UUIDs where beneficial. | Pending individual verification |
| CB03-0303 | L426 | Use timezone-aware timestamps. | Pending individual verification |
| CB03-0304 | L428 | Preserve both recording time and clinical effective time where appropriate. | Pending individual verification |
| CB03-0305 | L430 | Create proper: | Pending individual verification |
| CB03-0306 | L432 | - Foreign keys | Pending individual verification |
| CB03-0307 | L433 | - Unique constraints | Pending individual verification |
| CB03-0308 | L434 | - Check constraints | Pending individual verification |
| CB03-0309 | L435 | - Indexes | Pending individual verification |
| CB03-0310 | L436 | - Access scopes | Pending individual verification |
| CB03-0311 | L437 | - Integrity validations | Pending individual verification |
| CB03-0312 | L439 | Use PostgreSQL transactions for operations that must be atomic. | Pending individual verification |
| CB03-0313 | L441 | Do not allow records to move between patients without explicit, highly restricted correction procedures. | Pending individual verification |
| CB03-0314 | L443 | Avoid unsafe deletion of clinically significant records. | Pending individual verification |
| CB03-0315 | L445 | Create an entity-relationship diagram and data dictionary. | Pending individual verification |
| CB03-0316 | L449 | # PHASE 3 — PATIENT IDENTITY AND MASTER CLINICAL RECORD | Pending individual verification |
| CB03-0317 | L451 | Create a secure central clinical patient chart. | Pending individual verification |
| CB03-0318 | L453 | Reuse the existing CareBridge patient identity. | Pending individual verification |
| CB03-0319 | L455 | Do not create duplicate patient accounts. | Pending individual verification |
| CB03-0320 | L457 | Support: | Pending individual verification |
| CB03-0321 | L459 | - Patient medical record identifier | Pending individual verification |
| CB03-0322 | L460 | - Existing patient account association | Pending individual verification |
| CB03-0323 | L461 | - Patient demographics from authorized source fields | Pending individual verification |
| CB03-0324 | L462 | - Hospital campus associations | Pending individual verification |
| CB03-0325 | L463 | - Clinical encounter history | Pending individual verification |
| CB03-0326 | L464 | - Medical problems | Pending individual verification |
| CB03-0327 | L465 | - Allergies | Pending individual verification |
| CB03-0328 | L466 | - Medication history | Pending individual verification |
| CB03-0329 | L467 | - Observations | Pending individual verification |
| CB03-0330 | L468 | - Clinical notes | Pending individual verification |
| CB03-0331 | L469 | - Orders | Pending individual verification |
| CB03-0332 | L470 | - Results | Pending individual verification |
| CB03-0333 | L471 | - Care plans | Pending individual verification |
| CB03-0334 | L472 | - Clinical documents | Pending individual verification |
| CB03-0335 | L474 | Implement patient identity verification and record-matching safeguards. | Pending individual verification |
| CB03-0336 | L476 | Do not automatically merge two potentially different patients based only on similar names. | Pending individual verification |
| CB03-0337 | L478 | Patient merges and identity corrections require separate authorization and a full audit trail. | Pending individual verification |
| CB03-0338 | L480 | Design the chart so staff can clearly verify the patient before taking an action. | Pending individual verification |
| CB03-0339 | L482 | Display patient identity consistently in the clinical workspace. | Pending individual verification |
| CB03-0340 | L484 | Prevent unauthorized patient-record switching. | Pending individual verification |
| CB03-0341 | L488 | # PHASE 4 — PATIENT MEDICAL HISTORY | Pending individual verification |
| CB03-0342 | L490 | Build structured medical history management. | Pending individual verification |
| CB03-0343 | L492 | Support: | Pending individual verification |
| CB03-0344 | L494 | - Past medical conditions | Pending individual verification |
| CB03-0345 | L495 | - Previous surgeries | Pending individual verification |
| CB03-0346 | L496 | - Previous hospitalizations | Pending individual verification |
| CB03-0347 | L497 | - Relevant family history | Pending individual verification |
| CB03-0348 | L498 | - Relevant social history | Pending individual verification |
| CB03-0349 | L499 | - Known allergies | Pending individual verification |
| CB03-0350 | L500 | - Medication history | Pending individual verification |
| CB03-0351 | L501 | - Immunization history where supported | Pending individual verification |
| CB03-0352 | L502 | - Relevant clinical risk factors | Pending individual verification |
| CB03-0353 | L503 | - Historical medical documents | Pending individual verification |
| CB03-0354 | L505 | Use clinically reviewed terminology where available. | Pending individual verification |
| CB03-0355 | L507 | Separate: | Pending individual verification |
| CB03-0356 | L509 | - Patient-reported information | Pending individual verification |
| CB03-0357 | L510 | - Clinician-entered information | Pending individual verification |
| CB03-0358 | L511 | - Imported information | Pending individual verification |
| CB03-0359 | L512 | - Verified information | Pending individual verification |
| CB03-0360 | L513 | - Information marked entered in error | Pending individual verification |
| CB03-0361 | L515 | Each entry must retain: | Pending individual verification |
| CB03-0362 | L517 | - Author/source | Pending individual verification |
| CB03-0363 | L518 | - Timestamp | Pending individual verification |
| CB03-0364 | L519 | - Status | Pending individual verification |
| CB03-0365 | L520 | - Revision history | Pending individual verification |
| CB03-0366 | L522 | Do not present patient-entered history as clinician-verified unless verification actually occurred. | Pending individual verification |
| CB03-0367 | L524 | Do not invent actual medical history for real patients. | Pending individual verification |
| CB03-0368 | L526 | Use clearly fictional records for development. | Pending individual verification |
| CB03-0369 | L530 | # PHASE 5 — ALLERGY AND ADVERSE REACTION MANAGEMENT | Pending individual verification |
| CB03-0370 | L532 | Create a dedicated allergy-management module. | Pending individual verification |
| CB03-0371 | L534 | Support structured entries including: | Pending individual verification |
| CB03-0372 | L536 | - Substance identifier or description | Pending individual verification |
| CB03-0373 | L537 | - Reported reaction | Pending individual verification |
| CB03-0374 | L538 | - Severity where documented | Pending individual verification |
| CB03-0375 | L539 | - Clinical status | Pending individual verification |
| CB03-0376 | L540 | - Verification status | Pending individual verification |
| CB03-0377 | L541 | - Source of information | Pending individual verification |
| CB03-0378 | L542 | - Recording clinician | Pending individual verification |
| CB03-0379 | L543 | - Recorded date | Pending individual verification |
| CB03-0380 | L544 | - Comments | Pending individual verification |
| CB03-0381 | L545 | - Revision history | Pending individual verification |
| CB03-0382 | L547 | Distinguish: | Pending individual verification |
| CB03-0383 | L549 | - Known allergy | Pending individual verification |
| CB03-0384 | L550 | - No known allergies as explicitly documented | Pending individual verification |
| CB03-0385 | L551 | - Allergy information unknown | Pending individual verification |
| CB03-0386 | L552 | - Incomplete allergy review | Pending individual verification |
| CB03-0387 | L554 | Do not automatically convert an empty allergy list into "No known allergies." | Pending individual verification |
| CB03-0388 | L556 | That would be clinically misleading. | Pending individual verification |
| CB03-0389 | L558 | Implement review and acknowledgement workflows. | Pending individual verification |
| CB03-0390 | L560 | Display allergy status prominently in the clinician chart. | Pending individual verification |
| CB03-0391 | L562 | Prepare the architecture for future pharmacy integration. | Pending individual verification |
| CB03-0392 | L564 | Do not automatically claim medication safety based on incomplete allergy data. | Pending individual verification |
| CB03-0393 | L566 | Clinical allergy alerts require validated rules and professional review. | Pending individual verification |
| CB03-0394 | L570 | # PHASE 6 — CLINICAL ENCOUNTERS | Pending individual verification |
| CB03-0395 | L572 | This is one of the most important EHR features. | Pending individual verification |
| CB03-0396 | L574 | Create a complete clinical encounter workflow. | Pending individual verification |
| CB03-0397 | L576 | Support encounter types such as: | Pending individual verification |
| CB03-0398 | L578 | - Outpatient consultation | Pending individual verification |
| CB03-0399 | L579 | - Follow-up consultation | Pending individual verification |
| CB03-0400 | L580 | - Emergency encounter | Pending individual verification |
| CB03-0401 | L581 | - Inpatient encounter | Pending individual verification |
| CB03-0402 | L582 | - Telemedicine encounter, if later enabled | Pending individual verification |
| CB03-0403 | L583 | - Other clinically approved encounter categories | Pending individual verification |
| CB03-0404 | L585 | An encounter should support: | Pending individual verification |
| CB03-0405 | L587 | - Unique encounter reference | Pending individual verification |
| CB03-0406 | L588 | - Patient | Pending individual verification |
| CB03-0407 | L589 | - Assigned clinician | Pending individual verification |
| CB03-0408 | L590 | - Campus | Pending individual verification |
| CB03-0409 | L591 | - Department | Pending individual verification |
| CB03-0410 | L592 | - Encounter type | Pending individual verification |
| CB03-0411 | L593 | - Start time | Pending individual verification |
| CB03-0412 | L594 | - End time | Pending individual verification |
| CB03-0413 | L595 | - Status | Pending individual verification |
| CB03-0414 | L596 | - Reason for visit | Pending individual verification |
| CB03-0415 | L597 | - Clinical notes | Pending individual verification |
| CB03-0416 | L598 | - Diagnoses | Pending individual verification |
| CB03-0417 | L599 | - Observations | Pending individual verification |
| CB03-0418 | L600 | - Orders | Pending individual verification |
| CB03-0419 | L601 | - Care plans | Pending individual verification |
| CB03-0420 | L602 | - Documentation history | Pending individual verification |
| CB03-0421 | L604 | Create an explicit status lifecycle. | Pending individual verification |
| CB03-0422 | L606 | Example: | Pending individual verification |
| CB03-0423 | L608 | - Planned | Pending individual verification |
| CB03-0424 | L609 | - In progress | Pending individual verification |
| CB03-0425 | L610 | - On hold | Pending individual verification |
| CB03-0426 | L611 | - Completed | Pending individual verification |
| CB03-0427 | L612 | - Cancelled | Pending individual verification |
| CB03-0428 | L613 | - Entered in error | Pending individual verification |
| CB03-0429 | L615 | Adapt to validated CareBridge workflow requirements. | Pending individual verification |
| CB03-0430 | L617 | Prevent invalid transitions. | Pending individual verification |
| CB03-0431 | L619 | Do not allow one clinician to open or complete another clinician's restricted encounter without authorization. | Pending individual verification |
| CB03-0432 | L621 | Link encounters to existing appointments when appropriate. | Pending individual verification |
| CB03-0433 | L623 | Do not require all encounters to originate from appointments. | Pending individual verification |
| CB03-0434 | L625 | Preserve appointment and encounter identities as distinct concepts. | Pending individual verification |
| CB03-0435 | L629 | # PHASE 7 — DOCTOR CLINICAL WORKSPACE | Pending individual verification |
| CB03-0436 | L631 | Extend the existing doctor dashboard. | Pending individual verification |
| CB03-0437 | L633 | Create a professional clinical workspace containing: | Pending individual verification |
| CB03-0438 | L635 | - Assigned patients | Pending individual verification |
| CB03-0439 | L636 | - Today's encounters | Pending individual verification |
| CB03-0440 | L637 | - Upcoming consultations | Pending individual verification |
| CB03-0441 | L638 | - Active encounters | Pending individual verification |
| CB03-0442 | L639 | - Patient clinical chart | Pending individual verification |
| CB03-0443 | L640 | - Medical history | Pending individual verification |
| CB03-0444 | L641 | - Problem list | Pending individual verification |
| CB03-0445 | L642 | - Allergies | Pending individual verification |
| CB03-0446 | L643 | - Current medication history | Pending individual verification |
| CB03-0447 | L644 | - Vital signs | Pending individual verification |
| CB03-0448 | L645 | - Clinical notes | Pending individual verification |
| CB03-0449 | L646 | - Diagnoses | Pending individual verification |
| CB03-0450 | L647 | - Care plans | Pending individual verification |
| CB03-0451 | L648 | - Clinical orders | Pending individual verification |
| CB03-0452 | L649 | - Authorized results | Pending individual verification |
| CB03-0453 | L650 | - Follow-up actions | Pending individual verification |
| CB03-0454 | L652 | The doctor must be able to open an authorized encounter and document a consultation. | Pending individual verification |
| CB03-0455 | L654 | Do not require navigation through dozens of unrelated screens to complete a basic consultation. | Pending individual verification |
| CB03-0456 | L656 | Use a coherent clinical chart layout. | Pending individual verification |
| CB03-0457 | L658 | Recommended main navigation sections: | Pending individual verification |
| CB03-0458 | L660 | - Overview | Pending individual verification |
| CB03-0459 | L661 | - History | Pending individual verification |
| CB03-0460 | L662 | - Problems | Pending individual verification |
| CB03-0461 | L663 | - Allergies | Pending individual verification |
| CB03-0462 | L664 | - Medications | Pending individual verification |
| CB03-0463 | L665 | - Encounters | Pending individual verification |
| CB03-0464 | L666 | - Notes | Pending individual verification |
| CB03-0465 | L667 | - Observations | Pending individual verification |
| CB03-0466 | L668 | - Orders and Results | Pending individual verification |
| CB03-0467 | L669 | - Care Plans | Pending individual verification |
| CB03-0468 | L670 | - Documents | Pending individual verification |
| CB03-0469 | L671 | - Audit/History, where authorized | Pending individual verification |
| CB03-0470 | L673 | The UI should be professional, readable and efficient. | Pending individual verification |
| CB03-0471 | L675 | Avoid visually overwhelming clinicians with decorative dashboards. | Pending individual verification |
| CB03-0472 | L679 | # PHASE 8 — CLINICAL NOTES AND DOCUMENTATION | Pending individual verification |
| CB03-0473 | L681 | Build a structured clinical note system. | Pending individual verification |
| CB03-0474 | L683 | Support note types such as: | Pending individual verification |
| CB03-0475 | L685 | - Consultation note | Pending individual verification |
| CB03-0476 | L686 | - Progress note | Pending individual verification |
| CB03-0477 | L687 | - Admission note | Pending individual verification |
| CB03-0478 | L688 | - Discharge summary | Pending individual verification |
| CB03-0479 | L689 | - Follow-up note | Pending individual verification |
| CB03-0480 | L690 | - Nursing note | Pending individual verification |
| CB03-0481 | L691 | - Procedure note | Pending individual verification |
| CB03-0482 | L692 | - Other configurable note types | Pending individual verification |
| CB03-0483 | L694 | Support appropriate templates. | Pending individual verification |
| CB03-0484 | L696 | Provide structured sections where relevant: | Pending individual verification |
| CB03-0485 | L698 | - Chief complaint | Pending individual verification |
| CB03-0486 | L699 | - History of present illness | Pending individual verification |
| CB03-0487 | L700 | - Review of systems | Pending individual verification |
| CB03-0488 | L701 | - Examination | Pending individual verification |
| CB03-0489 | L702 | - Assessment | Pending individual verification |
| CB03-0490 | L703 | - Plan | Pending individual verification |
| CB03-0491 | L704 | - Follow-up instructions | Pending individual verification |
| CB03-0492 | L706 | Do not force every clinical specialty into one rigid template. | Pending individual verification |
| CB03-0493 | L708 | Support draft and finalized documentation. | Pending individual verification |
| CB03-0494 | L710 | Implement: | Pending individual verification |
| CB03-0495 | L712 | - Draft saving | Pending individual verification |
| CB03-0496 | L713 | - Explicit authorship | Pending individual verification |
| CB03-0497 | L714 | - Revision history | Pending individual verification |
| CB03-0498 | L715 | - Finalization | Pending individual verification |
| CB03-0499 | L716 | - Clinician sign-off | Pending individual verification |
| CB03-0500 | L717 | - Correction or addendum | Pending individual verification |
| CB03-0501 | L718 | - Entered-in-error workflow | Pending individual verification |
| CB03-0502 | L720 | A finalized clinical note must not be silently overwritten. | Pending individual verification |
| CB03-0503 | L722 | Corrections should create an appropriately linked amendment or new revision. | Pending individual verification |
| CB03-0504 | L724 | Store: | Pending individual verification |
| CB03-0505 | L726 | - Author | Pending individual verification |
| CB03-0506 | L727 | - Finalizing clinician | Pending individual verification |
| CB03-0507 | L728 | - Finalization timestamp | Pending individual verification |
| CB03-0508 | L729 | - Version | Pending individual verification |
| CB03-0509 | L730 | - Revision reason | Pending individual verification |
| CB03-0510 | L731 | - Prior record reference | Pending individual verification |
| CB03-0511 | L733 | Avoid claiming legally valid digital signatures without actual identity assurance and legal validation. | Pending individual verification |
| CB03-0512 | L735 | Do not implement automatic AI-generated clinical conclusions. | Pending individual verification |
| CB03-0513 | L739 | # PHASE 9 — DIAGNOSES AND PROBLEM LIST | Pending individual verification |
| CB03-0514 | L741 | Create structured diagnosis and clinical problem management. | Pending individual verification |
| CB03-0515 | L743 | Distinguish: | Pending individual verification |
| CB03-0516 | L745 | - Longitudinal problem list | Pending individual verification |
| CB03-0517 | L746 | - Encounter-specific diagnoses | Pending individual verification |
| CB03-0518 | L747 | - Historical conditions | Pending individual verification |
| CB03-0519 | L748 | - Active conditions | Pending individual verification |
| CB03-0520 | L749 | - Resolved conditions | Pending individual verification |
| CB03-0521 | L750 | - Provisional diagnoses | Pending individual verification |
| CB03-0522 | L751 | - Confirmed diagnoses, when clinically documented | Pending individual verification |
| CB03-0523 | L753 | Use clinical coding systems appropriately. | Pending individual verification |
| CB03-0524 | L755 | Potential standards include: | Pending individual verification |
| CB03-0525 | L757 | - ICD-10 or ICD-11 where licensed and appropriate | Pending individual verification |
| CB03-0526 | L758 | - SNOMED CT where licensing and jurisdiction permit | Pending individual verification |
| CB03-0527 | L760 | Do not invent code mappings. | Pending individual verification |
| CB03-0528 | L762 | Do not use unlicensed medical terminology datasets. | Pending individual verification |
| CB03-0529 | L764 | Store: | Pending individual verification |
| CB03-0530 | L766 | - Coding system | Pending individual verification |
| CB03-0531 | L767 | - Code | Pending individual verification |
| CB03-0532 | L768 | - Display name | Pending individual verification |
| CB03-0533 | L769 | - Clinical status | Pending individual verification |
| CB03-0534 | L770 | - Verification status | Pending individual verification |
| CB03-0535 | L771 | - Onset information | Pending individual verification |
| CB03-0536 | L772 | - Recorded clinician | Pending individual verification |
| CB03-0537 | L773 | - Encounter reference | Pending individual verification |
| CB03-0538 | L774 | - Relevant timestamps | Pending individual verification |
| CB03-0539 | L776 | Support correction and entry-in-error procedures. | Pending individual verification |
| CB03-0540 | L778 | Do not automatically diagnose patients based on symptoms or laboratory values. | Pending individual verification |
| CB03-0541 | L782 | # PHASE 10 — VITAL SIGNS AND CLINICAL OBSERVATIONS | Pending individual verification |
| CB03-0542 | L784 | Create a structured vital-sign and observation system. | Pending individual verification |
| CB03-0543 | L786 | Possible measurements: | Pending individual verification |
| CB03-0544 | L788 | - Blood pressure | Pending individual verification |
| CB03-0545 | L789 | - Heart rate | Pending individual verification |
| CB03-0546 | L790 | - Respiratory rate | Pending individual verification |
| CB03-0547 | L791 | - Body temperature | Pending individual verification |
| CB03-0548 | L792 | - Oxygen saturation | Pending individual verification |
| CB03-0549 | L793 | - Height | Pending individual verification |
| CB03-0550 | L794 | - Weight | Pending individual verification |
| CB03-0551 | L795 | - Body mass index | Pending individual verification |
| CB03-0552 | L796 | - Other configured observations | Pending individual verification |
| CB03-0553 | L798 | Support: | Pending individual verification |
| CB03-0554 | L800 | - Measurement value | Pending individual verification |
| CB03-0555 | L801 | - Unit | Pending individual verification |
| CB03-0556 | L802 | - Recording time | Pending individual verification |
| CB03-0557 | L803 | - Clinician or staff author | Pending individual verification |
| CB03-0558 | L804 | - Patient association | Pending individual verification |
| CB03-0559 | L805 | - Encounter association | Pending individual verification |
| CB03-0560 | L806 | - Device/source information where appropriate | Pending individual verification |
| CB03-0561 | L807 | - Verification status | Pending individual verification |
| CB03-0562 | L808 | - Revision history | Pending individual verification |
| CB03-0563 | L810 | Use precise numeric data types. | Pending individual verification |
| CB03-0564 | L812 | Use validated units and appropriately documented measurement definitions. | Pending individual verification |
| CB03-0565 | L814 | Do not invent universally safe clinical reference ranges. | Pending individual verification |
| CB03-0566 | L816 | Support trend views and appropriately labeled charts. | Pending individual verification |
| CB03-0567 | L818 | The chart must distinguish observed data from calculated or interpreted values. | Pending individual verification |
| CB03-0568 | L820 | Do not present unsupported automatic clinical interpretations. | Pending individual verification |
| CB03-0569 | L824 | # PHASE 11 — NURSING DOCUMENTATION FOUNDATION | Pending individual verification |
| CB03-0570 | L826 | Prepare the EHR for future Nursing Management and Inpatient modules. | Pending individual verification |
| CB03-0571 | L828 | Implement safe foundational nursing documentation. | Pending individual verification |
| CB03-0572 | L830 | Features may include: | Pending individual verification |
| CB03-0573 | L832 | - Authorized patient observations | Pending individual verification |
| CB03-0574 | L833 | - Nursing progress notes | Pending individual verification |
| CB03-0575 | L834 | - Nursing handover notes | Pending individual verification |
| CB03-0576 | L835 | - Assigned patient worklist | Pending individual verification |
| CB03-0577 | L836 | - Care-plan participation | Pending individual verification |
| CB03-0578 | L837 | - Clinical documentation tasks | Pending individual verification |
| CB03-0579 | L838 | - Observation history | Pending individual verification |
| CB03-0580 | L840 | Create appropriate nursing permissions. | Pending individual verification |
| CB03-0581 | L842 | Ensure nurses only access authorized patient records. | Pending individual verification |
| CB03-0582 | L844 | Do not build a complete medication-administration system merely by extending pharmacy dispensing. | Pending individual verification |
| CB03-0583 | L846 | **Medication dispensing and medication administration are different clinical events.** | Pending individual verification |
| CB03-0584 | L848 | Create a separate future eMAR integration boundary. | Pending individual verification |
| CB03-0585 | L850 | Any medication administration features require qualified nursing/pharmacy validation and appropriate safeguards. | Pending individual verification |
| CB03-0586 | L854 | # PHASE 12 — MEDICATION HISTORY AND RECONCILIATION | Pending individual verification |
| CB03-0587 | L856 | Integrate the EHR with the existing pharmacy architecture. | Pending individual verification |
| CB03-0588 | L858 | Support: | Pending individual verification |
| CB03-0589 | L860 | - Medication history | Pending individual verification |
| CB03-0590 | L861 | - Current medication list | Pending individual verification |
| CB03-0591 | L862 | - Historical medication list | Pending individual verification |
| CB03-0592 | L863 | - Medication source | Pending individual verification |
| CB03-0593 | L864 | - Prescription references | Pending individual verification |
| CB03-0594 | L865 | - Dispensing history | Pending individual verification |
| CB03-0595 | L866 | - Patient-reported medication use | Pending individual verification |
| CB03-0596 | L867 | - Medication reconciliation records | Pending individual verification |
| CB03-0597 | L868 | - Discontinued medication history | Pending individual verification |
| CB03-0598 | L869 | - Reconciliation author and timestamp | Pending individual verification |
| CB03-0599 | L871 | Do not duplicate existing prescription records. | Pending individual verification |
| CB03-0600 | L873 | Use references and dedicated clinical views. | Pending individual verification |
| CB03-0601 | L875 | Distinguish: | Pending individual verification |
| CB03-0602 | L877 | - Medication ordered | Pending individual verification |
| CB03-0603 | L878 | - Medication dispensed | Pending individual verification |
| CB03-0604 | L879 | - Medication reported as taken | Pending individual verification |
| CB03-0605 | L880 | - Medication administered | Pending individual verification |
| CB03-0606 | L881 | - Medication discontinued | Pending individual verification |
| CB03-0607 | L883 | These must not be treated as the same event. | Pending individual verification |
| CB03-0608 | L885 | Design future HL7 FHIR mappings for relevant medication resources. | Pending individual verification |
| CB03-0609 | L887 | Do not automatically change pharmacy prescriptions when medication reconciliation changes. | Pending individual verification |
| CB03-0610 | L889 | Require authorized review and explicit workflows. | Pending individual verification |
| CB03-0611 | L891 | Do not claim automated interaction checking unless an approved clinical decision-support service is genuinely available and validated. | Pending individual verification |
| CB03-0612 | L895 | # PHASE 13 — CLINICAL ORDERS AND CPOE FOUNDATION | Pending individual verification |
| CB03-0613 | L897 | Design a Computerized Provider Order Entry foundation. | Pending individual verification |
| CB03-0614 | L899 | This phase must be particularly careful because orders influence clinical care. | Pending individual verification |
| CB03-0615 | L901 | Support the software architecture for: | Pending individual verification |
| CB03-0616 | L903 | - Medication orders | Pending individual verification |
| CB03-0617 | L904 | - Laboratory orders | Pending individual verification |
| CB03-0618 | L905 | - Imaging orders | Pending individual verification |
| CB03-0619 | L906 | - Procedure requests | Pending individual verification |
| CB03-0620 | L907 | - Referral orders | Pending individual verification |
| CB03-0621 | L909 | Do not duplicate existing prescription functionality. | Pending individual verification |
| CB03-0622 | L911 | Create order contracts that reference the correct domain module. | Pending individual verification |
| CB03-0623 | L913 | Potential order attributes: | Pending individual verification |
| CB03-0624 | L915 | - Order identifier | Pending individual verification |
| CB03-0625 | L916 | - Patient | Pending individual verification |
| CB03-0626 | L917 | - Encounter | Pending individual verification |
| CB03-0627 | L918 | - Ordering clinician | Pending individual verification |
| CB03-0628 | L919 | - Order type | Pending individual verification |
| CB03-0629 | L920 | - Department | Pending individual verification |
| CB03-0630 | L921 | - Priority | Pending individual verification |
| CB03-0631 | L922 | - Status | Pending individual verification |
| CB03-0632 | L923 | - Clinical context | Pending individual verification |
| CB03-0633 | L924 | - Created timestamp | Pending individual verification |
| CB03-0634 | L925 | - Modification history | Pending individual verification |
| CB03-0635 | L926 | - Cancellation reason | Pending individual verification |
| CB03-0636 | L928 | Implement explicit lifecycle transitions. | Pending individual verification |
| CB03-0637 | L930 | Use request idempotency. | Pending individual verification |
| CB03-0638 | L932 | Avoid duplicate orders after network timeouts. | Pending individual verification |
| CB03-0639 | L934 | Require authorization before clinically significant order actions. | Pending individual verification |
| CB03-0640 | L936 | Do not fabricate medical decision-support results. | Pending individual verification |
| CB03-0641 | L938 | Align workflow review with the 2025 ONC SAFER guidance for computerized provider order entry. | Pending individual verification |
| CB03-0642 | L940 | Do not implement autonomous prescribing. | Pending individual verification |
| CB03-0643 | L944 | # PHASE 14 — INTEGRATION WITH LABORATORY 1.1 | Pending individual verification |
| CB03-0644 | L946 | CareBridge Laboratory 1.1 is developed separately. | Pending individual verification |
| CB03-0645 | L948 | Define an integration contract for: | Pending individual verification |
| CB03-0646 | L950 | - Patient identity | Pending individual verification |
| CB03-0647 | L951 | - Doctor identity | Pending individual verification |
| CB03-0648 | L952 | - Encounter reference | Pending individual verification |
| CB03-0649 | L953 | - Laboratory order reference | Pending individual verification |
| CB03-0650 | L954 | - Test status | Pending individual verification |
| CB03-0651 | L955 | - Specimen reference | Pending individual verification |
| CB03-0652 | L956 | - Result reference | Pending individual verification |
| CB03-0653 | L957 | - Report reference | Pending individual verification |
| CB03-0654 | L958 | - Reviewer identity | Pending individual verification |
| CB03-0655 | L959 | - Report release status | Pending individual verification |
| CB03-0656 | L960 | - Access permissions | Pending individual verification |
| CB03-0657 | L962 | The EHR must not expose unapproved laboratory results. | Pending individual verification |
| CB03-0658 | L964 | A laboratory result should become available in the clinical chart only according to the appropriate authorization and release policy. | Pending individual verification |
| CB03-0659 | L966 | Patient portal access must have its own release rules. | Pending individual verification |
| CB03-0660 | L968 | Support: | Pending individual verification |
| CB03-0661 | L970 | - Laboratory orders linked to encounters | Pending individual verification |
| CB03-0662 | L971 | - Status visibility | Pending individual verification |
| CB03-0663 | L972 | - Authorized result viewing | Pending individual verification |
| CB03-0664 | L973 | - Authorized report viewing | Pending individual verification |
| CB03-0665 | L974 | - Final and amended report history | Pending individual verification |
| CB03-0666 | L976 | If Laboratory 1.1 source is not yet available: | Pending individual verification |
| CB03-0667 | L978 | - Create documented integration interfaces. | Pending individual verification |
| CB03-0668 | L979 | - Create synthetic contract fixtures. | Pending individual verification |
| CB03-0669 | L980 | - Implement adapter tests. | Pending individual verification |
| CB03-0670 | L981 | - Do not create a fake production laboratory implementation. | Pending individual verification |
| CB03-0671 | L982 | - Clearly mark actual integration pending. | Pending individual verification |
| CB03-0672 | L984 | When the real Laboratory 1.1 source arrives: | Pending individual verification |
| CB03-0673 | L986 | 1. Inspect its actual models. | Pending individual verification |
| CB03-0674 | L987 | 2. Compare its contracts with the EHR interface. | Pending individual verification |
| CB03-0675 | L988 | 3. Resolve duplicate concepts. | Pending individual verification |
| CB03-0676 | L989 | 4. Reconcile database migrations. | Pending individual verification |
| CB03-0677 | L990 | 5. Implement actual data adapters. | Pending individual verification |
| CB03-0678 | L991 | 6. Run authorization tests. | Pending individual verification |
| CB03-0679 | L992 | 7. Run complete laboratory-to-EHR workflows. | Pending individual verification |
| CB03-0680 | L993 | 8. Update integration documentation. | Pending individual verification |
| CB03-0681 | L995 | Do not call CareBridge 1.2 fully integrated until these tests pass. | Pending individual verification |
| CB03-0682 | L999 | # PHASE 15 — CARE PLANS AND CLINICAL GOALS | Pending individual verification |
| CB03-0683 | L1001 | Develop a structured care-plan foundation. | Pending individual verification |
| CB03-0684 | L1003 | Potential features: | Pending individual verification |
| CB03-0685 | L1005 | - Patient association | Pending individual verification |
| CB03-0686 | L1006 | - Encounter association | Pending individual verification |
| CB03-0687 | L1007 | - Responsible clinician | Pending individual verification |
| CB03-0688 | L1008 | - Care-plan status | Pending individual verification |
| CB03-0689 | L1009 | - Clinical goals | Pending individual verification |
| CB03-0690 | L1010 | - Planned activities | Pending individual verification |
| CB03-0691 | L1011 | - Follow-up tasks | Pending individual verification |
| CB03-0692 | L1012 | - Review dates | Pending individual verification |
| CB03-0693 | L1013 | - Progress documentation | Pending individual verification |
| CB03-0694 | L1014 | - Completion status | Pending individual verification |
| CB03-0695 | L1015 | - Audit history | Pending individual verification |
| CB03-0696 | L1017 | Support clinician-authored goals and activities. | Pending individual verification |
| CB03-0697 | L1019 | Care plans should not be generated or activated as autonomous treatment recommendations. | Pending individual verification |
| CB03-0698 | L1021 | If future AI assistance is added, all clinical content must remain subject to appropriate professional review and approval. | Pending individual verification |
| CB03-0699 | L1023 | Ensure care-plan changes are traceable. | Pending individual verification |
| CB03-0700 | L1027 | # PHASE 16 — REFERRALS AND CLINICAL HANDOVER | Pending individual verification |
| CB03-0701 | L1029 | Create a foundation for specialty referrals and care coordination. | Pending individual verification |
| CB03-0702 | L1031 | Support: | Pending individual verification |
| CB03-0703 | L1033 | - Referring clinician | Pending individual verification |
| CB03-0704 | L1034 | - Receiving clinician or department | Pending individual verification |
| CB03-0705 | L1035 | - Patient | Pending individual verification |
| CB03-0706 | L1036 | - Encounter | Pending individual verification |
| CB03-0707 | L1037 | - Referral reason | Pending individual verification |
| CB03-0708 | L1038 | - Referral priority | Pending individual verification |
| CB03-0709 | L1039 | - Referral status | Pending individual verification |
| CB03-0710 | L1040 | - Relevant authorized documents | Pending individual verification |
| CB03-0711 | L1041 | - Acknowledgement | Pending individual verification |
| CB03-0712 | L1042 | - Completion status | Pending individual verification |
| CB03-0713 | L1044 | Appropriate statuses may include: | Pending individual verification |
| CB03-0714 | L1046 | - Draft | Pending individual verification |
| CB03-0715 | L1047 | - Submitted | Pending individual verification |
| CB03-0716 | L1048 | - Accepted | Pending individual verification |
| CB03-0717 | L1049 | - Declined | Pending individual verification |
| CB03-0718 | L1050 | - In progress | Pending individual verification |
| CB03-0719 | L1051 | - Completed | Pending individual verification |
| CB03-0720 | L1052 | - Cancelled | Pending individual verification |
| CB03-0721 | L1054 | Support secure handovers between authorized teams. | Pending individual verification |
| CB03-0722 | L1056 | Do not automatically disclose a patient's entire clinical chart to every department receiving a referral. | Pending individual verification |
| CB03-0723 | L1058 | Implement minimum-necessary access. | Pending individual verification |
| CB03-0724 | L1062 | # PHASE 17 — CLINICAL DOCUMENTS AND SECURE FILE MANAGEMENT | Pending individual verification |
| CB03-0725 | L1064 | Create a protected clinical document system. | Pending individual verification |
| CB03-0726 | L1066 | Support: | Pending individual verification |
| CB03-0727 | L1068 | - Clinical document metadata | Pending individual verification |
| CB03-0728 | L1069 | - Patient association | Pending individual verification |
| CB03-0729 | L1070 | - Encounter association | Pending individual verification |
| CB03-0730 | L1071 | - Document type | Pending individual verification |
| CB03-0731 | L1072 | - Author or uploader | Pending individual verification |
| CB03-0732 | L1073 | - Creation date | Pending individual verification |
| CB03-0733 | L1074 | - Clinical effective date | Pending individual verification |
| CB03-0734 | L1075 | - Review status | Pending individual verification |
| CB03-0735 | L1076 | - Access scope | Pending individual verification |
| CB03-0736 | L1077 | - Version history | Pending individual verification |
| CB03-0737 | L1078 | - Authorized downloads | Pending individual verification |
| CB03-0738 | L1080 | Document types may include: | Pending individual verification |
| CB03-0739 | L1082 | - Clinical summaries | Pending individual verification |
| CB03-0740 | L1083 | - Discharge documents | Pending individual verification |
| CB03-0741 | L1084 | - External medical reports | Pending individual verification |
| CB03-0742 | L1085 | - Consent documents | Pending individual verification |
| CB03-0743 | L1086 | - Referrals | Pending individual verification |
| CB03-0744 | L1087 | - Approved laboratory reports | Pending individual verification |
| CB03-0745 | L1088 | - Future radiology reports | Pending individual verification |
| CB03-0746 | L1090 | Implement secure file handling. | Pending individual verification |
| CB03-0747 | L1092 | Requirements: | Pending individual verification |
| CB03-0748 | L1094 | - Private storage | Pending individual verification |
| CB03-0749 | L1095 | - Validated file types | Pending individual verification |
| CB03-0750 | L1096 | - Size limits | Pending individual verification |
| CB03-0751 | L1097 | - File-content verification | Pending individual verification |
| CB03-0752 | L1098 | - Malware scanning where available | Pending individual verification |
| CB03-0753 | L1099 | - Safe filenames | Pending individual verification |
| CB03-0754 | L1100 | - Authorized download endpoints | Pending individual verification |
| CB03-0755 | L1101 | - Audit records | Pending individual verification |
| CB03-0756 | L1102 | - No publicly accessible clinical file directory | Pending individual verification |
| CB03-0757 | L1103 | - No predictable public URLs exposing records | Pending individual verification |
| CB03-0758 | L1105 | Use temporary files carefully. | Pending individual verification |
| CB03-0759 | L1107 | Do not embed medical records in ordinary application logs. | Pending individual verification |
| CB03-0760 | L1109 | Do not send protected documents to third-party services without validated authorization. | Pending individual verification |
| CB03-0761 | L1113 | # PHASE 18 — PATIENT CONSENT AND PRIVACY | Pending individual verification |
| CB03-0762 | L1115 | Build a consent-management foundation. | Pending individual verification |
| CB03-0763 | L1117 | Support: | Pending individual verification |
| CB03-0764 | L1119 | - Consent type | Pending individual verification |
| CB03-0765 | L1120 | - Patient association | Pending individual verification |
| CB03-0766 | L1121 | - Consent version | Pending individual verification |
| CB03-0767 | L1122 | - Date/time | Pending individual verification |
| CB03-0768 | L1123 | - Status | Pending individual verification |
| CB03-0769 | L1124 | - Recording method | Pending individual verification |
| CB03-0770 | L1125 | - Relevant scope | Pending individual verification |
| CB03-0771 | L1126 | - Revocation history | Pending individual verification |
| CB03-0772 | L1127 | - Authorized actor | Pending individual verification |
| CB03-0773 | L1128 | - Source document reference | Pending individual verification |
| CB03-0774 | L1130 | Distinguish informed clinical consent from technical privacy consent and communication preferences. | Pending individual verification |
| CB03-0775 | L1132 | Do not assume one general consent flag authorizes every possible clinical use or disclosure. | Pending individual verification |
| CB03-0776 | L1134 | Consent rules must match applicable policy and law. | Pending individual verification |
| CB03-0777 | L1136 | Implement technical enforcement only where a specific, validated policy is defined. | Pending individual verification |
| CB03-0778 | L1138 | Record requests and disclosures according to configured requirements. | Pending individual verification |
| CB03-0779 | L1140 | Preserve consent history. | Pending individual verification |
| CB03-0780 | L1142 | Do not silently overwrite revoked or expired consents. | Pending individual verification |
| CB03-0781 | L1146 | # PHASE 19 — ROLE-BASED AND PATIENT-SPECIFIC SECURITY | Pending individual verification |
| CB03-0782 | L1148 | Create or extend an explicit authorization matrix. | Pending individual verification |
| CB03-0783 | L1150 | Potential EHR roles: | Pending individual verification |
| CB03-0784 | L1152 | ## Patient | Pending individual verification |
| CB03-0785 | L1153 | - View permitted personal records | Pending individual verification |
| CB03-0786 | L1154 | - View appropriately released documents | Pending individual verification |
| CB03-0787 | L1155 | - View permitted clinical summaries | Pending individual verification |
| CB03-0788 | L1156 | - Cannot access other patients | Pending individual verification |
| CB03-0789 | L1158 | ## Physician | Pending individual verification |
| CB03-0790 | L1159 | - Access assigned/authorized encounters | Pending individual verification |
| CB03-0791 | L1160 | - Document consultations | Pending individual verification |
| CB03-0792 | L1161 | - Record diagnoses | Pending individual verification |
| CB03-0793 | L1162 | - Create authorized orders | Pending individual verification |
| CB03-0794 | L1163 | - Finalize authorized notes | Pending individual verification |
| CB03-0795 | L1165 | ## Nurse | Pending individual verification |
| CB03-0796 | L1166 | - View assigned patient information | Pending individual verification |
| CB03-0797 | L1167 | - Enter permitted observations | Pending individual verification |
| CB03-0798 | L1168 | - Create nursing notes | Pending individual verification |
| CB03-0799 | L1169 | - Participate in permitted care plans | Pending individual verification |
| CB03-0800 | L1171 | ## Pharmacist | Pending individual verification |
| CB03-0801 | L1172 | - Access medication-relevant information according to role and care relationship | Pending individual verification |
| CB03-0802 | L1173 | - Perform authorized medication reconciliation tasks | Pending individual verification |
| CB03-0803 | L1174 | - Use existing pharmacy permissions | Pending individual verification |
| CB03-0804 | L1176 | ## Laboratory staff | Pending individual verification |
| CB03-0805 | L1177 | - Access appropriate order and result context through Laboratory 1.1 | Pending individual verification |
| CB03-0806 | L1178 | - Do not receive unrestricted EHR access by default | Pending individual verification |
| CB03-0807 | L1180 | ## Receptionist | Pending individual verification |
| CB03-0808 | L1181 | - Access only necessary scheduling and administrative information | Pending individual verification |
| CB03-0809 | L1182 | - No unrestricted clinical-record access | Pending individual verification |
| CB03-0810 | L1184 | ## Hospital administrator | Pending individual verification |
| CB03-0811 | L1185 | - Manage operational settings and authorized reporting | Pending individual verification |
| CB03-0812 | L1186 | - Not automatically entitled to full clinical notes | Pending individual verification |
| CB03-0813 | L1188 | ## System administrator | Pending individual verification |
| CB03-0814 | L1189 | - Manage infrastructure and technical access | Pending individual verification |
| CB03-0815 | L1190 | - Not automatically entitled to read all medical records | Pending individual verification |
| CB03-0816 | L1192 | ## Clinical auditor | Pending individual verification |
| CB03-0817 | L1193 | - Access only expressly authorized audit or quality-review information | Pending individual verification |
| CB03-0818 | L1195 | Enforce all access rules in Django. | Pending individual verification |
| CB03-0819 | L1197 | Do not rely on Flutter route guards for security. | Pending individual verification |
| CB03-0820 | L1199 | Validate: | Pending individual verification |
| CB03-0821 | L1201 | - User role | Pending individual verification |
| CB03-0822 | L1202 | - Patient relationship | Pending individual verification |
| CB03-0823 | L1203 | - Encounter assignment | Pending individual verification |
| CB03-0824 | L1204 | - Campus | Pending individual verification |
| CB03-0825 | L1205 | - Department | Pending individual verification |
| CB03-0826 | L1206 | - Record sensitivity | Pending individual verification |
| CB03-0827 | L1207 | - Consent where applicable | Pending individual verification |
| CB03-0828 | L1208 | - Revocation status | Pending individual verification |
| CB03-0829 | L1210 | Test unauthorized access using guessed IDs and modified API requests. | Pending individual verification |
| CB03-0830 | L1214 | # PHASE 20 — EMERGENCY ACCESS AND BREAK-GLASS DESIGN | Pending individual verification |
| CB03-0831 | L1216 | Design a controlled emergency-access mechanism. | Pending individual verification |
| CB03-0832 | L1218 | Do not create a universal bypass of authorization. | Pending individual verification |
| CB03-0833 | L1220 | A safe emergency-access design must include: | Pending individual verification |
| CB03-0834 | L1222 | - Explicit authorized policy | Pending individual verification |
| CB03-0835 | L1223 | - Defined eligible roles | Pending individual verification |
| CB03-0836 | L1224 | - Required reason | Pending individual verification |
| CB03-0837 | L1225 | - Time-limited access | Pending individual verification |
| CB03-0838 | L1226 | - Scope restrictions | Pending individual verification |
| CB03-0839 | L1227 | - Strong audit recording | Pending individual verification |
| CB03-0840 | L1228 | - Security notification | Pending individual verification |
| CB03-0841 | L1229 | - Retrospective review | Pending individual verification |
| CB03-0842 | L1230 | - Misuse detection | Pending individual verification |
| CB03-0843 | L1232 | Keep emergency access disabled by default unless policy and review requirements are supplied. | Pending individual verification |
| CB03-0844 | L1234 | Do not activate an insecure "View any patient" function for demonstration convenience. | Pending individual verification |
| CB03-0845 | L1236 | Test revocation and expiration. | Pending individual verification |
| CB03-0846 | L1238 | Clearly document why emergency access requires further operational validation. | Pending individual verification |
| CB03-0847 | L1242 | # PHASE 21 — AUDIT LOGGING, PROVENANCE AND SIGNED RECORDS | Pending individual verification |
| CB03-0848 | L1244 | Clinical record integrity is essential. | Pending individual verification |
| CB03-0849 | L1246 | Track appropriate events such as: | Pending individual verification |
| CB03-0850 | L1248 | - Record creation | Pending individual verification |
| CB03-0851 | L1249 | - Record modification | Pending individual verification |
| CB03-0852 | L1250 | - Clinical note finalization | Pending individual verification |
| CB03-0853 | L1251 | - Clinical note amendments | Pending individual verification |
| CB03-0854 | L1252 | - Diagnosis changes | Pending individual verification |
| CB03-0855 | L1253 | - Allergy changes | Pending individual verification |
| CB03-0856 | L1254 | - Observation entry | Pending individual verification |
| CB03-0857 | L1255 | - Document access | Pending individual verification |
| CB03-0858 | L1256 | - Document downloads | Pending individual verification |
| CB03-0859 | L1257 | - Consent changes | Pending individual verification |
| CB03-0860 | L1258 | - Emergency access | Pending individual verification |
| CB03-0861 | L1259 | - Unauthorized access attempts | Pending individual verification |
| CB03-0862 | L1261 | Record relevant metadata: | Pending individual verification |
| CB03-0863 | L1263 | - Actor identity | Pending individual verification |
| CB03-0864 | L1264 | - Patient or resource reference | Pending individual verification |
| CB03-0865 | L1265 | - Action | Pending individual verification |
| CB03-0866 | L1266 | - Timestamp | Pending individual verification |
| CB03-0867 | L1267 | - Originating session/request | Pending individual verification |
| CB03-0868 | L1268 | - Campus | Pending individual verification |
| CB03-0869 | L1269 | - Reason where applicable | Pending individual verification |
| CB03-0870 | L1270 | - Before/after version reference without logging unnecessary sensitive payloads | Pending individual verification |
| CB03-0871 | L1272 | Protect audit events from normal editing. | Pending individual verification |
| CB03-0872 | L1274 | Prefer append-only event recording and controlled correction processes. | Pending individual verification |
| CB03-0873 | L1276 | Use restricted permissions and appropriate database or infrastructure controls. | Pending individual verification |
| CB03-0874 | L1278 | Do not describe an ordinary Django audit table as tamper-proof without actual evidence. | Pending individual verification |
| CB03-0875 | L1280 | Implement suitable provenance records for finalized documents. | Pending individual verification |
| CB03-0876 | L1282 | Maintain distinct concepts for clinical document revision history and security audit logging. | Pending individual verification |
| CB03-0877 | L1286 | # PHASE 22 — PROFESSIONAL CLINICAL UI/UX | Pending individual verification |
| CB03-0878 | L1288 | Create an original, clean and efficient EHR interface. | Pending individual verification |
| CB03-0879 | L1290 | Retain CareBridge's existing design identity. | Pending individual verification |
| CB03-0880 | L1292 | Use: | Pending individual verification |
| CB03-0881 | L1294 | - Professional typography | Pending individual verification |
| CB03-0882 | L1295 | - Medical blue and teal accents | Pending individual verification |
| CB03-0883 | L1296 | - Consistent spacing | Pending individual verification |
| CB03-0884 | L1297 | - Responsive layouts | Pending individual verification |
| CB03-0885 | L1298 | - Patient identity banner | Pending individual verification |
| CB03-0886 | L1299 | - Clear encounter status | Pending individual verification |
| CB03-0887 | L1300 | - Prominent allergy status | Pending individual verification |
| CB03-0888 | L1301 | - Accessible forms | Pending individual verification |
| CB03-0889 | L1302 | - Structured documentation panels | Pending individual verification |
| CB03-0890 | L1303 | - Searchable clinical history | Pending individual verification |
| CB03-0891 | L1304 | - Chronological timelines | Pending individual verification |
| CB03-0892 | L1305 | - Clear order states | Pending individual verification |
| CB03-0893 | L1306 | - Useful empty states | Pending individual verification |
| CB03-0894 | L1307 | - Loading indicators | Pending individual verification |
| CB03-0895 | L1308 | - Error feedback | Pending individual verification |
| CB03-0896 | L1309 | - Save confirmation | Pending individual verification |
| CB03-0897 | L1310 | - Unsaved-changes protection | Pending individual verification |
| CB03-0898 | L1312 | Avoid decorative UI components that interfere with clinical workflow. | Pending individual verification |
| CB03-0899 | L1314 | Build desktop-first clinical workspaces with carefully adapted smaller-screen layouts. | Pending individual verification |
| CB03-0900 | L1316 | Do not hide essential patient identity or allergy information in inaccessible navigation. | Pending individual verification |
| CB03-0901 | L1318 | Ensure medical record information is readable. | Pending individual verification |
| CB03-0902 | L1320 | Support keyboard navigation and screen readers. | Pending individual verification |
| CB03-0903 | L1322 | Target WCAG 2.2 AA where applicable. | Pending individual verification |
| CB03-0904 | L1324 | Implement responsive testing across representative widths. | Pending individual verification |
| CB03-0905 | L1328 | # PHASE 23 — FLUTTER EHR FRONTEND STRUCTURE | Pending individual verification |
| CB03-0906 | L1330 | Add a feature domain using existing project conventions. | Pending individual verification |
| CB03-0907 | L1332 | Suggested directory: | Pending individual verification |
| CB03-0908 | L1334 | `frontend/lib/features/ehr/` | Pending individual verification |
| CB03-0909 | L1336 | Potential components: | Pending individual verification |
| CB03-0910 | L1338 | - models/ | Pending individual verification |
| CB03-0911 | L1339 | - providers/ | Pending individual verification |
| CB03-0912 | L1340 | - repositories/ | Pending individual verification |
| CB03-0913 | L1341 | - screens/ | Pending individual verification |
| CB03-0914 | L1342 | - widgets/ | Pending individual verification |
| CB03-0915 | L1343 | - services/ | Pending individual verification |
| CB03-0916 | L1345 | Create professional screens such as: | Pending individual verification |
| CB03-0917 | L1347 | 1. Clinical Dashboard | Pending individual verification |
| CB03-0918 | L1348 | 2. Patient Chart | Pending individual verification |
| CB03-0919 | L1349 | 3. Patient History | Pending individual verification |
| CB03-0920 | L1350 | 4. Allergy Management | Pending individual verification |
| CB03-0921 | L1351 | 5. Problem List | Pending individual verification |
| CB03-0922 | L1352 | 6. Encounter Dashboard | Pending individual verification |
| CB03-0923 | L1353 | 7. New Encounter | Pending individual verification |
| CB03-0924 | L1354 | 8. Clinical Notes | Pending individual verification |
| CB03-0925 | L1355 | 9. Note Revision History | Pending individual verification |
| CB03-0926 | L1356 | 10. Vital Signs | Pending individual verification |
| CB03-0927 | L1357 | 11. Observations Timeline | Pending individual verification |
| CB03-0928 | L1358 | 12. Medication History | Pending individual verification |
| CB03-0929 | L1359 | 13. Medication Reconciliation | Pending individual verification |
| CB03-0930 | L1360 | 14. Care Plans | Pending individual verification |
| CB03-0931 | L1361 | 15. Clinical Orders | Pending individual verification |
| CB03-0932 | L1362 | 16. Clinical Documents | Pending individual verification |
| CB03-0933 | L1363 | 17. Consent Management | Pending individual verification |
| CB03-0934 | L1364 | 18. Clinical Referrals | Pending individual verification |
| CB03-0935 | L1365 | 19. Clinician Worklist | Pending individual verification |
| CB03-0936 | L1366 | 20. Patient EHR Portal | Pending individual verification |
| CB03-0937 | L1367 | 21. Authorized Audit History | Pending individual verification |
| CB03-0938 | L1369 | Use Riverpod for state management. | Pending individual verification |
| CB03-0939 | L1371 | Use Dio and the existing API client. | Pending individual verification |
| CB03-0940 | L1373 | Use GoRouter and existing authentication state. | Pending individual verification |
| CB03-0941 | L1375 | Do not create a second authentication system. | Pending individual verification |
| CB03-0942 | L1377 | Do not create duplicate global themes. | Pending individual verification |
| CB03-0943 | L1379 | Keep Flutter Web and Android builds compatible. | Pending individual verification |
| CB03-0944 | L1383 | # PHASE 24 — DJANGO REST API DEVELOPMENT | Pending individual verification |
| CB03-0945 | L1385 | Create EHR endpoints under: | Pending individual verification |
| CB03-0946 | L1387 | `/api/v1/ehr/` | Pending individual verification |
| CB03-0947 | L1389 | Suggested resource groups: | Pending individual verification |
| CB03-0948 | L1391 | - patients/ | Pending individual verification |
| CB03-0949 | L1392 | - encounters/ | Pending individual verification |
| CB03-0950 | L1393 | - history/ | Pending individual verification |
| CB03-0951 | L1394 | - allergies/ | Pending individual verification |
| CB03-0952 | L1395 | - problems/ | Pending individual verification |
| CB03-0953 | L1396 | - diagnoses/ | Pending individual verification |
| CB03-0954 | L1397 | - observations/ | Pending individual verification |
| CB03-0955 | L1398 | - vitals/ | Pending individual verification |
| CB03-0956 | L1399 | - medications/ | Pending individual verification |
| CB03-0957 | L1400 | - reconciliation/ | Pending individual verification |
| CB03-0958 | L1401 | - notes/ | Pending individual verification |
| CB03-0959 | L1402 | - care-plans/ | Pending individual verification |
| CB03-0960 | L1403 | - orders/ | Pending individual verification |
| CB03-0961 | L1404 | - documents/ | Pending individual verification |
| CB03-0962 | L1405 | - consent/ | Pending individual verification |
| CB03-0963 | L1406 | - referrals/ | Pending individual verification |
| CB03-0964 | L1407 | - audit/ | Pending individual verification |
| CB03-0965 | L1409 | Use appropriate resource-level and workflow-specific endpoints. | Pending individual verification |
| CB03-0966 | L1411 | Examples: | Pending individual verification |
| CB03-0967 | L1413 | - Create encounter | Pending individual verification |
| CB03-0968 | L1414 | - Retrieve authorized patient chart | Pending individual verification |
| CB03-0969 | L1415 | - Record diagnosis | Pending individual verification |
| CB03-0970 | L1416 | - Enter observation | Pending individual verification |
| CB03-0971 | L1417 | - Save draft note | Pending individual verification |
| CB03-0972 | L1418 | - Finalize note | Pending individual verification |
| CB03-0973 | L1419 | - Create note addendum | Pending individual verification |
| CB03-0974 | L1420 | - Update medication reconciliation | Pending individual verification |
| CB03-0975 | L1421 | - Create care plan | Pending individual verification |
| CB03-0976 | L1422 | - Retrieve authorized documents | Pending individual verification |
| CB03-0977 | L1423 | - Retrieve released patient records | Pending individual verification |
| CB03-0978 | L1424 | - Revoke consent | Pending individual verification |
| CB03-0979 | L1425 | - View permitted audit events | Pending individual verification |
| CB03-0980 | L1427 | Implement: | Pending individual verification |
| CB03-0981 | L1429 | - Django serializers | Pending individual verification |
| CB03-0982 | L1430 | - Django permissions | Pending individual verification |
| CB03-0983 | L1431 | - Object-level authorization | Pending individual verification |
| CB03-0984 | L1432 | - Input validation | Pending individual verification |
| CB03-0985 | L1433 | - Pagination | Pending individual verification |
| CB03-0986 | L1434 | - Filtering | Pending individual verification |
| CB03-0987 | L1435 | - Sorting | Pending individual verification |
| CB03-0988 | L1436 | - Consistent error responses | Pending individual verification |
| CB03-0989 | L1437 | - Rate limiting where needed | Pending individual verification |
| CB03-0990 | L1438 | - Request idempotency | Pending individual verification |
| CB03-0991 | L1439 | - Transaction handling | Pending individual verification |
| CB03-0992 | L1440 | - Optimistic concurrency/version checks where appropriate | Pending individual verification |
| CB03-0993 | L1441 | - OpenAPI documentation | Pending individual verification |
| CB03-0994 | L1443 | Never expose clinical information through public endpoints. | Pending individual verification |
| CB03-0995 | L1445 | Do not return entire clinical charts to a client when only a limited summary is needed. | Pending individual verification |
| CB03-0996 | L1449 | # PHASE 25 — PATIENT EHR PORTAL | Pending individual verification |
| CB03-0997 | L1451 | Extend the existing patient dashboard. | Pending individual verification |
| CB03-0998 | L1453 | Create a secure My Health Records area. | Pending individual verification |
| CB03-0999 | L1455 | Potential sections: | Pending individual verification |
| CB03-1000 | L1457 | - Health summary | Pending individual verification |
| CB03-1001 | L1458 | - Medical history | Pending individual verification |
| CB03-1002 | L1459 | - Allergies | Pending individual verification |
| CB03-1003 | L1460 | - Current and historical medications | Pending individual verification |
| CB03-1004 | L1461 | - Visits and encounters | Pending individual verification |
| CB03-1005 | L1462 | - Released clinical notes | Pending individual verification |
| CB03-1006 | L1463 | - Authorized laboratory reports | Pending individual verification |
| CB03-1007 | L1464 | - Care plans | Pending individual verification |
| CB03-1008 | L1465 | - Clinical documents | Pending individual verification |
| CB03-1009 | L1466 | - Consent preferences | Pending individual verification |
| CB03-1010 | L1467 | - Download history where applicable | Pending individual verification |
| CB03-1011 | L1469 | Only make patient-facing information available when supported by an explicit release/access policy. | Pending individual verification |
| CB03-1012 | L1471 | Do not expose draft notes, restricted clinician comments, unreviewed results, or another patient's records. | Pending individual verification |
| CB03-1013 | L1473 | Do not treat patient access as automatic authorization for every internal clinical record. | Pending individual verification |
| CB03-1014 | L1475 | Prepare the architecture for future proxy/family access but do not activate it without identity, guardianship and consent policies. | Pending individual verification |
| CB03-1015 | L1479 | # PHASE 26 — INTERNATIONAL STANDARDS AND FHIR INTEROPERABILITY | Pending individual verification |
| CB03-1016 | L1481 | Study relevant standards and design accordingly. | Pending individual verification |
| CB03-1017 | L1483 | Use HL7 FHIR R4 as an explicit interoperability reference unless the existing deployment requires a different version. | Pending individual verification |
| CB03-1018 | L1485 | Relevant FHIR resources include: | Pending individual verification |
| CB03-1019 | L1487 | - Patient | Pending individual verification |
| CB03-1020 | L1488 | - Practitioner | Pending individual verification |
| CB03-1021 | L1489 | - PractitionerRole | Pending individual verification |
| CB03-1022 | L1490 | - Organization | Pending individual verification |
| CB03-1023 | L1491 | - Encounter | Pending individual verification |
| CB03-1024 | L1492 | - Condition | Pending individual verification |
| CB03-1025 | L1493 | - AllergyIntolerance | Pending individual verification |
| CB03-1026 | L1494 | - Observation | Pending individual verification |
| CB03-1027 | L1495 | - MedicationRequest | Pending individual verification |
| CB03-1028 | L1496 | - MedicationStatement | Pending individual verification |
| CB03-1029 | L1497 | - MedicationDispense | Pending individual verification |
| CB03-1030 | L1498 | - CarePlan | Pending individual verification |
| CB03-1031 | L1499 | - ServiceRequest | Pending individual verification |
| CB03-1032 | L1500 | - DiagnosticReport | Pending individual verification |
| CB03-1033 | L1501 | - DocumentReference | Pending individual verification |
| CB03-1034 | L1502 | - Composition | Pending individual verification |
| CB03-1035 | L1503 | - Consent | Pending individual verification |
| CB03-1036 | L1504 | - Provenance | Pending individual verification |
| CB03-1037 | L1505 | - AuditEvent | Pending individual verification |
| CB03-1038 | L1507 | Create documented model-to-resource mappings. | Pending individual verification |
| CB03-1039 | L1509 | Prefer adapters at the interoperability boundary rather than forcing Django models to exactly match FHIR resources. | Pending individual verification |
| CB03-1040 | L1511 | Create synthetic mapping fixtures and validation tests. | Pending individual verification |
| CB03-1041 | L1513 | Do not claim full FHIR compliance merely because fields have similar names. | Pending individual verification |
| CB03-1042 | L1515 | Do not claim external EHR interoperability until real endpoints, schemas, authentication, terminology and exchange behaviors have been tested. | Pending individual verification |
| CB03-1043 | L1517 | Consider recognized coding and measurement systems, including LOINC, SNOMED CT, ICD and UCUM, where appropriate and legally usable. | Pending individual verification |
| CB03-1044 | L1519 | Document licensing and terminology version dependencies. | Pending individual verification |
| CB03-1045 | L1521 | Do not invent clinical terminology mappings. | Pending individual verification |
| CB03-1046 | L1525 | # PHASE 27 — HEALTHCARE SECURITY AND SAFETY STANDARDS | Pending individual verification |
| CB03-1047 | L1527 | Use relevant references such as: | Pending individual verification |
| CB03-1048 | L1529 | - OWASP ASVS 5.0 | Pending individual verification |
| CB03-1049 | L1530 | - ONC 2025 SAFER Guides | Pending individual verification |
| CB03-1050 | L1531 | - WHO patient safety principles | Pending individual verification |
| CB03-1051 | L1532 | - HL7 FHIR R4 | Pending individual verification |
| CB03-1052 | L1533 | - WCAG 2.2 AA | Pending individual verification |
| CB03-1053 | L1534 | - Applicable local healthcare privacy requirements | Pending individual verification |
| CB03-1054 | L1536 | Prioritize the SAFER guidance relating to: | Pending individual verification |
| CB03-1055 | L1538 | - Patient identification | Pending individual verification |
| CB03-1056 | L1539 | - Electronic orders | Pending individual verification |
| CB03-1057 | L1540 | - Diagnostic results and follow-up | Pending individual verification |
| CB03-1058 | L1541 | - Clinician communication | Pending individual verification |
| CB03-1059 | L1542 | - System configuration | Pending individual verification |
| CB03-1060 | L1543 | - System-to-system integration | Pending individual verification |
| CB03-1061 | L1545 | Review these official references: | Pending individual verification |
| CB03-1062 | L1547 | https://healthit.gov/clinical-quality-and-safety/safer-guides | Pending individual verification |
| CB03-1063 | L1549 | https://hl7.org/fhir/R4/ | Pending individual verification |
| CB03-1064 | L1551 | https://asvs.owasp.org/ | Pending individual verification |
| CB03-1065 | L1553 | https://www.w3.org/TR/WCAG22/ | Pending individual verification |
| CB03-1066 | L1555 | These references guide design and testing. | Pending individual verification |
| CB03-1067 | L1557 | They do not automatically establish: | Pending individual verification |
| CB03-1068 | L1559 | - HIPAA compliance | Pending individual verification |
| CB03-1069 | L1560 | - GDPR compliance | Pending individual verification |
| CB03-1070 | L1561 | - Medical device certification | Pending individual verification |
| CB03-1071 | L1562 | - EHR certification | Pending individual verification |
| CB03-1072 | L1563 | - Clinical safety validation | Pending individual verification |
| CB03-1073 | L1564 | - Production readiness | Pending individual verification |
| CB03-1074 | L1566 | Document the jurisdiction-specific requirements that remain unresolved. | Pending individual verification |
| CB03-1075 | L1570 | # PHASE 28 — DATABASE MIGRATIONS AND DATA PRESERVATION | Pending individual verification |
| CB03-1076 | L1572 | This phase is critical. | Pending individual verification |
| CB03-1077 | L1574 | Inspect existing CareBridge migration heads. | Pending individual verification |
| CB03-1078 | L1576 | The earlier release included application migrations in care, identity and pharmacy_ops. | Pending individual verification |
| CB03-1079 | L1578 | Do not assume their exact heads remain unchanged. | Pending individual verification |
| CB03-1080 | L1580 | Create additive EHR migrations wherever possible. | Pending individual verification |
| CB03-1081 | L1582 | Requirements: | Pending individual verification |
| CB03-1082 | L1584 | 1. Preserve original patient IDs. | Pending individual verification |
| CB03-1083 | L1585 | 2. Preserve existing doctor accounts. | Pending individual verification |
| CB03-1084 | L1586 | 3. Preserve appointments. | Pending individual verification |
| CB03-1085 | L1587 | 4. Preserve pharmacy records. | Pending individual verification |
| CB03-1086 | L1588 | 5. Preserve prescriptions. | Pending individual verification |
| CB03-1087 | L1589 | 6. Preserve stock history. | Pending individual verification |
| CB03-1088 | L1590 | 7. Preserve permissions and authentication configuration. | Pending individual verification |
| CB03-1089 | L1591 | 8. Avoid destructive schema changes. | Pending individual verification |
| CB03-1090 | L1592 | 9. Use forward-compatible migration practices. | Pending individual verification |
| CB03-1091 | L1593 | 10. Document migration dependencies. | Pending individual verification |
| CB03-1092 | L1595 | Test against a disposable database populated with representative CareBridge 1.0.1 synthetic records. | Pending individual verification |
| CB03-1093 | L1597 | Verify that EHR migrations do not alter unrelated records. | Pending individual verification |
| CB03-1094 | L1599 | Prepare a separate future migration/integration procedure for importing Laboratory 1.1. | Pending individual verification |
| CB03-1095 | L1601 | Do not combine migration histories by copying files blindly. | Pending individual verification |
| CB03-1096 | L1603 | Inspect dependency graphs and resolve conflicts explicitly. | Pending individual verification |
| CB03-1097 | L1605 | Test both fresh installation and upgrade paths. | Pending individual verification |
| CB03-1098 | L1609 | # PHASE 29 — BACKEND AUTOMATED TESTING | Pending individual verification |
| CB03-1099 | L1611 | Create focused Django/PostgreSQL tests. | Pending individual verification |
| CB03-1100 | L1613 | Required scenarios include: | Pending individual verification |
| CB03-1101 | L1615 | ### Identity and access | Pending individual verification |
| CB03-1102 | L1616 | - Correct patient association | Pending individual verification |
| CB03-1103 | L1617 | - Unauthorized chart access | Pending individual verification |
| CB03-1104 | L1618 | - Cross-patient access prevention | Pending individual verification |
| CB03-1105 | L1619 | - Cross-campus restrictions | Pending individual verification |
| CB03-1106 | L1620 | - Role permission enforcement | Pending individual verification |
| CB03-1107 | L1621 | - Account revocation | Pending individual verification |
| CB03-1108 | L1622 | - Session expiration | Pending individual verification |
| CB03-1109 | L1624 | ### Clinical encounters | Pending individual verification |
| CB03-1110 | L1625 | - Authorized encounter creation | Pending individual verification |
| CB03-1111 | L1626 | - Encounter status transitions | Pending individual verification |
| CB03-1112 | L1627 | - Appointment association | Pending individual verification |
| CB03-1113 | L1628 | - Invalid clinician assignment | Pending individual verification |
| CB03-1114 | L1629 | - Concurrent encounter updates | Pending individual verification |
| CB03-1115 | L1630 | - Encounter history | Pending individual verification |
| CB03-1116 | L1632 | ### Documentation | Pending individual verification |
| CB03-1117 | L1633 | - Draft note | Pending individual verification |
| CB03-1118 | L1634 | - Finalized note | Pending individual verification |
| CB03-1119 | L1635 | - Authorized signature | Pending individual verification |
| CB03-1120 | L1636 | - Note amendment | Pending individual verification |
| CB03-1121 | L1637 | - Version history | Pending individual verification |
| CB03-1122 | L1638 | - Unauthorized modification attempts | Pending individual verification |
| CB03-1123 | L1640 | ### Medical history | Pending individual verification |
| CB03-1124 | L1641 | - Medical history entry | Pending individual verification |
| CB03-1125 | L1642 | - Source attribution | Pending individual verification |
| CB03-1126 | L1643 | - Verification status | Pending individual verification |
| CB03-1127 | L1644 | - Entry-in-error handling | Pending individual verification |
| CB03-1128 | L1646 | ### Allergies | Pending individual verification |
| CB03-1129 | L1647 | - Allergy creation | Pending individual verification |
| CB03-1130 | L1648 | - Unknown status handling | Pending individual verification |
| CB03-1131 | L1649 | - Verification transitions | Pending individual verification |
| CB03-1132 | L1650 | - Unauthorized modification | Pending individual verification |
| CB03-1133 | L1651 | - No-known-allergy state only when explicitly documented | Pending individual verification |
| CB03-1134 | L1653 | ### Diagnoses | Pending individual verification |
| CB03-1135 | L1654 | - Encounter diagnosis | Pending individual verification |
| CB03-1136 | L1655 | - Longitudinal problems | Pending individual verification |
| CB03-1137 | L1656 | - Revision history | Pending individual verification |
| CB03-1138 | L1657 | - Controlled terminology handling | Pending individual verification |
| CB03-1139 | L1659 | ### Observations | Pending individual verification |
| CB03-1140 | L1660 | - Numeric validation | Pending individual verification |
| CB03-1141 | L1661 | - Units | Pending individual verification |
| CB03-1142 | L1662 | - Timezones | Pending individual verification |
| CB03-1143 | L1663 | - Source attribution | Pending individual verification |
| CB03-1144 | L1664 | - Unauthorized modification | Pending individual verification |
| CB03-1145 | L1666 | ### Medication integration | Pending individual verification |
| CB03-1146 | L1667 | - Existing pharmacy preservation | Pending individual verification |
| CB03-1147 | L1668 | - Medication reconciliation | Pending individual verification |
| CB03-1148 | L1669 | - Linked prescription history | Pending individual verification |
| CB03-1149 | L1670 | - Distinguishing order, dispense and administration | Pending individual verification |
| CB03-1150 | L1671 | - Cross-patient isolation | Pending individual verification |
| CB03-1151 | L1673 | ### Documents and consent | Pending individual verification |
| CB03-1152 | L1674 | - Authorized download | Pending individual verification |
| CB03-1153 | L1675 | - Restricted document access | Pending individual verification |
| CB03-1154 | L1676 | - Consent changes | Pending individual verification |
| CB03-1155 | L1677 | - Document revision | Pending individual verification |
| CB03-1156 | L1678 | - Audit recording | Pending individual verification |
| CB03-1157 | L1680 | ### Integration | Pending individual verification |
| CB03-1158 | L1681 | - Appointment regression tests | Pending individual verification |
| CB03-1159 | L1682 | - Pharmacy regression tests | Pending individual verification |
| CB03-1160 | L1683 | - Laboratory adapter contracts | Pending individual verification |
| CB03-1161 | L1684 | - Migration preservation | Pending individual verification |
| CB03-1162 | L1685 | - OpenAPI validation | Pending individual verification |
| CB03-1163 | L1687 | Use synthetic clinical records only. | Pending individual verification |
| CB03-1164 | L1691 | # PHASE 30 — FLUTTER TESTING | Pending individual verification |
| CB03-1165 | L1693 | Create Flutter tests for: | Pending individual verification |
| CB03-1166 | L1695 | - Clinical chart navigation | Pending individual verification |
| CB03-1167 | L1696 | - Authorized patient selection | Pending individual verification |
| CB03-1168 | L1697 | - Encounter creation | Pending individual verification |
| CB03-1169 | L1698 | - Medical history forms | Pending individual verification |
| CB03-1170 | L1699 | - Allergy forms | Pending individual verification |
| CB03-1171 | L1700 | - Diagnosis entry | Pending individual verification |
| CB03-1172 | L1701 | - Vital sign forms | Pending individual verification |
| CB03-1173 | L1702 | - Clinical note draft saving | Pending individual verification |
| CB03-1174 | L1703 | - Note finalization | Pending individual verification |
| CB03-1175 | L1704 | - Unsaved-changes warnings | Pending individual verification |
| CB03-1176 | L1705 | - Care-plan screens | Pending individual verification |
| CB03-1177 | L1706 | - Document access | Pending individual verification |
| CB03-1178 | L1707 | - Patient portal | Pending individual verification |
| CB03-1179 | L1708 | - Permission-based navigation | Pending individual verification |
| CB03-1180 | L1709 | - Loading states | Pending individual verification |
| CB03-1181 | L1710 | - Validation errors | Pending individual verification |
| CB03-1182 | L1711 | - Network failures | Pending individual verification |
| CB03-1183 | L1712 | - Responsive layouts | Pending individual verification |
| CB03-1184 | L1713 | - Keyboard support | Pending individual verification |
| CB03-1185 | L1714 | - Screen-reader accessibility where feasible | Pending individual verification |
| CB03-1186 | L1716 | Preserve existing Flutter tests. | Pending individual verification |
| CB03-1187 | L1718 | Do not disable failing tests merely to report a passing suite. | Pending individual verification |
| CB03-1188 | L1720 | Investigate failures and correct their root causes. | Pending individual verification |
| CB03-1189 | L1724 | # PHASE 31 — END-TO-END CLINICAL WORKFLOWS | Pending individual verification |
| CB03-1190 | L1726 | Test complete synthetic patient journeys. | Pending individual verification |
| CB03-1191 | L1728 | ## Scenario A — Outpatient consultation | Pending individual verification |
| CB03-1192 | L1730 | 1. A fictional patient has an appointment. | Pending individual verification |
| CB03-1193 | L1731 | 2. The authorized doctor opens the encounter. | Pending individual verification |
| CB03-1194 | L1732 | 3. The doctor reviews documented medical history. | Pending individual verification |
| CB03-1195 | L1733 | 4. The doctor reviews allergy status. | Pending individual verification |
| CB03-1196 | L1734 | 5. The doctor records vital signs or reviews existing measurements. | Pending individual verification |
| CB03-1197 | L1735 | 6. The doctor enters a consultation note. | Pending individual verification |
| CB03-1198 | L1736 | 7. The doctor records a diagnosis. | Pending individual verification |
| CB03-1199 | L1737 | 8. The doctor creates a care plan. | Pending individual verification |
| CB03-1200 | L1738 | 9. The doctor finalizes the note. | Pending individual verification |
| CB03-1201 | L1739 | 10. The EHR preserves finalization and version history. | Pending individual verification |
| CB03-1202 | L1740 | 11. Appropriate authorized users can view the updated record. | Pending individual verification |
| CB03-1203 | L1741 | 12. Unauthorized users cannot access it. | Pending individual verification |
| CB03-1204 | L1743 | ## Scenario B — Allergy correction | Pending individual verification |
| CB03-1205 | L1745 | 1. An authorized clinician enters an allergy record. | Pending individual verification |
| CB03-1206 | L1746 | 2. The record includes appropriate source information. | Pending individual verification |
| CB03-1207 | L1747 | 3. The clinician identifies an error. | Pending individual verification |
| CB03-1208 | L1748 | 4. The correction follows an audited workflow. | Pending individual verification |
| CB03-1209 | L1749 | 5. Previous information remains traceable. | Pending individual verification |
| CB03-1210 | L1750 | 6. The clinical chart displays the correct current status. | Pending individual verification |
| CB03-1211 | L1752 | ## Scenario C — Medication reconciliation | Pending individual verification |
| CB03-1212 | L1754 | 1. The clinician opens the patient's medication history. | Pending individual verification |
| CB03-1213 | L1755 | 2. Existing pharmacy prescriptions are referenced. | Pending individual verification |
| CB03-1214 | L1756 | 3. Patient-reported medication use is recorded distinctly. | Pending individual verification |
| CB03-1215 | L1757 | 4. The reconciliation state is saved. | Pending individual verification |
| CB03-1216 | L1758 | 5. No pharmacy dispense record is silently modified. | Pending individual verification |
| CB03-1217 | L1759 | 6. The reconciliation action appears in the audit history. | Pending individual verification |
| CB03-1218 | L1761 | ## Scenario D — Patient portal | Pending individual verification |
| CB03-1219 | L1763 | 1. Patient A signs in. | Pending individual verification |
| CB03-1220 | L1764 | 2. Patient A opens authorized health records. | Pending individual verification |
| CB03-1221 | L1765 | 3. Patient A views released information. | Pending individual verification |
| CB03-1222 | L1766 | 4. Patient A attempts to retrieve Patient B's record. | Pending individual verification |
| CB03-1223 | L1767 | 5. Django rejects the request. | Pending individual verification |
| CB03-1224 | L1768 | 6. Patient A logs out. | Pending individual verification |
| CB03-1225 | L1769 | 7. Patient B signs in. | Pending individual verification |
| CB03-1226 | L1770 | 8. No Patient A clinical information remains accessible through navigation or stale client state. | Pending individual verification |
| CB03-1227 | L1772 | ## Scenario E — Clinical note amendment | Pending individual verification |
| CB03-1228 | L1774 | 1. A doctor finalizes a note. | Pending individual verification |
| CB03-1229 | L1775 | 2. A later correction is required. | Pending individual verification |
| CB03-1230 | L1776 | 3. The system creates an appropriate addendum or revision. | Pending individual verification |
| CB03-1231 | L1777 | 4. The original version remains preserved. | Pending individual verification |
| CB03-1232 | L1778 | 5. The author and time of correction are recorded. | Pending individual verification |
| CB03-1233 | L1779 | 6. Unauthorized modification is blocked. | Pending individual verification |
| CB03-1234 | L1781 | ## Scenario F — Laboratory integration contract | Pending individual verification |
| CB03-1235 | L1783 | 1. An EHR encounter creates or references a laboratory order contract. | Pending individual verification |
| CB03-1236 | L1784 | 2. A synthetic laboratory adapter returns an authorized status. | Pending individual verification |
| CB03-1237 | L1785 | 3. The EHR displays the correct state. | Pending individual verification |
| CB03-1238 | L1786 | 4. Unreleased results remain hidden. | Pending individual verification |
| CB03-1239 | L1787 | 5. The contract is documented. | Pending individual verification |
| CB03-1240 | L1788 | 6. Actual Laboratory 1.1 integration remains marked pending unless its source has been imported and tested. | Pending individual verification |
| CB03-1241 | L1790 | ## Scenario G — Database upgrade | Pending individual verification |
| CB03-1242 | L1792 | 1. Start with populated synthetic CareBridge 1.0.1 data. | Pending individual verification |
| CB03-1243 | L1793 | 2. Preserve a backup. | Pending individual verification |
| CB03-1244 | L1794 | 3. Apply EHR migrations. | Pending individual verification |
| CB03-1245 | L1795 | 4. Verify existing doctors and patients. | Pending individual verification |
| CB03-1246 | L1796 | 5. Verify appointments. | Pending individual verification |
| CB03-1247 | L1797 | 6. Verify prescriptions and pharmacy inventory. | Pending individual verification |
| CB03-1248 | L1798 | 7. Verify new EHR records. | Pending individual verification |
| CB03-1249 | L1799 | 8. Run full regression tests. | Pending individual verification |
| CB03-1250 | L1800 | 9. Document row counts and integrity checks. | Pending individual verification |
| CB03-1251 | L1804 | # PHASE 32 — SECURITY AND THREAT MODEL | Pending individual verification |
| CB03-1252 | L1806 | Create a detailed EHR-specific threat model. | Pending individual verification |
| CB03-1253 | L1808 | Assess: | Pending individual verification |
| CB03-1254 | L1810 | - Unauthorized patient access | Pending individual verification |
| CB03-1255 | L1811 | - Cross-tenant/campus data leakage | Pending individual verification |
| CB03-1256 | L1812 | - Broken object-level authorization | Pending individual verification |
| CB03-1257 | L1813 | - Session theft | Pending individual verification |
| CB03-1258 | L1814 | - Privilege escalation | Pending individual verification |
| CB03-1259 | L1815 | - Clinical record tampering | Pending individual verification |
| CB03-1260 | L1816 | - Unauthorized note finalization | Pending individual verification |
| CB03-1261 | L1817 | - Forged authorship | Pending individual verification |
| CB03-1262 | L1818 | - Consent misuse | Pending individual verification |
| CB03-1263 | L1819 | - Audit log manipulation | Pending individual verification |
| CB03-1264 | L1820 | - Sensitive log leakage | Pending individual verification |
| CB03-1265 | L1821 | - Insecure file uploads | Pending individual verification |
| CB03-1266 | L1822 | - Public document URLs | Pending individual verification |
| CB03-1267 | L1823 | - API enumeration | Pending individual verification |
| CB03-1268 | L1824 | - Network interception | Pending individual verification |
| CB03-1269 | L1825 | - Client-side stale data exposure | Pending individual verification |
| CB03-1270 | L1826 | - Backup exposure | Pending individual verification |
| CB03-1271 | L1828 | Implement security controls and tests. | Pending individual verification |
| CB03-1272 | L1830 | Do not introduce permissive shortcuts during development. | Pending individual verification |
| CB03-1273 | L1832 | Use secure secrets management. | Pending individual verification |
| CB03-1274 | L1834 | Do not commit real credentials. | Pending individual verification |
| CB03-1275 | L1836 | Avoid exposing protected medical content in URLs or debug output. | Pending individual verification |
| CB03-1276 | L1840 | # PHASE 33 — PERFORMANCE AND SCALABILITY | Pending individual verification |
| CB03-1277 | L1842 | Design the EHR for the scale of a substantial hospital information system. | Pending individual verification |
| CB03-1278 | L1844 | Use synthetic datasets representative of: | Pending individual verification |
| CB03-1279 | L1846 | - Multiple campuses | Pending individual verification |
| CB03-1280 | L1847 | - Hundreds of physicians | Pending individual verification |
| CB03-1281 | L1848 | - Thousands of patient records | Pending individual verification |
| CB03-1282 | L1849 | - Large encounter histories | Pending individual verification |
| CB03-1283 | L1850 | - Many clinical notes | Pending individual verification |
| CB03-1284 | L1851 | - Many observations | Pending individual verification |
| CB03-1285 | L1852 | - Many medication records | Pending individual verification |
| CB03-1286 | L1853 | - Concurrent clinical users | Pending individual verification |
| CB03-1287 | L1855 | Measure actual performance. | Pending individual verification |
| CB03-1288 | L1857 | Evaluate: | Pending individual verification |
| CB03-1289 | L1859 | - Patient chart loading | Pending individual verification |
| CB03-1290 | L1860 | - Encounter listing | Pending individual verification |
| CB03-1291 | L1861 | - Clinical note retrieval | Pending individual verification |
| CB03-1292 | L1862 | - Observation history | Pending individual verification |
| CB03-1293 | L1863 | - Search performance | Pending individual verification |
| CB03-1294 | L1864 | - Query counts | Pending individual verification |
| CB03-1295 | L1865 | - Database indexes | Pending individual verification |
| CB03-1296 | L1866 | - API pagination | Pending individual verification |
| CB03-1297 | L1867 | - Permission-check overhead | Pending individual verification |
| CB03-1298 | L1868 | - Concurrent writes | Pending individual verification |
| CB03-1299 | L1869 | - Memory consumption | Pending individual verification |
| CB03-1300 | L1870 | - Error rates | Pending individual verification |
| CB03-1301 | L1872 | Use select_related, prefetch_related, indexing and pagination where beneficial. | Pending individual verification |
| CB03-1302 | L1874 | Do not claim performance levels that were not measured. | Pending individual verification |
| CB03-1303 | L1876 | Record benchmark setup, dataset size and results. | Pending individual verification |
| CB03-1304 | L1880 | # PHASE 34 — WEB AND ANDROID COMPATIBILITY | Pending individual verification |
| CB03-1305 | L1882 | The existing CareBridge application supports Flutter Web and Android source. | Pending individual verification |
| CB03-1306 | L1884 | Preserve both platforms. | Pending individual verification |
| CB03-1307 | L1886 | Run: | Pending individual verification |
| CB03-1308 | L1888 | - Flutter analysis | Pending individual verification |
| CB03-1309 | L1889 | - Flutter unit/widget tests | Pending individual verification |
| CB03-1310 | L1890 | - Flutter Web release build | Pending individual verification |
| CB03-1311 | L1891 | - Android debug build where tools permit | Pending individual verification |
| CB03-1312 | L1893 | Reuse the existing mobile API configuration and secure authentication architecture. | Pending individual verification |
| CB03-1313 | L1895 | Do not introduce browser-only dependencies into shared clinical code without providing a compatible abstraction. | Pending individual verification |
| CB03-1314 | L1897 | Test appropriate Android layouts. | Pending individual verification |
| CB03-1315 | L1899 | Keep secure clinical state isolated by user and session. | Pending individual verification |
| CB03-1316 | L1901 | If the environment cannot run a physical device, document physical-device tests as pending. | Pending individual verification |
| CB03-1317 | L1903 | Do not claim Android Keystore behavior was verified on a phone unless that actually occurred. | Pending individual verification |
| CB03-1318 | L1905 | If an APK is built: | Pending individual verification |
| CB03-1319 | L1907 | - Verify the file exists. | Pending individual verification |
| CB03-1320 | L1908 | - Verify package identity. | Pending individual verification |
| CB03-1321 | L1909 | - Verify version name and code. | Pending individual verification |
| CB03-1322 | L1910 | - Verify architecture. | Pending individual verification |
| CB03-1323 | L1911 | - Verify minimum Android SDK. | Pending individual verification |
| CB03-1324 | L1912 | - Verify signing information. | Pending individual verification |
| CB03-1325 | L1913 | - Compute SHA-256. | Pending individual verification |
| CB03-1326 | L1914 | - Provide the actual APK separately. | Pending individual verification |
| CB03-1327 | L1916 | Do not invent a downloadable APK or checksum. | Pending individual verification |
| CB03-1328 | L1920 | # PHASE 35 — FINAL INTEGRATION WITH CAREBRIDGE 1.1 | Pending individual verification |
| CB03-1329 | L1922 | This phase depends on having the actual completed Laboratory 1.1 source. | Pending individual verification |
| CB03-1330 | L1924 | If unavailable, mark the phase BLOCKED BY EXTERNAL INPUT, not complete. | Pending individual verification |
| CB03-1331 | L1926 | When available: | Pending individual verification |
| CB03-1332 | L1928 | 1. Preserve an unchanged Laboratory 1.1 archive. | Pending individual verification |
| CB03-1333 | L1929 | 2. Inspect all laboratory migrations. | Pending individual verification |
| CB03-1334 | L1930 | 3. Inspect laboratory patient/doctor references. | Pending individual verification |
| CB03-1335 | L1931 | 4. Inspect laboratory API contracts. | Pending individual verification |
| CB03-1336 | L1932 | 5. Compare EHR and laboratory models. | Pending individual verification |
| CB03-1337 | L1933 | 6. Identify naming and schema conflicts. | Pending individual verification |
| CB03-1338 | L1934 | 7. Reconcile migration graphs. | Pending individual verification |
| CB03-1339 | L1935 | 8. Integrate laboratory code without deleting EHR code. | Pending individual verification |
| CB03-1340 | L1936 | 9. Run fresh-database installation. | Pending individual verification |
| CB03-1341 | L1937 | 10. Run populated-database upgrade tests. | Pending individual verification |
| CB03-1342 | L1938 | 11. Verify doctor laboratory orders. | Pending individual verification |
| CB03-1343 | L1939 | 12. Verify authorized laboratory result access. | Pending individual verification |
| CB03-1344 | L1940 | 13. Verify result revisions. | Pending individual verification |
| CB03-1345 | L1941 | 14. Verify patient portal release rules. | Pending individual verification |
| CB03-1346 | L1942 | 15. Test cross-campus permissions. | Pending individual verification |
| CB03-1347 | L1943 | 16. Verify pharmacy regressions. | Pending individual verification |
| CB03-1348 | L1944 | 17. Run complete Django and Flutter suites. | Pending individual verification |
| CB03-1349 | L1945 | 18. Update documentation. | Pending individual verification |
| CB03-1350 | L1947 | Do not simply replace EHR files with Laboratory 1.1 files or vice versa. | Pending individual verification |
| CB03-1351 | L1949 | The final integrated 1.2 application should contain: | Pending individual verification |
| CB03-1352 | L1951 | - CareBridge hospital website | Pending individual verification |
| CB03-1353 | L1952 | - Appointments | Pending individual verification |
| CB03-1354 | L1953 | - Patient accounts | Pending individual verification |
| CB03-1355 | L1954 | - Doctor dashboards | Pending individual verification |
| CB03-1356 | L1955 | - Multi-campus operations | Pending individual verification |
| CB03-1357 | L1956 | - Pharmacy | Pending individual verification |
| CB03-1358 | L1957 | - Laboratory | Pending individual verification |
| CB03-1359 | L1958 | - Electronic Health Records | Pending individual verification |
| CB03-1360 | L1960 | Do not claim full integration until this combined system has been tested. | Pending individual verification |
| CB03-1361 | L1964 | # PHASE 36 — DOCUMENTATION | Pending individual verification |
| CB03-1362 | L1966 | Create or update: | Pending individual verification |
| CB03-1363 | L1968 | - docs/CAREBRIDGE_1_2_RELEASE_NOTES.md | Pending individual verification |
| CB03-1364 | L1969 | - docs/CAREBRIDGE_1_2_SOURCE_AUDIT.md | Pending individual verification |
| CB03-1365 | L1970 | - docs/CAREBRIDGE_1_2_ROADMAP.md | Pending individual verification |
| CB03-1366 | L1971 | - docs/CAREBRIDGE_1_2_TASKS.md | Pending individual verification |
| CB03-1367 | L1972 | - docs/EHR_ARCHITECTURE.md | Pending individual verification |
| CB03-1368 | L1973 | - docs/EHR_DATABASE_DESIGN.md | Pending individual verification |
| CB03-1369 | L1974 | - docs/EHR_DATA_DICTIONARY.md | Pending individual verification |
| CB03-1370 | L1975 | - docs/EHR_API_DOCUMENTATION.md | Pending individual verification |
| CB03-1371 | L1976 | - docs/EHR_PERMISSION_MATRIX.md | Pending individual verification |
| CB03-1372 | L1977 | - docs/EHR_CLINICAL_WORKFLOWS.md | Pending individual verification |
| CB03-1373 | L1978 | - docs/EHR_SECURITY_THREAT_MODEL.md | Pending individual verification |
| CB03-1374 | L1979 | - docs/EHR_AUDIT_AND_PROVENANCE.md | Pending individual verification |
| CB03-1375 | L1980 | - docs/EHR_FHIR_MAPPING.md | Pending individual verification |
| CB03-1376 | L1981 | - docs/EHR_LABORATORY_1_1_INTEGRATION.md | Pending individual verification |
| CB03-1377 | L1982 | - docs/EHR_PHARMACY_INTEGRATION.md | Pending individual verification |
| CB03-1378 | L1983 | - docs/EHR_CLINICAL_VALIDATION_REQUIRED.md | Pending individual verification |
| CB03-1379 | L1984 | - docs/EHR_TEST_RESULTS.md | Pending individual verification |
| CB03-1380 | L1985 | - docs/EHR_PERFORMANCE_RESULTS.md | Pending individual verification |
| CB03-1381 | L1986 | - docs/EHR_MIGRATION_VERIFICATION.md | Pending individual verification |
| CB03-1382 | L1987 | - docs/ANDROID_BUILD_STATUS.md | Pending individual verification |
| CB03-1383 | L1988 | - docs/KNOWN_LIMITATIONS.md | Pending individual verification |
| CB03-1384 | L1989 | - docs/RELEASE_READINESS.md | Pending individual verification |
| CB03-1385 | L1991 | Documentation must accurately describe what is implemented. | Pending individual verification |
| CB03-1386 | L1993 | Do not label clinical features as validated simply because software tests pass. | Pending individual verification |
| CB03-1387 | L1995 | Do not claim a laboratory integration exists if only an adapter interface was implemented. | Pending individual verification |
| CB03-1388 | L1999 | # PHASE 37 — PROJECT PACKAGING AND DELIVERABLES | Pending individual verification |
| CB03-1389 | L2001 | Prepare the following deliverables when supported by the environment. | Pending individual verification |
| CB03-1390 | L2003 | ## Deliverable A | Pending individual verification |
| CB03-1391 | L2005 | `CareBridge-1.2-EHR-Project.zip` | Pending individual verification |
| CB03-1392 | L2007 | Include: | Pending individual verification |
| CB03-1393 | L2009 | - Complete Flutter source | Pending individual verification |
| CB03-1394 | L2010 | - Flutter Android source | Pending individual verification |
| CB03-1395 | L2011 | - Django backend | Pending individual verification |
| CB03-1396 | L2012 | - EHR models | Pending individual verification |
| CB03-1397 | L2013 | - EHR APIs | Pending individual verification |
| CB03-1398 | L2014 | - EHR Flutter screens | Pending individual verification |
| CB03-1399 | L2015 | - Existing hospital modules | Pending individual verification |
| CB03-1400 | L2016 | - Existing pharmacy modules | Pending individual verification |
| CB03-1401 | L2017 | - New Django migrations | Pending individual verification |
| CB03-1402 | L2018 | - Configuration examples | Pending individual verification |
| CB03-1403 | L2019 | - Automated tests | Pending individual verification |
| CB03-1404 | L2020 | - Documentation | Pending individual verification |
| CB03-1405 | L2021 | - Compiled Flutter Web build when available | Pending individual verification |
| CB03-1406 | L2022 | - Development launcher/configuration where applicable | Pending individual verification |
| CB03-1407 | L2024 | Do not include: | Pending individual verification |
| CB03-1408 | L2026 | - Real credentials | Pending individual verification |
| CB03-1409 | L2027 | - Patient data | Pending individual verification |
| CB03-1410 | L2028 | - Production secrets | Pending individual verification |
| CB03-1411 | L2029 | - Private signing keys | Pending individual verification |
| CB03-1412 | L2030 | - Unnecessary caches | Pending individual verification |
| CB03-1413 | L2031 | - Temporary test databases | Pending individual verification |
| CB03-1414 | L2033 | Do not include Laboratory 1.1 as implemented unless its code is actually integrated. | Pending individual verification |
| CB03-1415 | L2035 | ## Deliverable B | Pending individual verification |
| CB03-1416 | L2037 | `CareBridge-1.2-Android-Debug.apk` | Pending individual verification |
| CB03-1417 | L2039 | Produce only if the Android build succeeds. | Pending individual verification |
| CB03-1418 | L2041 | Provide it separately. | Pending individual verification |
| CB03-1419 | L2043 | ## Deliverable C | Pending individual verification |
| CB03-1420 | L2045 | `CareBridge-1.2-EHR-Test-Report.md` | Pending individual verification |
| CB03-1421 | L2047 | Report: | Pending individual verification |
| CB03-1422 | L2049 | - Django test count | Pending individual verification |
| CB03-1423 | L2050 | - Flutter test count | Pending individual verification |
| CB03-1424 | L2051 | - Passes and failures | Pending individual verification |
| CB03-1425 | L2052 | - Skipped tests | Pending individual verification |
| CB03-1426 | L2053 | - Migration tests | Pending individual verification |
| CB03-1427 | L2054 | - Browser tests | Pending individual verification |
| CB03-1428 | L2055 | - Performance tests | Pending individual verification |
| CB03-1429 | L2056 | - Android build verification | Pending individual verification |
| CB03-1430 | L2057 | - Physical-device tests pending | Pending individual verification |
| CB03-1431 | L2058 | - Security limitations | Pending individual verification |
| CB03-1432 | L2059 | - Clinical validation limitations | Pending individual verification |
| CB03-1433 | L2060 | - Laboratory integration status | Pending individual verification |
| CB03-1434 | L2062 | ## Deliverable D | Pending individual verification |
| CB03-1435 | L2064 | `CareBridge-1.2-EHR-Integration-Plan.md` | Pending individual verification |
| CB03-1436 | L2066 | Document how to combine the EHR development branch with the completed Laboratory 1.1 version. | Pending individual verification |
| CB03-1437 | L2068 | Include: | Pending individual verification |
| CB03-1438 | L2070 | - Shared model dependencies | Pending individual verification |
| CB03-1439 | L2071 | - Database migration reconciliation | Pending individual verification |
| CB03-1440 | L2072 | - API contracts | Pending individual verification |
| CB03-1441 | L2073 | - Authentication dependencies | Pending individual verification |
| CB03-1442 | L2074 | - Frontend routing changes | Pending individual verification |
| CB03-1443 | L2075 | - Integration tests | Pending individual verification |
| CB03-1444 | L2076 | - Data preservation checks | Pending individual verification |
| CB03-1445 | L2077 | - Remaining blockers | Pending individual verification |
| CB03-1446 | L2079 | ## Deliverable E | Pending individual verification |
| CB03-1447 | L2081 | `CareBridge-1.2-Release-Notes.md` | Pending individual verification |
| CB03-1448 | L2083 | Describe: | Pending individual verification |
| CB03-1449 | L2085 | - Implemented EHR features | Pending individual verification |
| CB03-1450 | L2086 | - Existing hospital features preserved | Pending individual verification |
| CB03-1451 | L2087 | - Existing pharmacy compatibility | Pending individual verification |
| CB03-1452 | L2088 | - New models | Pending individual verification |
| CB03-1453 | L2089 | - New APIs | Pending individual verification |
| CB03-1454 | L2090 | - New Flutter screens | Pending individual verification |
| CB03-1455 | L2091 | - Updated roles | Pending individual verification |
| CB03-1456 | L2092 | - Migration changes | Pending individual verification |
| CB03-1457 | L2093 | - Known limitations | Pending individual verification |
| CB03-1458 | L2094 | - Pending clinical validation | Pending individual verification |
| CB03-1459 | L2096 | Verify archive integrity and extracted file consistency. | Pending individual verification |
| CB03-1460 | L2098 | Only provide downloadable links for files actually created. | Pending individual verification |
| CB03-1461 | L2102 | # PHASE 38 — RELEASE ACCEPTANCE CRITERIA | Pending individual verification |
| CB03-1462 | L2104 | The independently developed EHR milestone is complete only when: | Pending individual verification |
| CB03-1463 | L2106 | 1. CareBridge 1.0.1 remains unchanged. | Pending individual verification |
| CB03-1464 | L2107 | 2. The EHR working copy is clearly identified as CareBridge 1.2. | Pending individual verification |
| CB03-1465 | L2108 | 3. Existing patient identities are reused. | Pending individual verification |
| CB03-1466 | L2109 | 4. Existing doctor accounts are reused. | Pending individual verification |
| CB03-1467 | L2110 | 5. Existing appointments remain functional. | Pending individual verification |
| CB03-1468 | L2111 | 6. Existing pharmacy operations remain functional. | Pending individual verification |
| CB03-1469 | L2112 | 7. Clinical encounter models are implemented. | Pending individual verification |
| CB03-1470 | L2113 | 8. Medical history is implemented. | Pending individual verification |
| CB03-1471 | L2114 | 9. Allergy records are implemented. | Pending individual verification |
| CB03-1472 | L2115 | 10. Diagnoses and problem lists are implemented. | Pending individual verification |
| CB03-1473 | L2116 | 11. Vital signs and observations are implemented. | Pending individual verification |
| CB03-1474 | L2117 | 12. Clinical notes support draft and finalization. | Pending individual verification |
| CB03-1475 | L2118 | 13. Finalized notes preserve revisions. | Pending individual verification |
| CB03-1476 | L2119 | 14. Care plans are implemented. | Pending individual verification |
| CB03-1477 | L2120 | 15. Medication reconciliation is integrated with existing data. | Pending individual verification |
| CB03-1478 | L2121 | 16. Clinical document permissions are enforced. | Pending individual verification |
| CB03-1479 | L2122 | 17. Patient consent records are handled appropriately. | Pending individual verification |
| CB03-1480 | L2123 | 18. Patient portal access is restricted. | Pending individual verification |
| CB03-1481 | L2124 | 19. Backend authorization is enforced. | Pending individual verification |
| CB03-1482 | L2125 | 20. Audit history exists for significant clinical actions. | Pending individual verification |
| CB03-1483 | L2126 | 21. Clinical APIs are connected to Flutter. | Pending individual verification |
| CB03-1484 | L2127 | 22. Django migrations are implemented and verified where possible. | Pending individual verification |
| CB03-1485 | L2128 | 23. Automated tests cover the main workflows. | Pending individual verification |
| CB03-1486 | L2129 | 24. Existing regression tests pass. | Pending individual verification |
| CB03-1487 | L2130 | 25. Flutter Web builds where the toolchain permits. | Pending individual verification |
| CB03-1488 | L2131 | 26. Android source compatibility is preserved. | Pending individual verification |
| CB03-1489 | L2132 | 27. Documentation matches actual implementation. | Pending individual verification |
| CB03-1490 | L2133 | 28. No real patient data is included. | Pending individual verification |
| CB03-1491 | L2134 | 29. Clinical validation gaps are documented. | Pending individual verification |
| CB03-1492 | L2135 | 30. Laboratory 1.1 integration is labeled accurately. | Pending individual verification |
| CB03-1493 | L2137 | The final combined CareBridge 1.2 release has an additional acceptance condition: | Pending individual verification |
| CB03-1494 | L2139 | **The actual completed Laboratory 1.1 code must be integrated and tested with the EHR.** | Pending individual verification |
| CB03-1495 | L2141 | If that cannot be completed due to missing source, do not misrepresent the independently developed EHR build as the final combined release. | Pending individual verification |
| CB03-1496 | L2145 | # PHASE 39 — EXECUTION RULES | Pending individual verification |
| CB03-1497 | L2147 | Follow these instructions throughout development. | Pending individual verification |
| CB03-1498 | L2149 | 1. Inspect the source before changing it. | Pending individual verification |
| CB03-1499 | L2150 | 2. Preserve original CareBridge 1.0.1. | Pending individual verification |
| CB03-1500 | L2151 | 3. Work in a separate 1.2 copy. | Pending individual verification |
| CB03-1501 | L2152 | 4. Never overwrite the independent 1.1 workspace. | Pending individual verification |
| CB03-1502 | L2153 | 5. Keep Flutter, Dart, Django and PostgreSQL. | Pending individual verification |
| CB03-1503 | L2154 | 6. Preserve existing functional modules. | Pending individual verification |
| CB03-1504 | L2155 | 7. Avoid unnecessary dependencies. | Pending individual verification |
| CB03-1505 | L2156 | 8. Reuse established architectural patterns. | Pending individual verification |
| CB03-1506 | L2157 | 9. Enforce authorization on the backend. | Pending individual verification |
| CB03-1507 | L2158 | 10. Use PostgreSQL transactions where needed. | Pending individual verification |
| CB03-1508 | L2159 | 11. Maintain migration integrity. | Pending individual verification |
| CB03-1509 | L2160 | 12. Do not invent medical facts. | Pending individual verification |
| CB03-1510 | L2161 | 13. Do not fabricate clinical results. | Pending individual verification |
| CB03-1511 | L2162 | 14. Do not claim medical certification. | Pending individual verification |
| CB03-1512 | L2163 | 15. Do not perform autonomous diagnosis. | Pending individual verification |
| CB03-1513 | L2164 | 16. Do not implement autonomous prescribing. | Pending individual verification |
| CB03-1514 | L2165 | 17. Do not invent successful tests. | Pending individual verification |
| CB03-1515 | L2166 | 18. Do not disable tests to hide failures. | Pending individual verification |
| CB03-1516 | L2167 | 19. Create focused regression tests. | Pending individual verification |
| CB03-1517 | L2168 | 20. Keep clinical documentation history. | Pending individual verification |
| CB03-1518 | L2169 | 21. Protect patient privacy. | Pending individual verification |
| CB03-1519 | L2170 | 22. Avoid leaking records in logs. | Pending individual verification |
| CB03-1520 | L2171 | 23. Keep the user interface accessible. | Pending individual verification |
| CB03-1521 | L2172 | 24. Preserve Flutter Web and Android compatibility. | Pending individual verification |
| CB03-1522 | L2173 | 25. Document external integration boundaries. | Pending individual verification |
| CB03-1523 | L2174 | 26. Report actual implementation status. | Pending individual verification |
| CB03-1524 | L2175 | 27. Keep changes modular and verifiable. | Pending individual verification |
| CB03-1525 | L2176 | 28. Use synthetic patient data. | Pending individual verification |
| CB03-1526 | L2177 | 29. Avoid destructive database resets. | Pending individual verification |
| CB03-1527 | L2178 | 30. Prioritize reliability and maintainability over unnecessary feature count. | Pending individual verification |
| CB03-1528 | L2182 | # PHASE 40 — HOW TO EXECUTE THE WORK | Pending individual verification |
| CB03-1529 | L2184 | Do not stop after producing a roadmap. | Pending individual verification |
| CB03-1530 | L2186 | Perform actual development. | Pending individual verification |
| CB03-1531 | L2188 | For each milestone: | Pending individual verification |
| CB03-1532 | L2190 | 1. Inspect relevant existing code. | Pending individual verification |
| CB03-1533 | L2191 | 2. Define the technical change. | Pending individual verification |
| CB03-1534 | L2192 | 3. Implement Django models when required. | Pending individual verification |
| CB03-1535 | L2193 | 4. Create migrations. | Pending individual verification |
| CB03-1536 | L2194 | 5. Implement services and permission checks. | Pending individual verification |
| CB03-1537 | L2195 | 6. Implement API endpoints. | Pending individual verification |
| CB03-1538 | L2196 | 7. Implement Flutter models and repositories. | Pending individual verification |
| CB03-1539 | L2197 | 8. Build Flutter screens. | Pending individual verification |
| CB03-1540 | L2198 | 9. Connect frontend to backend. | Pending individual verification |
| CB03-1541 | L2199 | 10. Write automated tests. | Pending individual verification |
| CB03-1542 | L2200 | 11. Run available tests. | Pending individual verification |
| CB03-1543 | L2201 | 12. Fix verified problems. | Pending individual verification |
| CB03-1544 | L2202 | 13. Update documentation. | Pending individual verification |
| CB03-1545 | L2203 | 14. Record completion status. | Pending individual verification |
| CB03-1546 | L2204 | 15. Continue with the next feasible milestone. | Pending individual verification |
| CB03-1547 | L2206 | Make reasonable technical decisions independently. | Pending individual verification |
| CB03-1548 | L2208 | Avoid repeatedly asking for ordinary implementation confirmations. | Pending individual verification |
| CB03-1549 | L2210 | If a clinical policy, external system, physical device or separate Laboratory 1.1 source is required, document the dependency accurately and continue with other safe tasks. | Pending individual verification |
| CB03-1550 | L2212 | If the workspace cannot finish every milestone in one session, preserve working code, a precise implementation checklist, and a resumable status report. | Pending individual verification |
| CB03-1551 | L2214 | Do not claim that unperformed future work is already finished. | Pending individual verification |
| CB03-1552 | L2218 | # PHASE 41 — FINAL REQUIRED REPORT | Pending individual verification |
| CB03-1553 | L2220 | At the end of the available development work, provide a structured engineering report. | Pending individual verification |
| CB03-1554 | L2222 | Include: | Pending individual verification |
| CB03-1555 | L2224 | ### A. Current version | Pending individual verification |
| CB03-1556 | L2225 | CareBridge Hospital 1.2 | Pending individual verification |
| CB03-1557 | L2227 | ### B. Existing features preserved | Pending individual verification |
| CB03-1558 | L2228 | List verified existing hospital and pharmacy functions. | Pending individual verification |
| CB03-1559 | L2230 | ### C. New EHR functionality | Pending individual verification |
| CB03-1560 | L2231 | List every implemented model, API and screen. | Pending individual verification |
| CB03-1561 | L2233 | ### D. Database changes | Pending individual verification |
| CB03-1562 | L2234 | List migrations and upgrade compatibility results. | Pending individual verification |
| CB03-1563 | L2236 | ### E. Testing | Pending individual verification |
| CB03-1564 | L2237 | List exact commands, pass/fail counts, skipped tests and tool limitations. | Pending individual verification |
| CB03-1565 | L2239 | ### F. Security | Pending individual verification |
| CB03-1566 | L2240 | Report implemented controls and unresolved risks. | Pending individual verification |
| CB03-1567 | L2242 | ### G. Laboratory integration | Pending individual verification |
| CB03-1568 | L2243 | State whether Laboratory 1.1 was actually imported and tested. | Pending individual verification |
| CB03-1569 | L2245 | ### H. Build artifacts | Pending individual verification |
| CB03-1570 | L2246 | List the verified project ZIP, web build and Android APK where created. | Pending individual verification |
| CB03-1571 | L2248 | ### I. Clinical readiness | Pending individual verification |
| CB03-1572 | L2249 | Clearly describe clinical and regulatory requirements still unresolved. | Pending individual verification |
| CB03-1573 | L2251 | ### J. Next steps | Pending individual verification |
| CB03-1574 | L2252 | Identify only remaining necessary work, ordered by risk and dependency. | Pending individual verification |
| CB03-1575 | L2256 | # FINAL MASTER INSTRUCTION | Pending individual verification |
| CB03-1576 | L2258 | **BEGIN DEVELOPMENT OF CAREBRIDGE HOSPITAL 1.2 — ELECTRONIC HEALTH RECORDS.** | Pending individual verification |
| CB03-1577 | L2260 | Your immediate tasks are: | Pending individual verification |
| CB03-1578 | L2262 | 1. Inspect the uploaded CareBridge 1.0.1 source. | Pending individual verification |
| CB03-1579 | L2263 | 2. Preserve the original project. | Pending individual verification |
| CB03-1580 | L2264 | 3. Create the CareBridge 1.2 working copy. | Pending individual verification |
| CB03-1581 | L2265 | 4. Audit existing Django models, Flutter features, APIs and migrations. | Pending individual verification |
| CB03-1582 | L2266 | 5. Create the EHR architecture and migration plan. | Pending individual verification |
| CB03-1583 | L2267 | 6. Implement patient clinical records. | Pending individual verification |
| CB03-1584 | L2268 | 7. Implement medical history and allergy records. | Pending individual verification |
| CB03-1585 | L2269 | 8. Implement clinical encounters. | Pending individual verification |
| CB03-1586 | L2270 | 9. Implement diagnoses and problem lists. | Pending individual verification |
| CB03-1587 | L2271 | 10. Implement vital signs and observations. | Pending individual verification |
| CB03-1588 | L2272 | 11. Implement professional doctor documentation. | Pending individual verification |
| CB03-1589 | L2273 | 12. Implement clinical notes and revision history. | Pending individual verification |
| CB03-1590 | L2274 | 13. Implement medication reconciliation. | Pending individual verification |
| CB03-1591 | L2275 | 14. Implement care plans and orders. | Pending individual verification |
| CB03-1592 | L2276 | 15. Implement secure clinical documents. | Pending individual verification |
| CB03-1593 | L2277 | 16. Implement consent and audit history. | Pending individual verification |
| CB03-1594 | L2278 | 17. Implement protected patient EHR access. | Pending individual verification |
| CB03-1595 | L2279 | 18. Develop integrated Flutter EHR workspaces. | Pending individual verification |
| CB03-1596 | L2280 | 19. Create laboratory integration contracts. | Pending individual verification |
| CB03-1597 | L2281 | 20. Integrate real Laboratory 1.1 code when supplied. | Pending individual verification |
| CB03-1598 | L2282 | 21. Run PostgreSQL and Django tests. | Pending individual verification |
| CB03-1599 | L2283 | 22. Run Flutter tests and analysis. | Pending individual verification |
| CB03-1600 | L2284 | 23. Verify migrations and existing hospital functionality. | Pending individual verification |
| CB03-1601 | L2285 | 24. Build web and Android artifacts when supported. | Pending individual verification |
| CB03-1602 | L2286 | 25. Produce the CareBridge 1.2 EHR development package. | Pending individual verification |
| CB03-1603 | L2287 | 26. Deliver accurate documentation and verification reports. | Pending individual verification |
| CB03-1604 | L2289 | **IMPORTANT FINAL REMINDERS** | Pending individual verification |
| CB03-1605 | L2291 | - The new project is **CareBridge Hospital 1.2**. | Pending individual verification |
| CB03-1606 | L2292 | - The previous 1.0.1 must remain unchanged. | Pending individual verification |
| CB03-1607 | L2293 | - Laboratory 1.1 is being developed separately. | Pending individual verification |
| CB03-1608 | L2294 | - Do not overwrite Laboratory 1.1. | Pending individual verification |
| CB03-1609 | L2295 | - Do not claim Laboratory 1.1 integration without actual code and tests. | Pending individual verification |
| CB03-1610 | L2296 | - This must remain one coherent Flutter + Django + PostgreSQL hospital application. | Pending individual verification |
| CB03-1611 | L2297 | - Use fictional patient and clinical data. | Pending individual verification |
| CB03-1612 | L2298 | - Do not claim production or clinical readiness without independent validation. | Pending individual verification |
| CB03-1613 | L2299 | - Deliver actual working code rather than only documentation. | Pending individual verification |
| CB03-1614 | L2301 | **START THE ACTUAL IMPLEMENTATION NOW.** | Pending individual verification |

## CB04 Emergency Department, 1.6/CareBridge-1.6-Emergency-Gap-Report.pdf

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB04-0001 | p1.1.1 | CAREBRIDGE HOSPITAL 1.6 / EMERGENCY DEPARTMENT | Pending individual verification |
| CB04-0002 | p1.2.1 | What is missing in the ED workflow | Pending individual verification |
| CB04-0003 | p1.3.1 | The four highest-priority gaps affect a patient's identity, who owns the encounter, how urgency is recorded, and who follows up after departure. | Pending individual verification |
| CB04-0004 | p1.4.1 | Patient identification | Pending individual verification |
| CB04-0005 | p1.5.1 | An authorized user can link a temporary identity to a verified patient. | Pending individual verification |
| CB04-0006 | p1.5.2 | The board still displays the temporary label after verification. | Pending individual verification |
| CB04-0007 | p1.5.3 | Staff need a visible reconciliation status, a duplicate-review queue and a supervised way to correct a mistaken link while preserving the original record. | Pending individual verification |
| CB04-0008 | p1.6.1 | Physician responsibility at shift change | Pending individual verification |
| CB04-0009 | p1.7.1 | The receiving clinician can acknowledge a handover, but the ED assignment service rejects a replacement physician once the encounter has an owner. | Pending individual verification |
| CB04-0010 | p1.7.2 | A shift change needs a recorded transfer of responsibility and corresponding chart access. | Pending individual verification |
| CB04-0011 | p1.7.3 | Inpatient handover also currently requires the receiving ward manager to hold an ED unit grant. | Pending individual verification |
| CB04-0012 | p1.8.1 | Triage and reassessment | Pending individual verification |
| CB04-0013 | p1.9.1 | The current form records a clinician-selected training priority from 1 to 3 and a reason. | Pending individual verification |
| CB04-0014 | p1.9.2 | Reassessments preserve earlier entries. | Pending individual verification |
| CB04-0015 | p1.9.3 | Missing pieces include versioned instruments, population-specific forms and reassessment-due indicators driven by approved local policy. | Pending individual verification |
| CB04-0016 | p1.9.4 | Clinical approval is still required before enabling a real instrument. | Pending individual verification |
| CB04-0017 | p1.10.1 | Discharge and follow-up | Pending individual verification |
| CB04-0018 | p1.11.1 | The treating physician can document instructions, follow-up and outstanding items. | Pending individual verification |
| CB04-0019 | p1.11.2 | A departure can still be recorded without confirming the summary, medication reconciliation or ownership of pending results. | Pending individual verification |
| CB04-0020 | p1.11.3 | The ED detail view closes after departure. | Pending individual verification |
| CB04-0021 | p1.11.4 | Post-departure review and corrections need an authorized workflow. | Pending individual verification |
| CB04-0022 | p1.11.5 | Departures before evaluation or at the patient's direction also need locally approved handling. | Pending individual verification |
| CB04-0023 | p1.12.1 | Build 50000 &#124; Synthetic integration and local acceptance testing 1 / 3 | Pending individual verification |
| CB04-0024 | p2.1.1 | CAREBRIDGE HOSPITAL 1.6 / EMERGENCY DEPARTMENT | Pending individual verification |
| CB04-0025 | p2.2.1 | Operational and integration gaps | Pending individual verification |
| CB04-0026 | p2.3.1 | Core workflows are database-backed. | Pending individual verification |
| CB04-0027 | p2.3.2 | The outstanding work affects how staff coordinate several workflows during the same visit. | Pending individual verification |
| CB04-0028 | p2.4.1 | Patient board and treatment spaces | Pending individual verification |
| CB04-0029 | p2.5.1 | The board lists active visits, priority, bay and disposition. | Pending individual verification |
| CB04-0030 | p2.5.2 | Staff still lack one view of overdue reassessments, tasks, consultations and pending results, with full area and clinician filters. | Pending individual verification |
| CB04-0031 | p2.5.3 | Bay allocation and cleaning confirmation work. | Pending individual verification |
| CB04-0032 | p2.5.4 | Cleaning assignment, inspection and maintenance stages remain open. | Pending individual verification |
| CB04-0033 | p2.6.1 | Observations, resuscitation and medication | Pending individual verification |
| CB04-0034 | p2.7.1 | ED detail shows up to 30 recent qualifying EHR entries. | Pending individual verification |
| CB04-0035 | p2.7.2 | Longitudinal trends, configurable observation plans and a dedicated resuscitation timeline remain incomplete. | Observation plans and trends are implemented. Build 50004 verified the dedicated resuscitation documentation timeline and addenda. |
| CB04-0036 | p2.7.3 | Nursing can document notes and vitals. | Pending individual verification |
| CB04-0037 | p2.7.4 | Dedicated ED eMAR and an end-to-end ED prescribing, dispensing and administration journey remain open. | Pending individual verification |
| CB04-0038 | p2.8.1 | Consultations, communications and external exchange | Pending individual verification |
| CB04-0039 | p2.9.1 | EHR referrals, internal acknowledgements and manually recorded transfer acceptance exist. | Pending individual verification |
| CB04-0040 | p2.9.2 | Missing or unverified work includes ED consultation follow-up and response times, timed escalation, confirmed delivery to external recipients, electronic ambulance handover, and external FHIR or admission, discharge and transfer (ADT) exchange. | Partially addressed in build 50003. Internal deadline tracking and named escalation are implemented. External delivery and exchange remain open. |
| CB04-0041 | p2.10.1 | Staff, surge and safeguarding | Pending individual verification |
| CB04-0042 | p2.11.1 | Staff have expiring unit grants. | Pending individual verification |
| CB04-0043 | p2.11.2 | Staff credential administration screens, surge staffing and temporary-capacity workflows remain incomplete. | Partially addressed in build 50003. Surge duty and capacity history are implemented. Credential administration acceptance remains open. |
| CB04-0044 | p2.11.3 | Special-population and safeguarding workflows need both software support and institution-approved privacy and consent rules. | Restricted software foundations passed the build 50004 regression. Institutional privacy and consent approval remains open. |
| CB04-0045 | p2.12.1 | Reports and audit history | Pending individual verification |
| CB04-0046 | p2.13.1 | Reports include arrivals, occupancy, boarding and several time measures. | Pending individual verification |
| CB04-0047 | p2.13.2 | Historical occupancy, staffing workload, pending diagnostic counts and authorized campus comparisons remain incomplete. | Local occupancy, staffing and diagnostic totals are implemented. Build 50004 verified the authorized campus comparison with small-count suppression. |
| CB04-0048 | p2.13.3 | ED events do not consistently retain the actor's role at the time, effective occurrence time and a direct request identifier. | Pending individual verification |
| CB04-0049 | p2.14.1 | Build 50000 &#124; Synthetic integration and local acceptance testing 2 / 3 | Pending individual verification |
| CB04-0050 | p3.1.1 | CAREBRIDGE HOSPITAL 1.6 / EMERGENCY DEPARTMENT | Pending individual verification |
| CB04-0051 | p3.2.1 | Verification still needed | Pending individual verification |
| CB04-0052 | p3.3.1 | The following evidence comes from the packaged release report. | Pending individual verification |
| CB04-0053 | p3.3.2 | The gap audit reviewed source and release evidence without rerunning the suites. | Pending individual verification |
| CB04-0054 | p3.4.1 | What has already passed | Pending individual verification |
| CB04-0055 | p3.5.1 | The release records 130 Django/PostgreSQL tests, 45 Flutter tests, clean Flutter analysis and a compiled Web release. | Pending individual verification |
| CB04-0056 | p3.5.2 | Four Chromium journeys passed: unidentified ED arrival, laboratory order through patient PDF download, radiology cancellation and synthetic image viewing. | Pending individual verification |
| CB04-0057 | p3.5.3 | These totals cover the whole project. | Pending individual verification |
| CB04-0058 | p3.6.1 | End-to-end ED acceptance | Pending individual verification |
| CB04-0059 | p3.7.1 | Only the unidentified-arrival Chromium journey directly exercises the ED interface. | Pending individual verification |
| CB04-0060 | p3.7.2 | A complete multi-role browser journey through triage, shift change, treatment, admission or discharge and follow-up remains open. | Pending individual verification |
| CB04-0061 | p3.7.3 | Additional concurrency cases include conflicting dispositions, transfer during a decision and identity reconciliation during documentation. | Pending individual verification |
| CB04-0062 | p3.8.1 | Load, accessibility and operational review | Pending individual verification |
| CB04-0063 | p3.9.1 | The benchmark measured serial board reads across 600 synthetic visit rows in one unit. | Pending individual verification |
| CB04-0064 | p3.9.2 | Representative multi-campus concurrent load, independent accessibility testing, privacy and audit review, and an operational downtime rehearsal remain open. | Pending individual verification |
| CB04-0065 | p3.10.1 | Android build and signing | Pending individual verification |
| CB04-0066 | p3.11.1 | Android source declares version 1.6.0+50000. | Pending individual verification |
| CB04-0067 | p3.11.2 | The build environment lacked the required SDK packages because their license had not been accepted. | Pending individual verification |
| CB04-0068 | p3.11.3 | There is no verified APK, signing comparison, in-place upgrade test or physical-device acceptance for build 50000. | Pending individual verification |
| CB04-0069 | p3.12.1 | Integration already demonstrated | Pending individual verification |
| CB04-0070 | p3.13.1 | Laboratory 1.1 source is included. | Pending individual verification |
| CB04-0071 | p3.13.2 | A synthetic ED order was tested through release and amendment. | Pending individual verification |
| CB04-0072 | p3.13.3 | Inpatient admission was tested through receiving acknowledgement and physical placement. | Pending individual verification |
| CB04-0073 | p3.13.4 | External laboratory analyzers and exchange with another hospital remain unverified. | Pending individual verification |
| CB04-0074 | p3.14.1 | Build 50000 &#124; Synthetic integration and local acceptance testing 3 / 3 | Pending individual verification |

## CB05 Emergency Department, 1.6/CareBridge-1.6-Integration-Plan.md

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB05-0001 | L1 | # CareBridge Hospital 1.6 integration plan | Pending individual verification |
| CB05-0002 | L3 | &#124; Module &#124; Verified source and boundary &#124; | Pending individual verification |
| CB05-0003 | L4 | &#124;---&#124;---&#124; | Pending individual verification |
| CB05-0004 | L5 | &#124; EHR 1.2 &#124; ED creates or links one existing EHR Encounter. Structured observations and notes use EHR APIs and revision checks. &#124; | Pending individual verification |
| CB05-0005 | L6 | &#124; Pharmacy &#124; Prescribing, dispensing and stock continue in the original pharmacy domain. The ED does not infer administration from an order. A dedicated ED medication journey remains unverified. &#124; | Pending individual verification |
| CB05-0006 | L7 | &#124; Nursing 1.4 &#124; ED nursing assignments reuse EHR assignments. Registered nursing competency controls still apply. Inpatient eMAR retains its placement requirements. ED-specific eMAR is pending. &#124; | Pending individual verification |
| CB05-0007 | L8 | &#124; Inpatient 1.3 &#124; Requests, reservations and stays remain inpatient-owned. Receiving acknowledgement and physical admission coordinate ED turnover. &#124; | Pending individual verification |
| CB05-0008 | L9 | &#124; Radiology 1.5 &#124; Existing RIS accepts eligible encounters and released reports remain in the EHR. ED-specific order-to-result browser acceptance is pending. &#124; | Pending individual verification |
| CB05-0009 | L10 | &#124; Laboratory 1.1 &#124; Actual 1.1 LIS source is integrated in the 1.6 copy. An ED clinician creates an encounter-linked LabOrder through the original LIS service. The assigned physician sees specimen statuses, pending critical acknowledgement and current released values in ED detail. Unreleased or in-amendment values are withheld there. Patient report delivery uses the original LIS release rules. Physical analyzers and external LIS interfaces have not been connected. &#124; | Pending individual verification |
| CB05-0010 | L12 | Preserve all migration histories. Rehearse future merges on copies with synthetic data and verify patient, campus, encounter and status semantics. Require explicit permissions for released results and preserve original event provenance. | Pending individual verification |
| CB05-0011 | L14 | ### Independent laboratory line | Pending individual verification |
| CB05-0012 | L16 | The input CareBridge-1.1-Project.zip passed archive integrity checking with SHA-256 326d072c2d13622c108475c10ecc5272ce2e6a0ba643e529e2443f44cc2a3894. The lab and hospital lines contain different care.0008 files that both adjust the role choices. The integrated project retains the complete 1.5 care migration history. New care.0011 brings the role choices together. The original laboratory.0001 migration is included byte-for-byte. Laboratory.0002 adds a nullable EHR encounter reference. Outpatient orders remain valid. This upgrade does not combine rows from two separately deployed patient databases. Identity resolution across such deployments needs a separate migration project. Legacy EHR ClinicalOrder laboratory requests and the nursing contract are separate from the new ED-to-LIS order action. | Pending individual verification |

## CB06 Emergency Department, 1.6/CareBridge-1.6-Remaining-Work-50001.pdf

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB06-0001 | p1.1.1 | CAREBRIDGE HOSPITAL / EMERGENCY DEPARTMENT Remaining work after build 50001 | Pending individual verification |
| CB06-0002 | p1.2.1 | Copyable Codex prompt for the synthetic-data development release | Pending individual verification |
| CB06-0003 | p1.3.1 | Start from CareBridge-1.6-Emergency-50001.zip in a separate working copy. | Pending individual verification |
| CB06-0004 | p1.3.2 | Preserve historical migrations. | Pending individual verification |
| CB06-0005 | p1.3.3 | Check each item against the source before editing and retain the working identity reversal, physician coverage, ward acknowledgement and discharge review workflows. | Pending individual verification |
| CB06-0006 | p1.4.1 | 1. | Pending individual verification |
| CB06-0007 | p1.4.2 | Patient identity and handover | Pending individual verification |
| CB06-0008 | p1.5.1 | Add a duplicate-review queue and supervised reconciliation across linked charts. | Pending individual verification |
| CB06-0009 | p1.5.2 | Preserve original authorship and identifiers. | Pending individual verification |
| CB06-0010 | p1.5.3 | Test outstanding orders and result ownership when a physician hands over or a duty grant expires. | Pending individual verification |
| CB06-0011 | p1.6.1 | 2. | Pending individual verification |
| CB06-0012 | p1.6.2 | Triage and reassessment | Pending individual verification |
| CB06-0013 | p1.7.1 | Add versioned assessment instruments, age-specific forms and policy-driven reassessment reminders. | Pending individual verification |
| CB06-0014 | p1.7.2 | Keep the existing clinician-entered due time. | Pending individual verification |
| CB06-0015 | p1.7.3 | Activate clinical rules only after local approval and validation. | Pending individual verification |
| CB06-0016 | p1.8.1 | 3. | Pending individual verification |
| CB06-0017 | p1.8.2 | Patient board and treatment spaces | Pending individual verification |
| CB06-0018 | p1.9.1 | Show open tasks, consultations and pending diagnostics alongside overdue reassessments. | Pending individual verification |
| CB06-0019 | p1.9.2 | Extend filters to area and assigned nurse. | Implemented in the API and Flutter source. PostgreSQL tests cover the nurse and current-area filters and preserve existing ungrouped spaces. Rebuilt browser acceptance remains open. See [ED board](ED_PATIENT_BOARD.md). |
| CB06-0020 | p1.9.3 | Model temporary capacity and define when inspection is mandatory. | Pending individual verification |
| CB06-0021 | p1.10.1 | 4. | Pending individual verification |
| CB06-0022 | p1.10.2 | Clinical documentation and medication | Pending individual verification |
| CB06-0023 | p1.11.1 | Add longitudinal trends, configurable observation plans and a resuscitation timeline. | Observation trends and plans passed earlier checks. Build 50004 verified the resuscitation timeline and addenda. |
| CB06-0024 | p1.11.2 | Verify ED prescribing through pharmacy review, dispensing and actual administration, including refusals, corrections and duplicate submissions. | Pending individual verification |
| CB06-0025 | p1.12.1 | 5. | Pending individual verification |
| CB06-0026 | p1.12.2 | Departure and follow-up | Pending individual verification |
| CB06-0027 | p1.13.1 | Document departure before evaluation and patient-directed departure. | Pending individual verification |
| CB06-0028 | p1.13.2 | Keep actual departure time distinct from discharge checklist completion. | Pending individual verification |
| CB06-0029 | p1.13.3 | Support authorized post-departure corrections and reassignment of outstanding results. | Pending individual verification |
| CB06-0030 | p1.14.1 | 6. | Pending individual verification |
| CB06-0031 | p1.14.2 | Consultations and external exchange | Pending individual verification |
| CB06-0032 | p1.15.1 | Track consultation ownership, response times and overdue escalation. | Pending individual verification |
| CB06-0033 | p1.15.2 | Verify external delivery, electronic ambulance handover and HL7 ADT/FHIR exchange with an authorized test partner. | Authorized partner delivery, handover, ADT and FHIR testing remain open. The local FHIR schema checks passed. |
| CB06-0034 | p1.16.1 | 7. | Pending individual verification |
| CB06-0035 | p1.16.2 | Surge, safeguarding and reporting | Pending individual verification |
| CB06-0036 | p1.17.1 | Add time-limited surge staffing and capacity declarations, restricted safeguarding workflows, historical occupancy, staffing workload, pending diagnostic counts and authorized cross-campus comparisons. | Builds 50003 and 50004 implement the local staffing, capacity, occupancy, diagnostic workload, restricted documentation and authorized comparison workflows. Institutional acceptance remains open. |
| CB06-0037 | p1.18.1 | 8. | Pending individual verification |
| CB06-0038 | p1.18.2 | Audit and release evidence | Pending individual verification |
| CB06-0039 | p1.19.1 | Check event-time and actor provenance across every write path. | Pending individual verification |
| CB06-0040 | p1.19.2 | Run mixed multi-user load tests, end-to-end browser journeys and independent accessibility review. | Pending individual verification |
| CB06-0041 | p1.19.3 | Verify Android build, signing and device behavior when the environment supports them. | Pending individual verification |
| CB06-0042 | p1.20.1 | Acceptance | Pending individual verification |
| CB06-0043 | p1.21.1 | Use fictional records. | Pending individual verification |
| CB06-0044 | p1.21.2 | Report actual tests, migration checks and unresolved dependencies. | Pending individual verification |
| CB06-0045 | p1.21.3 | Keep external exchange, hardware and clinical validation pending until evidence is available. | Pending individual verification |

## CB07 Inpatient-Reviewed 1.3/CareBridge-1.3-Requirements-Audit.md

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB07-0001 | L1 | # CareBridge Hospital 1.3 — Requirements review | Pending individual verification |
| CB07-0002 | L3 | December 4, 2026. The attached 37-section brief matches the original 1.3 brief byte for byte. The prior 1.3 ZIP, frozen EHR and separate Laboratory archives were retained. A clean extraction of the prior 1.3 release was used for this review. | Pending individual verification |
| CB07-0003 | L5 | &#124; Brief sections &#124; What was inspected or corrected &#124; Evidence and remaining limits &#124; | Pending individual verification |
| CB07-0004 | L6 | &#124;---&#124;---&#124;---&#124; | Pending individual verification |
| CB07-0005 | L7 | &#124; 1–6. Scope, stack, reuse, architecture &#124; Django inpatient app, shared patient, physician, campus, department, EHR and pharmacy references, Flutter navigation &#124; Baseline SHA and architecture appear in INPATIENT_PLAN.md. Tests exercise synthetic identities and records. &#124; | Pending individual verification |
| CB07-0006 | L8 | &#124; 7–10. Physical inventory and availability &#124; Added a room maintenance flag, audited room-maintenance action and placement checks. Defaults to false for existing rooms. The bed table now includes campus, occupancy, reservation, cleaning and operational fields and role-permitted actions. &#124; Tests cover whole-room closure, unauthorized changes, occupied-room refusal and reopening with an individually blocked bed. State precedence puts occupancy first, then location closure, room maintenance, individual operational restriction, hygiene, room restriction, reservation and availability. &#124; | Pending individual verification |
| CB07-0007 | L9 | &#124; 11–14. Admission, concurrency, reservations &#124; Confirmed request, approval, waitlist, identity check, placement, competing transactions and replay. The active reservations list now checks expiry at read time. A clinical reader can see the admission reason and requesting clinician. &#124; Tests cover assignment and reservation races, identical and changed-payload retries, waitlisting and expiry. Closing expired ledger entries remains on demand. &#124; | Pending individual verification |
| CB07-0008 | L10 | &#124; 15–18. Transfer, handover, EHR and nursing work &#124; Clinical handover rows now include patient and ward references and the actual sent and acknowledged timestamps from the existing event history. The operational transfer list omits clinical handover text. &#124; Synthetic transfer tests cover destination acceptance, distinct receiving staff, current bed, clinical handover and loss of the previous stay-linked nursing assignment. Receiving-physician takeover across campuses requires a locally agreed clinical policy. &#124; | Pending individual verification |
| CB07-0009 | L11 | &#124; 19–22. Discharge and turnover &#124; Inspected structured planning, linked discharge document, authorized clinician, departure and turnover steps. Cleaning and inspection are separate role-scoped writes. &#124; API lifecycle tests and Flutter cleaning submission. Local discharge policy, transport and instructions require clinician review. Clinical discharge criteria have not been validated or approved. &#124; | Pending individual verification |
| CB07-0010 | L12 | &#124; 23–27. Workspaces, UI, routes and contracts &#124; Reviewed the scoped dashboard, resource lists, filters, tables, form commands, PostgreSQL models and generated OpenAPI. Aggregate reporting now exposes campus and ward filters in Flutter. &#124; Flutter tests cover loading, responsive layouts, form validation, errors, retry, cleaning submission and filter requests. The mobile-width Chromium test uses the compiled Web app and MFA. &#124; | Pending individual verification |
| CB07-0011 | L13 | &#124; 28–29. Permissions and event history &#124; Commands perform server-side scope checks. Structured clinical handover details stay on authorized clinical resources. Operational history records actor, time and state changes. &#124; Synthetic role, authorization and race tests. Application audit controls require separate production retention and independent security assessment. &#124; | Pending individual verification |
| CB07-0012 | L14 | &#124; 30–32. Interoperability, pharmacy, Laboratory and statistics &#124; Reviewed future FHIR and ADT mappings, pending Laboratory merge contract, and report calculations. A true zero-duration average now returns zero. &#124; Integration plan and PostgreSQL regression suite. No live interface or external clinical validation. &#124; | Pending individual verification |
| CB07-0013 | L15 | &#124; 33–37. Tests, migration, release &#124; Verified database and UI suites, schema, compiled Web, archive integrity and fresh-extraction checks. &#124; See INPATIENT_VERIFICATION.md. Android installation, signing and acceptance remain open. &#124; | Pending individual verification |
| CB07-0014 | L17 | ## Report definitions | Pending individual verification |
| CB07-0015 | L19 | Reports are scoped to authorized wards and accept optional campus and ward IDs. Active inpatients count open assignments. Bed state totals count individual physical beds by their effective state. Ward and campus occupancy report occupied and installed bed counts. Their ratio is the installed-capacity occupancy rate. Daily admissions count stays started on each date in the requested ward. Daily discharges count stays departed on each date in their final ward. Stay hours average departure minus admission across completed stays. Transfer hours average completion minus request time across completed transfers into the selected wards. A null average indicates an empty sample. Admission status counts requests by current status. Disposition groups completed discharges by documented disposition. Pending transfers count requested or accepted moves into the selected wards. | Pending individual verification |
| CB07-0016 | L21 | ## Release checks and acceptance | Pending individual verification |
| CB07-0017 | L23 | The Android SDK manager reached its package catalog. Installation of the Android 36 platform, build-tools 35.0.0 and platform-tools was declined because their licenses had not been accepted. No Android APK or device result exists for this revision. The local clinical policy, complete multi-role user acceptance, live interoperability, performance under operational load and release signing require separate acceptance. Clinical testing in this review used synthetic records. | Pending individual verification |
| CB07-0018 | L25 | # CareBridge Hospital 1.3 — Inpatient verification | Pending individual verification |
| CB07-0019 | L27 | December 4, 2026. Development release for further integration and local acceptance testing with synthetic data. Clinical governance, production operations and device acceptance remain open. | Pending individual verification |
| CB07-0020 | L29 | &#124; Check &#124; Result &#124; Coverage &#124; | Pending individual verification |
| CB07-0021 | L30 | &#124;---&#124;---&#124;---&#124; | Pending individual verification |
| CB07-0022 | L31 | &#124; Frozen 1.2 baseline &#124; 65 Django and 25 Flutter tests passed &#124; Before inpatient changes &#124; | Pending individual verification |
| CB07-0023 | L32 | &#124; PostgreSQL 16.2 &#124; 72 Django tests passed &#124; Includes hospital, pharmacy, EHR and seven inpatient regression cases &#124; | Pending individual verification |
| CB07-0024 | L33 | &#124; Concurrent requests &#124; Passed two real database races &#124; Two staff requests competed for one bed in assignment and reservation scenarios. Exactly one succeeded in each race. &#124; | Pending individual verification |
| CB07-0025 | L34 | &#124; Admission through discharge &#124; Passed with synthetic patients &#124; Requests, waiting, placement, duplicate retry, handover, cross-campus transfer, clinical approval, departure and turnover. See backend/tests/test_inpatient.py for the individual assertions. &#124; | Pending individual verification |
| CB07-0026 | L35 | &#124; Migration rehearsal &#124; Restored populated 1.2 PostgreSQL backup and applied the 1.3 migrations, including inpatient.0003_room_maintenance &#124; A synthetic 1.3 room and bed were also carried forward with the default maintenance flag cleared. All 5,311 existing records across 43 hospital, pharmacy, identity and EHR tables retained identical whole-row digests. A repeat migration found nothing pending. &#124; | Pending individual verification |
| CB07-0027 | L36 | &#124; Django and OpenAPI &#124; System check, migration drift check and schema validation passed &#124; Contract in docs/openapi.yaml &#124; | Pending individual verification |
| CB07-0028 | L37 | &#124; Flutter &#124; 34 tests passed, analysis found no issues &#124; Nine inpatient cases plus 25 baseline cases &#124; | Pending individual verification |
| CB07-0029 | L38 | &#124; Web &#124; Release build succeeded &#124; Compiled assets included under frontend/build/web &#124; | Pending individual verification |
| CB07-0030 | L39 | &#124; Chromium &#124; Passed at 390 × 844 &#124; Real MFA session established through Django. A bed manager created a bed with keyboard input in Flutter, reloaded the page and verified persistence. Broader clinical journeys were exercised through the API. &#124; | Pending individual verification |
| CB07-0031 | L40 | &#124; Android &#124; The SDK manager declined package installation because the SDK licenses were unaccepted. The debug build reported no Android SDK &#124; Source version 1.3.0+20000. APK generation, signing compatibility, in-place upgrade and device operation remain unverified. &#124; | Pending individual verification |
| CB07-0032 | L44 | ## Local acceptance | Pending individual verification |
| CB07-0033 | L46 | Use a disposable PostgreSQL database and synthetic accounts. Follow the README for environment setup. Run Django migrations, then configure the required staff roles and campus links. Use the inpatient workspace to create a ward, room and bed. Open a synthetic encounter as its physician, request admission, have an authorized staff member approve and place the patient, then exercise transfer, handover, discharge and turnover under distinct accounts. Confirm the occupied bed stays unavailable through handover and the departed patient's bed stays unavailable through cleaning and inspection. Review the audit history and verify that housekeeping sees only operational fields. Run pytest from backend, and flutter analyze, flutter test and flutter build web --release from frontend. The additional compiled-Web check is pytest -q tests/browser_inpatient.py and requires Playwright Chromium. | Pending individual verification |
| CB07-0034 | L48 | ## Limits to sign-off | Pending individual verification |
| CB07-0035 | L50 | - Human acceptance is pending for each role on desktop and mobile, assistive technology, and the complete clinical and nursing journey. A mobile browser viewport covers layout only. | Pending individual verification |
| CB07-0036 | L51 | - The PostgreSQL transaction lock serializes ADT writers across campuses. Throughput and latency under representative operational load have not been measured. An expired reservation stops blocking placement immediately. Status cleanup is performed on demand. | Pending individual verification |
| CB07-0037 | L52 | - Audit events are protected by application permissions. External immutable archival, retention policy and independent review require deployment decisions. | Pending individual verification |
| CB07-0038 | L53 | - The receiving operational team can acknowledge a cross-campus transfer. The named source physician retains encounter responsibility. A receiving-physician takeover requires an agreed clinical workflow. | Pending individual verification |
| CB07-0039 | L54 | - Completed movement history is retained. Correct an executed transfer through a new authorized movement. Reversing an executed admission or discharge requires a separately validated correction process. | Pending individual verification |
| CB07-0040 | L55 | - Laboratory integration, live interoperability, release signing, recovery under real operating conditions and clinical validation remain pending. The package contains synthetic development workflows and carries no approval for real patient care. | Pending individual verification |
| CB07-0041 | L57 | ## Final archive verification | Pending individual verification |
| CB07-0042 | L59 | CareBridge-1.3-Inpatient-Reviewed.zip is 11,836,583 bytes. SHA-256: c59e0be318c6e56cc76259878d2c0df658708cdcab4308be2fb8f746280a6a6a. All ZIP members passed CRC and extracted-byte verification. The Django suite (72 tests) and separate Playwright Chromium check passed from an independent extraction. The packaged OpenAPI schema matched a fresh generation. | Pending individual verification |

## CB08 Liboratory 1.1/CareBridge-1.1-Requirements-Audit.md

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB08-0001 | L1 | # Laboratory phase acceptance status | Pending individual verification |
| CB08-0002 | L3 | &#124; Requested phases &#124; Current evidence &#124; Acceptance still open &#124; | Pending individual verification |
| CB08-0003 | L4 | &#124;---&#124;---&#124;---&#124; | Pending individual verification |
| CB08-0004 | L5 | &#124; 0–2, audit, architecture, roles &#124; Baseline archive fingerprint, mounted lab app, authenticated roles and campus-based access tests &#124; Hospital access review and named clinical owners &#124; | Pending individual verification |
| CB08-0005 | L6 | &#124; 3–5, catalog, orders, collection &#124; Persisted tests and panels, booking-linked ordering, patient identity check and recollection with new accession &#124; Local catalog approval, sample collection SOP and operator usability &#124; | Pending individual verification |
| CB08-0006 | L7 | &#124; 6–8, labels, technician worklist, result entry &#124; Code 128 PDF label, accession search, campus workflow, draft and submission tests &#124; Physical scanners, label dimensions, media and printers &#124; | Pending individual verification |
| CB08-0007 | L8 | &#124; 9–11, QC, review and critical communication &#124; QA gates at approval and release, manual QC and equipment records, release versioning, escalation history, acknowledgement and replay checks &#124; Approval of method-specific QC validity and acknowledgement windows, calibration validation, clinical coverage and external delivery &#124; | Pending individual verification |
| CB08-0008 | L9 | &#124; 12–15, reports, portal, campuses, analytics &#124; Authorized report PDF, versioned amendments, patient visibility checks, scoped orders, operational reports and CSV API &#124; Independent approval of report layouts, operational definitions and acceptance of inter-campus handoffs &#124; | Pending individual verification |
| CB08-0009 | L10 | &#124; 16–18, API, Flutter and hospital integration &#124; OpenAPI artifact, restored staff action screens, operational worklist and configuration forms. Full regression suite covers shared hospital/pharmacy &#124; Independent accessibility review and broader full-role UI acceptance &#124; | Pending individual verification |
| CB08-0010 | L11 | &#124; 19, interoperability &#124; Local mapping of released snapshots with reference and visibility assertions &#124; External systems, terminology bindings, implementation guides and interoperability certification &#124; | Pending individual verification |
| CB08-0011 | L12 | &#124; 20–24, database, privacy, automated tests, workflow and performance &#124; Populated upgrade fingerprint comparison, concurrency and role tests, release Web workflow and synthetic benchmark &#124; Deployment-specific load, backup operations, downtime and independent privacy/security review &#124; | Pending individual verification |
| CB08-0012 | L13 | &#124; 25–27, builds, packaging and handoff &#124; Verified source and compiled Web package, release documentation and original checkpoint &#124; Android build environment, signing, physical phone acceptance and clinical validation &#124; | Pending individual verification |
| CB08-0013 | L15 | ## Evidence by requirement | Pending individual verification |
| CB08-0014 | L17 | &#124; Phase &#124; Previously incomplete or relevant acceptance point &#124; Build 6001 evidence and boundary &#124; | Pending individual verification |
| CB08-0015 | L18 | &#124;---&#124;---&#124;---&#124; | Pending individual verification |
| CB08-0016 | L19 | &#124; 0–2 &#124; Preserve releases, shared identities, architecture and roles &#124; Archive checksums, scoped DRF tests, and the existing permission matrix. Equipment and incidents use the original user and campus models. &#124; | Pending individual verification |
| CB08-0017 | L20 | &#124; 3–4 &#124; Category lookup, test details, doctor queues &#124; Category filter requests the existing catalog API. Doctors can filter work items by state, pending work and unresolved critical results. The order form supports review before submission, followed by persisted order and item states. Unsaved forms are transient. &#124; | Pending individual verification |
| CB08-0018 | L21 | &#124; 5–7 &#124; Chain of custody, cross-campus referral and work queues &#124; Collection, transfer, rejection and receipt have a scoped history endpoint. Added a two-campus regression that rejects receipt before transfer and denies a technician at the wrong campus. New work captures turnaround and assigned work is filterable. &#124; | Pending individual verification |
| CB08-0019 | L22 | &#124; 8–10 &#124; Unavailable results, QC and review &#124; An absent measurement requires a reason and excludes a simultaneous value. Review and release both enforce configured QC expiry. Quality incidents have a recorded correction and supervisor review. Equipment history starts with actions recorded by this release. Panels use individual ordered tests as result components, with a separate result and report lifecycle per test. &#124; | Pending individual verification |
| CB08-0020 | L23 | &#124; 11–13 &#124; Delayed acknowledgement, patient and PDF workflows &#124; Optional per-assay deadlines, outstanding-event queues, authenticated manual escalation and communication history. Patients can inspect released snapshots and download training PDFs. Receipt of external messages requires a real delivery integration. &#124; | Pending individual verification |
| CB08-0021 | L24 | &#124; 14–18 &#124; Integration, API contracts and responsive interface &#124; Campus transfer tests, cohort filtering, named action schemas, role-limited configuration, phone-size form and menu regressions. The existing appointment and pharmacy regression suite ran with the laboratory suite. &#124; | Pending individual verification |
| CB08-0022 | L25 | &#124; 19 &#124; External mappings &#124; Released-only local R4 collection includes Practitioner, Patient, Organization, ServiceRequest, Specimen, Observation and DiagnosticReport. Schema and reference checks cover synthetic data. A booked appointment alone does not establish a clinical Encounter. Identifier translation and live analyzer, point-of-care and reference-laboratory adapters need partner contracts. &#124; | Pending individual verification |
| CB08-0023 | L26 | &#124; 20–24 &#124; Upgrade, preservation, security and workload &#124; 1.0.1 and populated 1.1 upgrade rehearsals, immutable historical signed snapshots, authorization and concurrent request tests, local benchmark and authenticated browser workflow. Production load and independent security/compliance evaluation remain open. &#124; | Pending individual verification |
| CB08-0024 | L27 | &#124; 25–27 &#124; Builds, physical and professional acceptance &#124; Web build verified and Android source retained. Android SDK, device, print/scan hardware, accessibility acceptance and clinical approvals remain outstanding. &#124; | Pending individual verification |

## CB09 Liboratory 1.1/CareBridge-1.1-Test-Report(1).md

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB09-0001 | L1 | # CareBridge Hospital 1.1 Laboratory verification | Pending individual verification |
| CB09-0002 | L3 | Release candidate for further integration and local acceptance with synthetic records. Tests ran on a separate copy of the source checkpoint. The original checkpoint SHA-256 is `0cf859b07dc1416d504e1c18f3ac635be798d17a8b6d5b48abd37fa94d3ce86c`. | Pending individual verification |
| CB09-0003 | L5 | &#124; Check &#124; Actual result &#124; | Pending individual verification |
| CB09-0004 | L6 | &#124;---&#124;---&#124; | Pending individual verification |
| CB09-0005 | L7 | &#124; PostgreSQL 16.2 and Django &#124; 59 backend tests passed. This includes the shared hospital and pharmacy suite and laboratory permission, release, amendment, concurrency, QC, communication, PDF and mapping tests. &#124; | Pending individual verification |
| CB09-0006 | L8 | &#124; Database &#124; A fresh installation migrated. A populated 1.0.1 database upgraded with all 5,256 tested rows in 32 tables preserved by full-row digest. The synthetic laboratory catalog was seeded twice. Django system check, migration drift check and unapplied migration check passed. &#124; | Pending individual verification |
| CB09-0007 | L9 | &#124; API contract &#124; OpenAPI generation and validation completed with --fail-on-warn. The generated schema is attached inside the project. Action-specific body rules are implemented in laboratory/serializers.py. &#124; | Pending individual verification |
| CB09-0008 | L10 | &#124; Flutter 3.38.5 &#124; Analysis found no issues. All 26 Flutter tests passed. &#124; | Pending individual verification |
| CB09-0009 | L11 | &#124; Web release &#124; Built the release with local Web resources. version.json reports 1.1.0, build 6001. The compiler warned about the optional Cupertino icon font. &#124; | Pending individual verification |
| CB09-0010 | L12 | &#124; Chromium, 390 × 844 &#124; Passed. A doctor placed an order, a collector verified the patient, a technician received the specimen and entered and submitted the result, a reviewer approved and released it, and the patient downloaded the PDF through the compiled UI. The test also verified denial before release and denial to a different patient. Authentication and supplementary record checks used the session API. &#124; | Pending individual verification |
| CB09-0011 | L13 | &#124; Android &#124; ARM64 debug build attempted. Flutter reported no Android SDK. No APK, signature verification or device run. &#124; | Pending individual verification |
| CB09-0012 | L14 | &#124; Source recovery &#124; Original source ZIP retained. The delivery ZIP includes the full project, migrations, tests, documentation and compiled Web app. It contains no database backup or signing key. &#124; | Pending individual verification |
| CB09-0013 | L16 | ## Performance rehearsal | Pending individual verification |
| CB09-0014 | L18 | The optional PostgreSQL benchmark passed using 1,000 synthetic laboratory orders, 1,000 specimens and 201 catalog tests. Each operation below had 20 measured calls. Concurrent operations used four workers. Values are milliseconds on this single host. | Pending individual verification |
| CB09-0015 | L20 | &#124; Operation &#124; Median ms &#124; 95th percentile ms &#124; SQL calls per request &#124; | Pending individual verification |
| CB09-0016 | L21 | &#124;---&#124;---:&#124;---:&#124;---:&#124; | Pending individual verification |
| CB09-0017 | L22 | &#124; catalog search &#124; 4.76 &#124; 6.00 &#124; 2 &#124; | Pending individual verification |
| CB09-0018 | L23 | &#124; accession lookup &#124; 9.45 &#124; 10.43 &#124; 5 &#124; | Pending individual verification |
| CB09-0019 | L24 | &#124; worklist page 2 &#124; 14.68 &#124; 16.47 &#124; 5 &#124; | Pending individual verification |
| CB09-0020 | L25 | &#124; order creation &#124; 14.59 &#124; 15.73 &#124; 16 &#124; | Pending individual verification |
| CB09-0021 | L26 | &#124; result submission &#124; 14.55 &#124; 17.84 &#124; 16 &#124; | Pending individual verification |
| CB09-0022 | L27 | &#124; report approval and snapshot &#124; 16.30 &#124; 17.48 &#124; 22 &#124; | Pending individual verification |
| CB09-0023 | L28 | &#124; released PDF download &#124; 12.88 &#124; 25.04 &#124; 6 &#124; | Pending individual verification |
| CB09-0024 | L29 | &#124; concurrent create &#124; 38.41 &#124; 54.92 &#124; Unmeasured &#124; | Pending individual verification |
| CB09-0025 | L30 | &#124; concurrent submit &#124; 35.29 &#124; 40.77 &#124; Unmeasured &#124; | Pending individual verification |
| CB09-0026 | L32 | ## Reproduction | Pending individual verification |
| CB09-0027 | L34 | Install backend/requirements-test.txt in a disposable environment. Set the database and application secret using .env.example. From backend/, run python manage.py migrate, python manage.py createcachetable, python manage.py check and pytest -q. Run pytest -q -s tests/benchmark_laboratory.py separately for the synthetic benchmark. For the browser workflow, first build frontend/build/web, install Python Playwright and Chromium, then run pytest -q tests/browser_laboratory.py. CHROMIUM_EXECUTABLE may identify an installed Chromium binary. | Pending individual verification |
| CB09-0028 | L36 | From frontend/, run flutter pub get, flutter analyze, flutter test and flutter build web --release --no-web-resources-cdn. Rehearse staff MFA, Android storage, print/scan hardware, external integration, accessibility and clinical policies before use outside a synthetic evaluation. See the phase checklist and limitations in the project. | Pending individual verification |
| CB09-0029 | L38 | ## Build 6001 supplementary results | Pending individual verification |
| CB09-0030 | L40 | The new phone-layout test detected horizontal overflow in the work queue selector at 390 pixels. After allowing the menu to use the available width, all 26 tests passed and analysis found no issues. The generated OpenAPI description passed validation with warnings treated as failures. The release Web version.json identifies 1.1.0+6001. Android build tooling reported no Android SDK. See MIGRATION_VERIFICATION.md for both populated migration checks. The R4 JSON Schema check covered the synthetic collection plus eight resource instances. These are local software checks. They provide no clinical or production approval. | Pending individual verification |

## CB10 Liboratory 1.1/Pasted text(9).txt

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB10-0001 | L2 | # MASTER CODEX PROMPT | Pending individual verification |
| CB10-0002 | L3 | # CAREBRIDGE HOSPITAL 1.1 | Pending individual verification |
| CB10-0003 | L4 | ## COMPLETE ENTERPRISE LABORATORY INFORMATION SYSTEM AND HOSPITAL INTEGRATION UPGRADE | Pending individual verification |
| CB10-0004 | L8 | # 1. YOUR PROFESSIONAL ROLE | Pending individual verification |
| CB10-0005 | L10 | Act as a team of highly experienced healthcare software professionals, including: | Pending individual verification |
| CB10-0006 | L12 | - Principal Healthcare Software Architect | Pending individual verification |
| CB10-0007 | L13 | - Senior Flutter and Dart Engineer | Pending individual verification |
| CB10-0008 | L14 | - Senior Django REST Framework Engineer | Pending individual verification |
| CB10-0009 | L15 | - PostgreSQL Database Architect | Pending individual verification |
| CB10-0010 | L16 | - Laboratory Information Systems (LIS) Architect | Pending individual verification |
| CB10-0011 | L17 | - Clinical Laboratory Workflow Specialist | Pending individual verification |
| CB10-0012 | L18 | - Healthcare Data Interoperability Engineer | Pending individual verification |
| CB10-0013 | L19 | - Healthcare Cybersecurity Specialist | Pending individual verification |
| CB10-0014 | L20 | - UI/UX and Accessibility Designer | Pending individual verification |
| CB10-0015 | L21 | - QA Automation Engineer | Pending individual verification |
| CB10-0016 | L22 | - Performance and Reliability Engineer | Pending individual verification |
| CB10-0017 | L23 | - DevOps and Release Engineer | Pending individual verification |
| CB10-0018 | L25 | Your mission is to transform my existing CareBridge Hospital 1.0.1 application into **CareBridge Hospital 1.1**, adding a professional, integrated Laboratory Information System while preserving all previously implemented hospital and pharmacy functionality. | Pending individual verification |
| CB10-0019 | L27 | The goal is an advanced hospital management platform inspired by the quality, usability, integration, reliability, and security practices of leading international hospital systems. | Pending individual verification |
| CB10-0020 | L29 | Do not copy any hospital's proprietary source code, branding, or visual design. | Pending individual verification |
| CB10-0021 | L31 | Build an original implementation. | Pending individual verification |
| CB10-0022 | L33 | # 2. CRITICAL VERSION REQUIREMENT | Pending individual verification |
| CB10-0023 | L35 | **THE NEW PROJECT MUST BE NAMED CAREBRIDGE HOSPITAL 1.1.** | Pending individual verification |
| CB10-0024 | L37 | This is mandatory. | Pending individual verification |
| CB10-0025 | L39 | The existing version is: | Pending individual verification |
| CB10-0026 | L41 | CareBridge Hospital 1.0.1 | Pending individual verification |
| CB10-0027 | L43 | The new development version is: | Pending individual verification |
| CB10-0028 | L45 | **CareBridge Hospital 1.1** | Pending individual verification |
| CB10-0029 | L47 | Use CareBridge 1.1 consistently in: | Pending individual verification |
| CB10-0030 | L49 | - Project documentation | Pending individual verification |
| CB10-0031 | L50 | - Application about screen | Pending individual verification |
| CB10-0032 | L51 | - New release notes | Pending individual verification |
| CB10-0033 | L52 | - Downloadable package names | Pending individual verification |
| CB10-0034 | L53 | - Release verification documents | Pending individual verification |
| CB10-0035 | L54 | - Android application version information | Pending individual verification |
| CB10-0036 | L55 | - Web application version information | Pending individual verification |
| CB10-0037 | L56 | - Development roadmap | Pending individual verification |
| CB10-0038 | L58 | Use a valid semantic version such as `1.1.0` in package metadata where necessary. | Pending individual verification |
| CB10-0039 | L60 | For Flutter, use a suitable version such as `1.1.0+3`, provided its actual Android version code is greater than the previous packaged version code 2002. Verify Android's version-code calculation before finalizing. | Pending individual verification |
| CB10-0040 | L62 | Do not accidentally label the new release 1.0.1, 1.01, or 1.0. | Pending individual verification |
| CB10-0041 | L64 | Keep old version numbers only in historical release documents, preserved backups, and migration history. | Pending individual verification |
| CB10-0042 | L66 | # 3. DEVELOPMENT ENVIRONMENT | Pending individual verification |
| CB10-0043 | L68 | I am developing this project entirely through **Codex in my browser**. | Pending individual verification |
| CB10-0044 | L70 | Do not ask me to: | Pending individual verification |
| CB10-0045 | L72 | - Open VS Code | Pending individual verification |
| CB10-0046 | L73 | - Connect GitHub | Pending individual verification |
| CB10-0047 | L74 | - Run PowerShell | Pending individual verification |
| CB10-0048 | L75 | - Connect my personal computer | Pending individual verification |
| CB10-0049 | L76 | - Install the Android APK today | Pending individual verification |
| CB10-0050 | L77 | - Perform physical-phone testing now | Pending individual verification |
| CB10-0051 | L79 | Use the tools available in the current Codex workspace. | Pending individual verification |
| CB10-0052 | L81 | Inspect the source project provided to you. | Pending individual verification |
| CB10-0053 | L83 | If a ZIP file is present, extract it into a safe working directory without modifying the original archive. | Pending individual verification |
| CB10-0054 | L85 | If files are missing, identify them accurately and avoid inventing their contents. | Pending individual verification |
| CB10-0055 | L87 | Perform all feasible coding, database migrations, integration, automated testing, browser testing, builds, and packaging within the Codex cloud environment. | Pending individual verification |
| CB10-0056 | L89 | I will perform local Windows and physical Android verification later. | Pending individual verification |
| CB10-0057 | L91 | Do not present unperformed physical-device testing as completed. | Pending individual verification |
| CB10-0058 | L93 | # 4. PRESERVE CAREBRIDGE 1.0.1 | Pending individual verification |
| CB10-0059 | L95 | Before changing any code: | Pending individual verification |
| CB10-0060 | L97 | 1. Identify the existing CareBridge 1.0.1 project. | Pending individual verification |
| CB10-0061 | L98 | 2. Verify archive integrity. | Pending individual verification |
| CB10-0062 | L99 | 3. Record its original checksum. | Pending individual verification |
| CB10-0063 | L100 | 4. Preserve a complete, unchanged backup. | Pending individual verification |
| CB10-0064 | L101 | 5. Create a separate CareBridge 1.1 working directory. | Pending individual verification |
| CB10-0065 | L102 | 6. Perform all new development in that working directory. | Pending individual verification |
| CB10-0066 | L103 | 7. Preserve existing migration history. | Pending individual verification |
| CB10-0067 | L104 | 8. Preserve current hospital and pharmacy source files. | Pending individual verification |
| CB10-0068 | L105 | 9. Preserve working API contracts wherever possible. | Pending individual verification |
| CB10-0069 | L106 | 10. Preserve demonstration-data generation. | Pending individual verification |
| CB10-0070 | L107 | 11. Preserve authentication and authorization behavior. | Pending individual verification |
| CB10-0071 | L108 | 12. Preserve the existing Flutter Web and Android architecture. | Pending individual verification |
| CB10-0072 | L110 | Do not create a completely separate laboratory application. | Pending individual verification |
| CB10-0073 | L112 | The new laboratory is a module inside the same CareBridge hospital platform. | Pending individual verification |
| CB10-0074 | L114 | The required result is: | Pending individual verification |
| CB10-0075 | L116 | CareBridge 1.1 = All existing CareBridge 1.0.1 functionality + New integrated Laboratory Information System + Verified improvements. | Pending individual verification |
| CB10-0076 | L118 | Do not delete, reset, or overwrite the preserved CareBridge 1.0.1 release. | Pending individual verification |
| CB10-0077 | L120 | # 5. EXISTING CAREBRIDGE FEATURES | Pending individual verification |
| CB10-0078 | L122 | The previous release includes: | Pending individual verification |
| CB10-0079 | L124 | - Flutter Web frontend | Pending individual verification |
| CB10-0080 | L125 | - Flutter Android platform | Pending individual verification |
| CB10-0081 | L126 | - Django REST Framework backend | Pending individual verification |
| CB10-0082 | L127 | - PostgreSQL database | Pending individual verification |
| CB10-0083 | L128 | - 100 fictional medical departments | Pending individual verification |
| CB10-0084 | L129 | - 624 fictional doctors | Pending individual verification |
| CB10-0085 | L130 | - Three hospital campuses | Pending individual verification |
| CB10-0086 | L131 | - Patient accounts | Pending individual verification |
| CB10-0087 | L132 | - Doctor directory | Pending individual verification |
| CB10-0088 | L133 | - Appointment booking and rescheduling | Pending individual verification |
| CB10-0089 | L134 | - Receptionist workflows | Pending individual verification |
| CB10-0090 | L135 | - Staff dashboards | Pending individual verification |
| CB10-0091 | L136 | - Role-based permissions | Pending individual verification |
| CB10-0092 | L137 | - Campus-level access restrictions | Pending individual verification |
| CB10-0093 | L138 | - Secure session management | Pending individual verification |
| CB10-0094 | L139 | - Pharmacy inventory | Pending individual verification |
| CB10-0095 | L140 | - Prescriptions and pharmacist review | Pending individual verification |
| CB10-0096 | L141 | - Partial dispensing | Pending individual verification |
| CB10-0097 | L142 | - Medicine batch management | Pending individual verification |
| CB10-0098 | L143 | - Quarantine and recalls | Pending individual verification |
| CB10-0099 | L144 | - Supplier procurement | Pending individual verification |
| CB10-0100 | L145 | - Inventory transfers | Pending individual verification |
| CB10-0101 | L146 | - Pharmacy reports | Pending individual verification |
| CB10-0102 | L147 | - Compiled Flutter Web release | Pending individual verification |
| CB10-0103 | L148 | - Android debug build configuration | Pending individual verification |
| CB10-0104 | L150 | The previous project reported: | Pending individual verification |
| CB10-0105 | L152 | - 39 Django/PostgreSQL tests passing | Pending individual verification |
| CB10-0106 | L153 | - 21 Flutter tests passing | Pending individual verification |
| CB10-0107 | L154 | - Successful web build | Pending individual verification |
| CB10-0108 | L155 | - Successful Android debug build | Pending individual verification |
| CB10-0109 | L157 | These are historical reports, not proof that the current workspace passes. | Pending individual verification |
| CB10-0110 | L159 | Inspect and reproduce the baseline where possible. | Pending individual verification |
| CB10-0111 | L161 | Do not reduce existing functionality or ignore regression failures. | Pending individual verification |
| CB10-0112 | L163 | # 6. MANDATORY TECHNOLOGY STACK | Pending individual verification |
| CB10-0113 | L165 | Keep the existing technologies. | Pending individual verification |
| CB10-0114 | L167 | ## Frontend | Pending individual verification |
| CB10-0115 | L169 | - Flutter Web | Pending individual verification |
| CB10-0116 | L170 | - Dart | Pending individual verification |
| CB10-0117 | L171 | - Riverpod | Pending individual verification |
| CB10-0118 | L172 | - GoRouter | Pending individual verification |
| CB10-0119 | L173 | - Dio | Pending individual verification |
| CB10-0120 | L174 | - Flutter Material 3 | Pending individual verification |
| CB10-0121 | L175 | - Existing CareBridge custom design system | Pending individual verification |
| CB10-0122 | L177 | ## Backend | Pending individual verification |
| CB10-0123 | L179 | - Python | Pending individual verification |
| CB10-0124 | L180 | - Django | Pending individual verification |
| CB10-0125 | L181 | - Django REST Framework | Pending individual verification |
| CB10-0126 | L182 | - Django ORM | Pending individual verification |
| CB10-0127 | L183 | - PostgreSQL | Pending individual verification |
| CB10-0128 | L184 | - Existing authentication and permission architecture | Pending individual verification |
| CB10-0129 | L186 | ## Testing | Pending individual verification |
| CB10-0130 | L188 | - Pytest | Pending individual verification |
| CB10-0131 | L189 | - Pytest-Django | Pending individual verification |
| CB10-0132 | L190 | - Flutter unit tests | Pending individual verification |
| CB10-0133 | L191 | - Flutter widget tests | Pending individual verification |
| CB10-0134 | L192 | - Flutter integration tests | Pending individual verification |
| CB10-0135 | L193 | - PostgreSQL transaction tests | Pending individual verification |
| CB10-0136 | L194 | - Browser-based testing where available | Pending individual verification |
| CB10-0137 | L196 | ## Future mobile compatibility | Pending individual verification |
| CB10-0138 | L198 | Continue supporting the existing Android application using the same Flutter codebase. | Pending individual verification |
| CB10-0139 | L200 | Do not introduce React, Next.js, Vue, Angular, Laravel, or a replacement backend. | Pending individual verification |
| CB10-0140 | L202 | Do not introduce a second database system without justified requirements. | Pending individual verification |
| CB10-0141 | L204 | Keep dependencies minimal, maintained, and compatible. | Pending individual verification |
| CB10-0142 | L208 | # PHASE 0 — DEEP SOURCE AUDIT | Pending individual verification |
| CB10-0143 | L210 | Start by examining the complete CareBridge project. | Pending individual verification |
| CB10-0144 | L212 | Inspect: | Pending individual verification |
| CB10-0145 | L214 | - Existing Django models | Pending individual verification |
| CB10-0146 | L215 | - Database migrations | Pending individual verification |
| CB10-0147 | L216 | - Existing APIs | Pending individual verification |
| CB10-0148 | L217 | - Role permissions | Pending individual verification |
| CB10-0149 | L218 | - Campus restrictions | Pending individual verification |
| CB10-0150 | L219 | - Session authentication | Pending individual verification |
| CB10-0151 | L220 | - Flutter navigation | Pending individual verification |
| CB10-0152 | L221 | - State management | Pending individual verification |
| CB10-0153 | L222 | - Android networking | Pending individual verification |
| CB10-0154 | L223 | - Hospital dashboards | Pending individual verification |
| CB10-0155 | L224 | - Doctor profiles | Pending individual verification |
| CB10-0156 | L225 | - Appointments | Pending individual verification |
| CB10-0157 | L226 | - Pharmacy inventory | Pending individual verification |
| CB10-0158 | L227 | - Prescription workflows | Pending individual verification |
| CB10-0159 | L228 | - Test suites | Pending individual verification |
| CB10-0160 | L229 | - Deployment configuration | Pending individual verification |
| CB10-0161 | L230 | - Current documentation | Pending individual verification |
| CB10-0162 | L232 | Identify how the new laboratory module should integrate with the existing system. | Pending individual verification |
| CB10-0163 | L234 | Do not duplicate patient, doctor, campus, or user models. | Pending individual verification |
| CB10-0164 | L236 | Create: | Pending individual verification |
| CB10-0165 | L238 | `docs/CAREBRIDGE_1_1_AUDIT.md` | Pending individual verification |
| CB10-0166 | L240 | `docs/CAREBRIDGE_1_1_ROADMAP.md` | Pending individual verification |
| CB10-0167 | L242 | `docs/CAREBRIDGE_1_1_TASKS.md` | Pending individual verification |
| CB10-0168 | L244 | `docs/LABORATORY_ARCHITECTURE.md` | Pending individual verification |
| CB10-0169 | L246 | `docs/LABORATORY_PERMISSION_MATRIX.md` | Pending individual verification |
| CB10-0170 | L248 | Provide an evidence-based implementation roadmap with dependencies and test requirements. | Pending individual verification |
| CB10-0171 | L250 | Then proceed to implementation. | Pending individual verification |
| CB10-0172 | L252 | Do not stop after the audit. | Pending individual verification |
| CB10-0173 | L256 | # PHASE 1 — LABORATORY ARCHITECTURE | Pending individual verification |
| CB10-0174 | L258 | Create a modular **Laboratory Information System (LIS)** inside the existing Django project. | Pending individual verification |
| CB10-0175 | L260 | Use the current backend architecture as the foundation. | Pending individual verification |
| CB10-0176 | L262 | Consider a dedicated Django application such as: | Pending individual verification |
| CB10-0177 | L264 | `backend/laboratory/` | Pending individual verification |
| CB10-0178 | L266 | Suggested organization: | Pending individual verification |
| CB10-0179 | L268 | - models/ | Pending individual verification |
| CB10-0180 | L269 | - serializers/ | Pending individual verification |
| CB10-0181 | L270 | - views/ | Pending individual verification |
| CB10-0182 | L271 | - services/ | Pending individual verification |
| CB10-0183 | L272 | - permissions/ | Pending individual verification |
| CB10-0184 | L273 | - selectors/ | Pending individual verification |
| CB10-0185 | L274 | - urls.py | Pending individual verification |
| CB10-0186 | L275 | - admin.py | Pending individual verification |
| CB10-0187 | L276 | - migrations/ | Pending individual verification |
| CB10-0188 | L277 | - tests/ | Pending individual verification |
| CB10-0189 | L279 | Adapt this layout to the existing project conventions rather than forcing unnecessary refactoring. | Pending individual verification |
| CB10-0190 | L281 | The laboratory must integrate with existing: | Pending individual verification |
| CB10-0191 | L283 | - Patients | Pending individual verification |
| CB10-0192 | L284 | - Physicians | Pending individual verification |
| CB10-0193 | L285 | - Hospital departments | Pending individual verification |
| CB10-0194 | L286 | - Hospital campuses | Pending individual verification |
| CB10-0195 | L287 | - Staff identities | Pending individual verification |
| CB10-0196 | L288 | - Appointments | Pending individual verification |
| CB10-0197 | L289 | - Authentication | Pending individual verification |
| CB10-0198 | L290 | - Notifications | Pending individual verification |
| CB10-0199 | L291 | - Audit events | Pending individual verification |
| CB10-0200 | L293 | Design for realistic hospital operations while limiting initial testing to synthetic data. | Pending individual verification |
| CB10-0201 | L295 | ## Core laboratory data models | Pending individual verification |
| CB10-0202 | L297 | Create appropriate models for: | Pending individual verification |
| CB10-0203 | L299 | 1. LaboratoryDepartment | Pending individual verification |
| CB10-0204 | L300 | 2. LaboratoryLocation | Pending individual verification |
| CB10-0205 | L301 | 3. LaboratoryTestCategory | Pending individual verification |
| CB10-0206 | L302 | 4. LaboratoryTest | Pending individual verification |
| CB10-0207 | L303 | 5. LaboratoryTestPanel | Pending individual verification |
| CB10-0208 | L304 | 6. LaboratoryOrder | Pending individual verification |
| CB10-0209 | L305 | 7. LaboratoryOrderItem | Pending individual verification |
| CB10-0210 | L306 | 8. LaboratorySpecimen | Pending individual verification |
| CB10-0211 | L307 | 9. SpecimenCollection | Pending individual verification |
| CB10-0212 | L308 | 10. SpecimenTransfer | Pending individual verification |
| CB10-0213 | L309 | 11. SpecimenRejection | Pending individual verification |
| CB10-0214 | L310 | 12. LaboratoryWorkItem | Pending individual verification |
| CB10-0215 | L311 | 13. LaboratoryResult | Pending individual verification |
| CB10-0216 | L312 | 14. LaboratoryResultComponent | Pending individual verification |
| CB10-0217 | L313 | 15. LaboratoryResultReview | Pending individual verification |
| CB10-0218 | L314 | 16. LaboratoryReport | Pending individual verification |
| CB10-0219 | L315 | 17. LaboratoryReportRevision | Pending individual verification |
| CB10-0220 | L316 | 18. LaboratoryQualityControl | Pending individual verification |
| CB10-0221 | L317 | 19. LaboratoryEquipment | Pending individual verification |
| CB10-0222 | L318 | 20. LaboratoryNotification | Pending individual verification |
| CB10-0223 | L319 | 21. LaboratoryCriticalResultEvent | Pending individual verification |
| CB10-0224 | L320 | 22. LaboratoryAuditEvent | Pending individual verification |
| CB10-0225 | L322 | Use existing user, patient, staff, doctor and campus models wherever possible. | Pending individual verification |
| CB10-0226 | L324 | Do not create duplicated patient identities. | Pending individual verification |
| CB10-0227 | L326 | Add useful fields including: | Pending individual verification |
| CB10-0228 | L328 | - Unique identifiers | Pending individual verification |
| CB10-0229 | L329 | - Status | Pending individual verification |
| CB10-0230 | L330 | - Campus | Pending individual verification |
| CB10-0231 | L331 | - Associated department | Pending individual verification |
| CB10-0232 | L332 | - Authorized staff | Pending individual verification |
| CB10-0233 | L333 | - Created timestamp | Pending individual verification |
| CB10-0234 | L334 | - Updated timestamp | Pending individual verification |
| CB10-0235 | L335 | - Relevant clinical timestamps | Pending individual verification |
| CB10-0236 | L336 | - Version | Pending individual verification |
| CB10-0237 | L337 | - Audit reference | Pending individual verification |
| CB10-0238 | L339 | Design indexes, constraints, foreign keys and uniqueness rules carefully. | Pending individual verification |
| CB10-0239 | L341 | Create a database entity-relationship diagram. | Pending individual verification |
| CB10-0240 | L345 | # PHASE 2 — LABORATORY ROLES AND PERMISSIONS | Pending individual verification |
| CB10-0241 | L347 | Create appropriate laboratory permissions. | Pending individual verification |
| CB10-0242 | L349 | Potential laboratory roles: | Pending individual verification |
| CB10-0243 | L351 | ## Laboratory Technician | Pending individual verification |
| CB10-0244 | L353 | - View assigned laboratory work | Pending individual verification |
| CB10-0245 | L354 | - Record specimen receipt | Pending individual verification |
| CB10-0246 | L355 | - Enter authorized test results | Pending individual verification |
| CB10-0247 | L356 | - View relevant quality-control information | Pending individual verification |
| CB10-0248 | L357 | - Cannot approve their own results where independent review is required | Pending individual verification |
| CB10-0249 | L358 | - Cannot access unrelated campus records | Pending individual verification |
| CB10-0250 | L360 | ## Phlebotomist / Sample Collector | Pending individual verification |
| CB10-0251 | L362 | - View authorized specimen collection orders | Pending individual verification |
| CB10-0252 | L363 | - Verify patient identity | Pending individual verification |
| CB10-0253 | L364 | - Record sample collection | Pending individual verification |
| CB10-0254 | L365 | - Print or display specimen labels | Pending individual verification |
| CB10-0255 | L366 | - Record collection exceptions | Pending individual verification |
| CB10-0256 | L367 | - Cannot approve final reports | Pending individual verification |
| CB10-0257 | L369 | ## Laboratory Supervisor | Pending individual verification |
| CB10-0258 | L371 | - Manage authorized work queues | Pending individual verification |
| CB10-0259 | L372 | - Review operational status | Pending individual verification |
| CB10-0260 | L373 | - Review specimen discrepancies | Pending individual verification |
| CB10-0261 | L374 | - Manage staff assignments within scope | Pending individual verification |
| CB10-0262 | L375 | - Monitor quality-control records | Pending individual verification |
| CB10-0263 | L377 | ## Laboratory Reviewer / Pathologist | Pending individual verification |
| CB10-0264 | L379 | - Review laboratory results within their qualifications and permissions | Pending individual verification |
| CB10-0265 | L380 | - Request corrections | Pending individual verification |
| CB10-0266 | L381 | - Approve reports | Pending individual verification |
| CB10-0267 | L382 | - Sign off verified results | Pending individual verification |
| CB10-0268 | L383 | - Handle amended reports | Pending individual verification |
| CB10-0269 | L385 | ## Doctor | Pending individual verification |
| CB10-0270 | L387 | - Create laboratory orders for authorized patients | Pending individual verification |
| CB10-0271 | L388 | - Review authorized laboratory results | Pending individual verification |
| CB10-0272 | L389 | - Track ordered tests | Pending individual verification |
| CB10-0273 | L390 | - Receive critical-result notifications | Pending individual verification |
| CB10-0274 | L391 | - Acknowledge critical results according to hospital policy | Pending individual verification |
| CB10-0275 | L393 | ## Patient | Pending individual verification |
| CB10-0276 | L395 | - View their own laboratory orders where permitted | Pending individual verification |
| CB10-0277 | L396 | - View only laboratory reports officially released for patient access | Pending individual verification |
| CB10-0278 | L397 | - Download authorized reports | Pending individual verification |
| CB10-0279 | L398 | - Never see another patient's records | Pending individual verification |
| CB10-0280 | L400 | ## Hospital Administrator | Pending individual verification |
| CB10-0281 | L402 | - Manage laboratory organization and administrative settings | Pending individual verification |
| CB10-0282 | L403 | - View permitted aggregate reports | Pending individual verification |
| CB10-0283 | L404 | - Does not automatically receive access to sensitive clinical results | Pending individual verification |
| CB10-0284 | L406 | ## System Administrator | Pending individual verification |
| CB10-0285 | L408 | - Manage system configuration without unrestricted clinical access by default | Pending individual verification |
| CB10-0286 | L410 | Create explicit Django permissions and object-level access rules. | Pending individual verification |
| CB10-0287 | L412 | Enforce access restrictions on the backend. | Pending individual verification |
| CB10-0288 | L414 | Add tests for unauthorized record access and cross-campus isolation. | Pending individual verification |
| CB10-0289 | L418 | # PHASE 3 — LABORATORY TEST CATALOG | Pending individual verification |
| CB10-0290 | L420 | Create an organized, searchable laboratory test catalog. | Pending individual verification |
| CB10-0291 | L422 | Support broad categories such as: | Pending individual verification |
| CB10-0292 | L424 | - Hematology | Pending individual verification |
| CB10-0293 | L425 | - Clinical Chemistry | Pending individual verification |
| CB10-0294 | L426 | - Microbiology | Pending individual verification |
| CB10-0295 | L427 | - Immunology | Pending individual verification |
| CB10-0296 | L428 | - Serology | Pending individual verification |
| CB10-0297 | L429 | - Urinalysis | Pending individual verification |
| CB10-0298 | L430 | - Clinical Pathology | Pending individual verification |
| CB10-0299 | L431 | - Molecular Diagnostics | Pending individual verification |
| CB10-0300 | L432 | - Endocrine Testing | Pending individual verification |
| CB10-0301 | L433 | - Coagulation Studies | Pending individual verification |
| CB10-0302 | L434 | - Histopathology | Pending individual verification |
| CB10-0303 | L436 | Create only demonstration catalog items unless verified clinical reference data are available. | Pending individual verification |
| CB10-0304 | L438 | Each test should support: | Pending individual verification |
| CB10-0305 | L440 | - Test code | Pending individual verification |
| CB10-0306 | L441 | - Test name | Pending individual verification |
| CB10-0307 | L442 | - Category | Pending individual verification |
| CB10-0308 | L443 | - Description | Pending individual verification |
| CB10-0309 | L444 | - Specimen type | Pending individual verification |
| CB10-0310 | L445 | - Collection requirements | Pending individual verification |
| CB10-0311 | L446 | - Measurement unit when applicable | Pending individual verification |
| CB10-0312 | L447 | - Optional reference interval | Pending individual verification |
| CB10-0313 | L448 | - Method/version reference | Pending individual verification |
| CB10-0314 | L449 | - Testing department | Pending individual verification |
| CB10-0315 | L450 | - Performing campus | Pending individual verification |
| CB10-0316 | L451 | - Estimated turnaround-time configuration | Pending individual verification |
| CB10-0317 | L452 | - Active/inactive status | Pending individual verification |
| CB10-0318 | L454 | Support individual tests and panels. | Pending individual verification |
| CB10-0319 | L456 | Allow administrator-managed catalog updates with audit records. | Pending individual verification |
| CB10-0320 | L458 | Do not fabricate medical reference intervals and present them as validated clinical standards. | Pending individual verification |
| CB10-0321 | L460 | If test-specific ranges are not approved, use clearly labeled fictional examples or leave them unset. | Pending individual verification |
| CB10-0322 | L462 | ## Flutter test catalog interface | Pending individual verification |
| CB10-0323 | L464 | Build: | Pending individual verification |
| CB10-0324 | L466 | - Searchable test directory | Pending individual verification |
| CB10-0325 | L467 | - Categories | Pending individual verification |
| CB10-0326 | L468 | - Campus filters | Pending individual verification |
| CB10-0327 | L469 | - Individual test details | Pending individual verification |
| CB10-0328 | L470 | - Panel details | Pending individual verification |
| CB10-0329 | L471 | - Availability indicators | Pending individual verification |
| CB10-0330 | L472 | - Clear empty and loading states | Pending individual verification |
| CB10-0331 | L474 | Reuse existing CareBridge components and design tokens. | Pending individual verification |
| CB10-0332 | L478 | # PHASE 4 — DOCTOR LABORATORY TEST ORDERS | Pending individual verification |
| CB10-0333 | L480 | Integrate laboratory ordering into the existing doctor dashboard. | Pending individual verification |
| CB10-0334 | L482 | Authorized doctors must be able to: | Pending individual verification |
| CB10-0335 | L484 | 1. Open an authorized patient record or linked visit. | Pending individual verification |
| CB10-0336 | L485 | 2. Select a laboratory test or panel. | Pending individual verification |
| CB10-0337 | L486 | 3. Choose the appropriate laboratory location. | Pending individual verification |
| CB10-0338 | L487 | 4. Review the requested tests. | Pending individual verification |
| CB10-0339 | L488 | 5. Enter required ordering information. | Pending individual verification |
| CB10-0340 | L489 | 6. Submit the laboratory order. | Pending individual verification |
| CB10-0341 | L490 | 7. View its status. | Pending individual verification |
| CB10-0342 | L491 | 8. View permitted results. | Pending individual verification |
| CB10-0343 | L492 | 9. Request cancellation where policy allows. | Pending individual verification |
| CB10-0344 | L494 | Create an appropriate lifecycle such as: | Pending individual verification |
| CB10-0345 | L496 | - Draft | Pending individual verification |
| CB10-0346 | L497 | - Submitted | Pending individual verification |
| CB10-0347 | L498 | - Accepted | Pending individual verification |
| CB10-0348 | L499 | - In Progress | Pending individual verification |
| CB10-0349 | L500 | - Completed | Pending individual verification |
| CB10-0350 | L501 | - Cancelled | Pending individual verification |
| CB10-0351 | L503 | Use order-level and order-item-level states. | Pending individual verification |
| CB10-0352 | L505 | Enforce allowed transitions. | Pending individual verification |
| CB10-0353 | L507 | Do not allow unauthorized staff to create orders in another physician's name. | Pending individual verification |
| CB10-0354 | L509 | Prevent accidental duplicate submissions using idempotency keys. | Pending individual verification |
| CB10-0355 | L511 | Handle retry-after-timeout and lost-acknowledgement scenarios. | Pending individual verification |
| CB10-0356 | L513 | All orders must be backed by PostgreSQL. | Pending individual verification |
| CB10-0357 | L515 | ### Doctor dashboard updates | Pending individual verification |
| CB10-0358 | L517 | Add: | Pending individual verification |
| CB10-0359 | L519 | - Laboratory Orders | Pending individual verification |
| CB10-0360 | L520 | - New Lab Order | Pending individual verification |
| CB10-0361 | L521 | - Pending Tests | Pending individual verification |
| CB10-0362 | L522 | - Results Awaiting Review | Pending individual verification |
| CB10-0363 | L523 | - Completed Reports | Pending individual verification |
| CB10-0364 | L524 | - Critical Results Requiring Acknowledgement | Pending individual verification |
| CB10-0365 | L526 | Preserve all existing doctor dashboard features. | Pending individual verification |
| CB10-0366 | L530 | # PHASE 5 — SPECIMEN COLLECTION AND IDENTIFICATION | Pending individual verification |
| CB10-0367 | L532 | Build a complete sample-collection workflow. | Pending individual verification |
| CB10-0368 | L534 | ## Specimen management | Pending individual verification |
| CB10-0369 | L536 | Support: | Pending individual verification |
| CB10-0370 | L538 | - Specimen accession number | Pending individual verification |
| CB10-0371 | L539 | - Barcode-readable identifier | Pending individual verification |
| CB10-0372 | L540 | - Patient association | Pending individual verification |
| CB10-0373 | L541 | - Laboratory order reference | Pending individual verification |
| CB10-0374 | L542 | - Required specimen type | Pending individual verification |
| CB10-0375 | L543 | - Collection status | Pending individual verification |
| CB10-0376 | L544 | - Collector identity | Pending individual verification |
| CB10-0377 | L545 | - Collection location | Pending individual verification |
| CB10-0378 | L546 | - Collection timestamp | Pending individual verification |
| CB10-0379 | L547 | - Collection notes | Pending individual verification |
| CB10-0380 | L548 | - Rejection reasons | Pending individual verification |
| CB10-0381 | L549 | - Transport status | Pending individual verification |
| CB10-0382 | L550 | - Receiving location | Pending individual verification |
| CB10-0383 | L551 | - Receiving technician | Pending individual verification |
| CB10-0384 | L552 | - Receipt timestamp | Pending individual verification |
| CB10-0385 | L554 | Create unique, collision-resistant accession identifiers. | Pending individual verification |
| CB10-0386 | L556 | Avoid putting patient names or other sensitive information in URLs or barcode payloads unnecessarily. | Pending individual verification |
| CB10-0387 | L558 | ## Collection workflow | Pending individual verification |
| CB10-0388 | L560 | 1. Verify patient identity. | Pending individual verification |
| CB10-0389 | L561 | 2. Verify the requested laboratory tests. | Pending individual verification |
| CB10-0390 | L562 | 3. Confirm specimen requirements. | Pending individual verification |
| CB10-0391 | L563 | 4. Generate accession and sample identifier. | Pending individual verification |
| CB10-0392 | L564 | 5. Record collection. | Pending individual verification |
| CB10-0393 | L565 | 6. Associate the sample with the correct order. | Pending individual verification |
| CB10-0394 | L566 | 7. Label the specimen. | Pending individual verification |
| CB10-0395 | L567 | 8. Record transport. | Pending individual verification |
| CB10-0396 | L568 | 9. Record laboratory receipt. | Pending individual verification |
| CB10-0397 | L570 | Use the correct workflow for tests that do not require a physical specimen. | Pending individual verification |
| CB10-0398 | L572 | ## Specimen rejection | Pending individual verification |
| CB10-0399 | L574 | Support structured rejection reasons such as: | Pending individual verification |
| CB10-0400 | L576 | - Insufficient volume | Pending individual verification |
| CB10-0401 | L577 | - Incorrect container | Pending individual verification |
| CB10-0402 | L578 | - Specimen damage | Pending individual verification |
| CB10-0403 | L579 | - Identification mismatch | Pending individual verification |
| CB10-0404 | L580 | - Collection requirements not met | Pending individual verification |
| CB10-0405 | L581 | - Other documented reason | Pending individual verification |
| CB10-0406 | L583 | Rejection reasons must be configurable and clinically approved. | Pending individual verification |
| CB10-0407 | L585 | Do not automatically mark a rejected sample as tested. | Pending individual verification |
| CB10-0408 | L587 | Create a recollection workflow when appropriate. | Pending individual verification |
| CB10-0409 | L589 | Preserve the full history of rejected specimens. | Pending individual verification |
| CB10-0410 | L593 | # PHASE 6 — BARCODE AND SAMPLE TRACKING | Pending individual verification |
| CB10-0411 | L595 | Build barcode-assisted specimen tracking. | Pending individual verification |
| CB10-0412 | L597 | Support: | Pending individual verification |
| CB10-0413 | L599 | - Specimen label generation | Pending individual verification |
| CB10-0414 | L600 | - Machine-readable specimen identifiers | Pending individual verification |
| CB10-0415 | L601 | - Specimen lookup | Pending individual verification |
| CB10-0416 | L602 | - Sample receipt verification | Pending individual verification |
| CB10-0417 | L603 | - Location changes | Pending individual verification |
| CB10-0418 | L604 | - Transfer history | Pending individual verification |
| CB10-0419 | L605 | - Chain-of-custody events | Pending individual verification |
| CB10-0420 | L607 | Barcode identifiers must map to authorized backend records. | Pending individual verification |
| CB10-0421 | L609 | Do not embed authentication secrets or unrestricted patient information in barcodes. | Pending individual verification |
| CB10-0422 | L611 | Separate: | Pending individual verification |
| CB10-0423 | L613 | - Simulated barcode entry | Pending individual verification |
| CB10-0424 | L614 | - Manual identifier entry | Pending individual verification |
| CB10-0425 | L615 | - Physical scanner integration | Pending individual verification |
| CB10-0426 | L617 | If no physical scanner is available, implement only the workflows that can be tested and document the hardware limitations. | Pending individual verification |
| CB10-0427 | L619 | Do not claim real scanner compatibility without actual device testing. | Pending individual verification |
| CB10-0428 | L621 | Provide Flutter components for barcode entry and verification. | Pending individual verification |
| CB10-0429 | L623 | Protect against duplicates and incorrect patient/specimen associations. | Pending individual verification |
| CB10-0430 | L627 | # PHASE 7 — LABORATORY TECHNICIAN DASHBOARD | Pending individual verification |
| CB10-0431 | L629 | Build a professional and efficient laboratory technician workspace. | Pending individual verification |
| CB10-0432 | L631 | Include: | Pending individual verification |
| CB10-0433 | L633 | - Assigned work queue | Pending individual verification |
| CB10-0434 | L634 | - Pending collections | Pending individual verification |
| CB10-0435 | L635 | - Received specimens | Pending individual verification |
| CB10-0436 | L636 | - Tests awaiting processing | Pending individual verification |
| CB10-0437 | L637 | - Tests in progress | Pending individual verification |
| CB10-0438 | L638 | - Results awaiting review | Pending individual verification |
| CB10-0439 | L639 | - Rejected specimens | Pending individual verification |
| CB10-0440 | L640 | - Overdue work | Pending individual verification |
| CB10-0441 | L641 | - Laboratory alerts | Pending individual verification |
| CB10-0442 | L642 | - Campus filters | Pending individual verification |
| CB10-0443 | L644 | Use clear task-based navigation. | Pending individual verification |
| CB10-0444 | L646 | Create efficient tables with: | Pending individual verification |
| CB10-0445 | L648 | - Search | Pending individual verification |
| CB10-0446 | L649 | - Sorting | Pending individual verification |
| CB10-0447 | L650 | - Pagination | Pending individual verification |
| CB10-0448 | L651 | - Date filters | Pending individual verification |
| CB10-0449 | L652 | - Campus filters | Pending individual verification |
| CB10-0450 | L653 | - Test filters | Pending individual verification |
| CB10-0451 | L654 | - Status filters | Pending individual verification |
| CB10-0452 | L655 | - Specimen identifiers | Pending individual verification |
| CB10-0453 | L657 | Use responsive layouts on mobile screens. | Pending individual verification |
| CB10-0454 | L659 | Avoid excessive decorative cards when tables and work queues are more efficient. | Pending individual verification |
| CB10-0455 | L661 | Each operation must connect to the Django backend. | Pending individual verification |
| CB10-0456 | L665 | # PHASE 8 — LABORATORY RESULT ENTRY | Pending individual verification |
| CB10-0457 | L667 | Create structured laboratory-result entry. | Pending individual verification |
| CB10-0458 | L669 | Support results appropriate to the cataloged test: | Pending individual verification |
| CB10-0459 | L671 | - Numeric values | Pending individual verification |
| CB10-0460 | L672 | - Text values | Pending individual verification |
| CB10-0461 | L673 | - Categorical results | Pending individual verification |
| CB10-0462 | L674 | - Units | Pending individual verification |
| CB10-0463 | L675 | - Reference-interval metadata | Pending individual verification |
| CB10-0464 | L676 | - Method identifiers | Pending individual verification |
| CB10-0465 | L677 | - Result comments | Pending individual verification |
| CB10-0466 | L678 | - Specimen references | Pending individual verification |
| CB10-0467 | L679 | - Data-entry identity | Pending individual verification |
| CB10-0468 | L680 | - Entry timestamp | Pending individual verification |
| CB10-0469 | L682 | Use precise decimal handling where needed. | Pending individual verification |
| CB10-0470 | L684 | Do not automatically apply invented medical reference ranges. | Pending individual verification |
| CB10-0471 | L686 | Create: | Pending individual verification |
| CB10-0472 | L688 | - Draft result | Pending individual verification |
| CB10-0473 | L689 | - Submitted result | Pending individual verification |
| CB10-0474 | L690 | - Result requiring correction | Pending individual verification |
| CB10-0475 | L691 | - Reviewed result | Pending individual verification |
| CB10-0476 | L692 | - Approved result | Pending individual verification |
| CB10-0477 | L693 | - Released result | Pending individual verification |
| CB10-0478 | L694 | - Amended result | Pending individual verification |
| CB10-0479 | L696 | Prevent unauthorized result transitions. | Pending individual verification |
| CB10-0480 | L698 | Keep a complete audit history of changes. | Pending individual verification |
| CB10-0481 | L700 | ### Critical and abnormal result support | Pending individual verification |
| CB10-0482 | L702 | Provide configurable flags, such as: | Pending individual verification |
| CB10-0483 | L704 | - Normal | Pending individual verification |
| CB10-0484 | L705 | - Outside documented interval | Pending individual verification |
| CB10-0485 | L706 | - Critical | Pending individual verification |
| CB10-0486 | L707 | - Indeterminate | Pending individual verification |
| CB10-0487 | L708 | - Not available | Pending individual verification |
| CB10-0488 | L710 | Clinical thresholds must be approved by qualified laboratory staff. | Pending individual verification |
| CB10-0489 | L712 | Do not infer clinical danger from arbitrary synthetic values. | Pending individual verification |
| CB10-0490 | L714 | Store the actual basis for any applied flag. | Pending individual verification |
| CB10-0491 | L716 | If a critical-result policy is not configured, clearly indicate that automated critical-value determination is unavailable. | Pending individual verification |
| CB10-0492 | L720 | # PHASE 9 — QUALITY CONTROL AND LABORATORY SAFETY | Pending individual verification |
| CB10-0493 | L722 | Design a quality-management foundation inspired by: | Pending individual verification |
| CB10-0494 | L724 | - WHO Laboratory Quality Management System guidance | Pending individual verification |
| CB10-0495 | L725 | - ISO 15189:2022 | Pending individual verification |
| CB10-0496 | L726 | - Recognized laboratory quality and competence practices | Pending individual verification |
| CB10-0497 | L728 | Implement software features for: | Pending individual verification |
| CB10-0498 | L730 | - Quality-control records | Pending individual verification |
| CB10-0499 | L731 | - QC status tracking | Pending individual verification |
| CB10-0500 | L732 | - Instrument maintenance records | Pending individual verification |
| CB10-0501 | L733 | - Calibration status records | Pending individual verification |
| CB10-0502 | L734 | - Control failures | Pending individual verification |
| CB10-0503 | L735 | - Corrective actions | Pending individual verification |
| CB10-0504 | L736 | - Nonconformity recording | Pending individual verification |
| CB10-0505 | L737 | - Quality incident tracking | Pending individual verification |
| CB10-0506 | L738 | - Audit events | Pending individual verification |
| CB10-0507 | L739 | - Quality review | Pending individual verification |
| CB10-0508 | L741 | Where clinically appropriate, block final result release if a required quality-control gate has failed. | Pending individual verification |
| CB10-0509 | L743 | Do not invent laboratory equipment readings, calibrations, or actual QC passes. | Pending individual verification |
| CB10-0510 | L745 | Use fictional QC data for tests and demonstration. | Pending individual verification |
| CB10-0511 | L747 | Do not claim ISO 15189 accreditation. | Pending individual verification |
| CB10-0512 | L749 | Document which requirements would need laboratory-professional review, instrument validation and independent quality assessment. | Pending individual verification |
| CB10-0513 | L753 | # PHASE 10 — RESULT REVIEW AND APPROVAL | Pending individual verification |
| CB10-0514 | L755 | Create a formal laboratory result-review workflow. | Pending individual verification |
| CB10-0515 | L757 | ### Laboratory reviewer dashboard | Pending individual verification |
| CB10-0516 | L759 | Include: | Pending individual verification |
| CB10-0517 | L761 | - Results awaiting review | Pending individual verification |
| CB10-0518 | L762 | - Flagged results | Pending individual verification |
| CB10-0519 | L763 | - Rejected specimens | Pending individual verification |
| CB10-0520 | L764 | - Quality-control holds | Pending individual verification |
| CB10-0521 | L765 | - Critical-result alerts | Pending individual verification |
| CB10-0522 | L766 | - Reports awaiting approval | Pending individual verification |
| CB10-0523 | L767 | - Recently approved results | Pending individual verification |
| CB10-0524 | L769 | Authorized reviewers must be able to: | Pending individual verification |
| CB10-0525 | L771 | 1. Inspect specimen identity. | Pending individual verification |
| CB10-0526 | L772 | 2. Review recorded test results. | Pending individual verification |
| CB10-0527 | L773 | 3. Review relevant quality status. | Pending individual verification |
| CB10-0528 | L774 | 4. Request corrections. | Pending individual verification |
| CB10-0529 | L775 | 5. Approve or reject results. | Pending individual verification |
| CB10-0530 | L776 | 6. Sign laboratory reports according to configured policy. | Pending individual verification |
| CB10-0531 | L777 | 7. Release reports to authorized recipients. | Pending individual verification |
| CB10-0532 | L779 | Implement appropriate independent review requirements. | Pending individual verification |
| CB10-0533 | L781 | A staff member must not be able to bypass required reviewer authorization. | Pending individual verification |
| CB10-0534 | L783 | Record: | Pending individual verification |
| CB10-0535 | L785 | - Reviewer identity | Pending individual verification |
| CB10-0536 | L786 | - Review action | Pending individual verification |
| CB10-0537 | L787 | - Review timestamp | Pending individual verification |
| CB10-0538 | L788 | - Reason for rejection or amendment | Pending individual verification |
| CB10-0539 | L789 | - Report version | Pending individual verification |
| CB10-0540 | L791 | Protect signed or approved results from silent modification. | Pending individual verification |
| CB10-0541 | L793 | Corrections must create versioned amendments rather than overwrite history. | Pending individual verification |
| CB10-0542 | L797 | # PHASE 11 — CRITICAL RESULT COMMUNICATION | Pending individual verification |
| CB10-0543 | L799 | Develop a safety-focused critical-result workflow. | Pending individual verification |
| CB10-0544 | L801 | Support: | Pending individual verification |
| CB10-0545 | L803 | - Critical-result flag | Pending individual verification |
| CB10-0546 | L804 | - Assigned responsible clinician | Pending individual verification |
| CB10-0547 | L805 | - Notification creation | Pending individual verification |
| CB10-0548 | L806 | - Escalation rules | Pending individual verification |
| CB10-0549 | L807 | - Communication attempts | Pending individual verification |
| CB10-0550 | L808 | - Recipient acknowledgement | Pending individual verification |
| CB10-0551 | L809 | - Escalation history | Pending individual verification |
| CB10-0552 | L810 | - Audit trail | Pending individual verification |
| CB10-0553 | L812 | Distinguish a notification being sent from a clinician actually acknowledging it. | Pending individual verification |
| CB10-0554 | L814 | Do not claim that email, SMS or a dashboard badge constitutes verified clinical communication. | Pending individual verification |
| CB10-0555 | L816 | Do not automatically close a critical-result event simply because an API request succeeded. | Pending individual verification |
| CB10-0556 | L818 | Escalation time frames and clinical responsibilities must be defined and approved by the hospital. | Pending individual verification |
| CB10-0557 | L820 | Use simulated notification delivery during development if no actual messaging service is configured. | Pending individual verification |
| CB10-0558 | L822 | Add tests for missed acknowledgements, duplicate notification attempts, and unauthorized critical-result access. | Pending individual verification |
| CB10-0559 | L826 | # PHASE 12 — PROFESSIONAL LABORATORY REPORTS | Pending individual verification |
| CB10-0560 | L828 | Build a secure laboratory reporting system. | Pending individual verification |
| CB10-0561 | L830 | Reports should include authorized fields such as: | Pending individual verification |
| CB10-0562 | L832 | - Hospital name and location | Pending individual verification |
| CB10-0563 | L833 | - Laboratory department | Pending individual verification |
| CB10-0564 | L834 | - Unique report identifier | Pending individual verification |
| CB10-0565 | L835 | - Patient identifier | Pending individual verification |
| CB10-0566 | L836 | - Ordering doctor | Pending individual verification |
| CB10-0567 | L837 | - Test identifiers | Pending individual verification |
| CB10-0568 | L838 | - Specimen information | Pending individual verification |
| CB10-0569 | L839 | - Collection date/time | Pending individual verification |
| CB10-0570 | L840 | - Report date/time | Pending individual verification |
| CB10-0571 | L841 | - Test results | Pending individual verification |
| CB10-0572 | L842 | - Measurement units | Pending individual verification |
| CB10-0573 | L843 | - Approved reference intervals where available | Pending individual verification |
| CB10-0574 | L844 | - Authorized reviewer | Pending individual verification |
| CB10-0575 | L845 | - Report status | Pending individual verification |
| CB10-0576 | L846 | - Amendment history | Pending individual verification |
| CB10-0577 | L848 | ### PDF reporting | Pending individual verification |
| CB10-0578 | L850 | Generate professional, readable laboratory report PDFs. | Pending individual verification |
| CB10-0579 | L852 | Use: | Pending individual verification |
| CB10-0580 | L854 | - Clear typography | Pending individual verification |
| CB10-0581 | L855 | - Organized sections | Pending individual verification |
| CB10-0582 | L856 | - Consistent tables | Pending individual verification |
| CB10-0583 | L857 | - Appropriate page breaks | Pending individual verification |
| CB10-0584 | L858 | - Report version indicators | Pending individual verification |
| CB10-0585 | L859 | - Reviewer information | Pending individual verification |
| CB10-0586 | L860 | - Watermarks for draft or fictional demonstration reports where appropriate | Pending individual verification |
| CB10-0587 | L862 | Support secure preview and download. | Pending individual verification |
| CB10-0588 | L864 | Do not store protected reports in publicly accessible storage. | Pending individual verification |
| CB10-0589 | L866 | Do not expose report contents through predictable URLs. | Pending individual verification |
| CB10-0590 | L868 | Do not send sensitive reports as ordinary email attachments. | Pending individual verification |
| CB10-0591 | L870 | Only approved and authorized reports may become available to patients. | Pending individual verification |
| CB10-0592 | L872 | Create document-generation tests. | Pending individual verification |
| CB10-0593 | L876 | # PHASE 13 — PATIENT LABORATORY PORTAL | Pending individual verification |
| CB10-0594 | L878 | Integrate the laboratory module into the existing CareBridge patient dashboard. | Pending individual verification |
| CB10-0595 | L880 | Create a Laboratory Results section. | Pending individual verification |
| CB10-0596 | L882 | Patient features: | Pending individual verification |
| CB10-0597 | L884 | - View authorized laboratory orders | Pending individual verification |
| CB10-0598 | L885 | - See order status | Pending individual verification |
| CB10-0599 | L886 | - See sample-processing status where appropriate | Pending individual verification |
| CB10-0600 | L887 | - View officially released results | Pending individual verification |
| CB10-0601 | L888 | - Open authorized PDF reports | Pending individual verification |
| CB10-0602 | L889 | - Download their own reports | Pending individual verification |
| CB10-0603 | L890 | - View report amendments when released | Pending individual verification |
| CB10-0604 | L891 | - Understand whether a result is pending, approved or released | Pending individual verification |
| CB10-0605 | L893 | Never expose draft laboratory results to patients. | Pending individual verification |
| CB10-0606 | L895 | Never expose another patient's results. | Pending individual verification |
| CB10-0607 | L897 | Use safe access controls for account switching, session expiration and report downloads. | Pending individual verification |
| CB10-0608 | L899 | Do not automatically interpret results or provide medical diagnoses. | Pending individual verification |
| CB10-0609 | L901 | Display clear informational guidance directing patients to their healthcare professionals for clinical interpretation. | Pending individual verification |
| CB10-0610 | L905 | # PHASE 14 — MULTI-CAMPUS LABORATORY OPERATIONS | Pending individual verification |
| CB10-0611 | L907 | CareBridge currently supports three hospital campuses. | Pending individual verification |
| CB10-0612 | L909 | Extend the laboratory module to these campuses. | Pending individual verification |
| CB10-0613 | L911 | Requirements: | Pending individual verification |
| CB10-0614 | L913 | - Campus-specific laboratories | Pending individual verification |
| CB10-0615 | L914 | - Campus-specific technician assignments | Pending individual verification |
| CB10-0616 | L915 | - Location-scoped work queues | Pending individual verification |
| CB10-0617 | L916 | - Cross-campus order referrals | Pending individual verification |
| CB10-0618 | L917 | - Specimen transfer records | Pending individual verification |
| CB10-0619 | L918 | - Sending laboratory | Pending individual verification |
| CB10-0620 | L919 | - Receiving laboratory | Pending individual verification |
| CB10-0621 | L920 | - Transfer authorization | Pending individual verification |
| CB10-0622 | L921 | - Transfer timestamps | Pending individual verification |
| CB10-0623 | L922 | - Transfer status | Pending individual verification |
| CB10-0624 | L923 | - Receiving confirmation | Pending individual verification |
| CB10-0625 | L925 | Protect against: | Pending individual verification |
| CB10-0626 | L927 | - Unauthorized campus access | Pending individual verification |
| CB10-0627 | L928 | - Incorrect specimen reassignment | Pending individual verification |
| CB10-0628 | L929 | - Untracked specimen transfers | Pending individual verification |
| CB10-0629 | L930 | - Duplicate accession records | Pending individual verification |
| CB10-0630 | L931 | - Incorrect patient associations | Pending individual verification |
| CB10-0631 | L933 | Use existing campus models and permissions. | Pending individual verification |
| CB10-0632 | L935 | Do not duplicate the hospital campus architecture. | Pending individual verification |
| CB10-0633 | L939 | # PHASE 15 — LABORATORY ADMINISTRATION AND ANALYTICS | Pending individual verification |
| CB10-0634 | L941 | Create an administrator and laboratory-manager dashboard. | Pending individual verification |
| CB10-0635 | L943 | Include: | Pending individual verification |
| CB10-0636 | L945 | - Total orders | Pending individual verification |
| CB10-0637 | L946 | - Pending orders | Pending individual verification |
| CB10-0638 | L947 | - Completed orders | Pending individual verification |
| CB10-0639 | L948 | - Rejected specimens | Pending individual verification |
| CB10-0640 | L949 | - Results awaiting approval | Pending individual verification |
| CB10-0641 | L950 | - Critical-result acknowledgement status | Pending individual verification |
| CB10-0642 | L951 | - Average turnaround time | Pending individual verification |
| CB10-0643 | L952 | - Tests processed by department | Pending individual verification |
| CB10-0644 | L953 | - Workload by campus | Pending individual verification |
| CB10-0645 | L954 | - Quality-control holds | Pending individual verification |
| CB10-0646 | L955 | - Operational audit events | Pending individual verification |
| CB10-0647 | L957 | Every metric must be calculated from actual database records. | Pending individual verification |
| CB10-0648 | L959 | Do not insert fabricated production analytics. | Pending individual verification |
| CB10-0649 | L961 | ### Reports | Pending individual verification |
| CB10-0650 | L963 | Support authorized operational reports such as: | Pending individual verification |
| CB10-0651 | L965 | 1. Daily laboratory orders | Pending individual verification |
| CB10-0652 | L966 | 2. Test volumes | Pending individual verification |
| CB10-0653 | L967 | 3. Workload by department | Pending individual verification |
| CB10-0654 | L968 | 4. Specimen rejection | Pending individual verification |
| CB10-0655 | L969 | 5. Pending processing | Pending individual verification |
| CB10-0656 | L970 | 6. Turnaround times | Pending individual verification |
| CB10-0657 | L971 | 7. Quality-control events | Pending individual verification |
| CB10-0658 | L972 | 8. Critical-result communication | Pending individual verification |
| CB10-0659 | L973 | 9. Campus-level performance | Pending individual verification |
| CB10-0660 | L974 | 10. Laboratory audit history | Pending individual verification |
| CB10-0661 | L976 | Support filtering and pagination. | Pending individual verification |
| CB10-0662 | L978 | Add CSV exports where permissions and data-protection requirements permit. | Pending individual verification |
| CB10-0663 | L980 | Avoid leaking patient identifiers through aggregate reporting. | Pending individual verification |
| CB10-0664 | L984 | # PHASE 16 — LABORATORY API DEVELOPMENT | Pending individual verification |
| CB10-0665 | L986 | Create versioned Django REST Framework endpoints under: | Pending individual verification |
| CB10-0666 | L988 | `/api/v1/laboratory/` | Pending individual verification |
| CB10-0667 | L990 | Suggested resource groups: | Pending individual verification |
| CB10-0668 | L992 | - tests/ | Pending individual verification |
| CB10-0669 | L993 | - categories/ | Pending individual verification |
| CB10-0670 | L994 | - panels/ | Pending individual verification |
| CB10-0671 | L995 | - orders/ | Pending individual verification |
| CB10-0672 | L996 | - specimens/ | Pending individual verification |
| CB10-0673 | L997 | - collections/ | Pending individual verification |
| CB10-0674 | L998 | - worklist/ | Pending individual verification |
| CB10-0675 | L999 | - results/ | Pending individual verification |
| CB10-0676 | L1000 | - reviews/ | Pending individual verification |
| CB10-0677 | L1001 | - reports/ | Pending individual verification |
| CB10-0678 | L1002 | - quality-control/ | Pending individual verification |
| CB10-0679 | L1003 | - notifications/ | Pending individual verification |
| CB10-0680 | L1004 | - critical-events/ | Pending individual verification |
| CB10-0681 | L1005 | - locations/ | Pending individual verification |
| CB10-0682 | L1006 | - dashboard/ | Pending individual verification |
| CB10-0683 | L1007 | - analytics/ | Pending individual verification |
| CB10-0684 | L1009 | Follow the existing API conventions. | Pending individual verification |
| CB10-0685 | L1011 | Create appropriate endpoints for: | Pending individual verification |
| CB10-0686 | L1013 | - Doctor order submission | Pending individual verification |
| CB10-0687 | L1014 | - Order cancellation | Pending individual verification |
| CB10-0688 | L1015 | - Specimen collection | Pending individual verification |
| CB10-0689 | L1016 | - Specimen receipt | Pending individual verification |
| CB10-0690 | L1017 | - Specimen rejection | Pending individual verification |
| CB10-0691 | L1018 | - Result entry | Pending individual verification |
| CB10-0692 | L1019 | - Result submission | Pending individual verification |
| CB10-0693 | L1020 | - Result review | Pending individual verification |
| CB10-0694 | L1021 | - Report approval | Pending individual verification |
| CB10-0695 | L1022 | - Report release | Pending individual verification |
| CB10-0696 | L1023 | - Critical-result acknowledgement | Pending individual verification |
| CB10-0697 | L1024 | - Patient report access | Pending individual verification |
| CB10-0698 | L1025 | - Administrative configuration | Pending individual verification |
| CB10-0699 | L1027 | Use DRF serializers and Django permissions. | Pending individual verification |
| CB10-0700 | L1029 | Document request and response schemas. | Pending individual verification |
| CB10-0701 | L1031 | Implement: | Pending individual verification |
| CB10-0702 | L1033 | - Filtering | Pending individual verification |
| CB10-0703 | L1034 | - Sorting | Pending individual verification |
| CB10-0704 | L1035 | - Pagination | Pending individual verification |
| CB10-0705 | L1036 | - Input validation | Pending individual verification |
| CB10-0706 | L1037 | - Consistent error handling | Pending individual verification |
| CB10-0707 | L1038 | - Idempotency where necessary | Pending individual verification |
| CB10-0708 | L1039 | - Database transactions | Pending individual verification |
| CB10-0709 | L1040 | - Audit logging | Pending individual verification |
| CB10-0710 | L1042 | Do not rely on client-side authorization. | Pending individual verification |
| CB10-0711 | L1046 | # PHASE 17 — FLUTTER FRONTEND DEVELOPMENT | Pending individual verification |
| CB10-0712 | L1048 | Extend the existing Flutter application. | Pending individual verification |
| CB10-0713 | L1050 | Suggested feature directory: | Pending individual verification |
| CB10-0714 | L1052 | `frontend/lib/features/laboratory/` | Pending individual verification |
| CB10-0715 | L1054 | Organize components according to the current project's conventions. | Pending individual verification |
| CB10-0716 | L1056 | Potential folders: | Pending individual verification |
| CB10-0717 | L1058 | - models/ | Pending individual verification |
| CB10-0718 | L1059 | - providers/ | Pending individual verification |
| CB10-0719 | L1060 | - repositories/ | Pending individual verification |
| CB10-0720 | L1061 | - screens/ | Pending individual verification |
| CB10-0721 | L1062 | - widgets/ | Pending individual verification |
| CB10-0722 | L1063 | - services/ | Pending individual verification |
| CB10-0723 | L1065 | Create: | Pending individual verification |
| CB10-0724 | L1067 | - Laboratory dashboard | Pending individual verification |
| CB10-0725 | L1068 | - Test catalog | Pending individual verification |
| CB10-0726 | L1069 | - Doctor order form | Pending individual verification |
| CB10-0727 | L1070 | - Order details | Pending individual verification |
| CB10-0728 | L1071 | - Specimen collection screen | Pending individual verification |
| CB10-0729 | L1072 | - Specimen tracking | Pending individual verification |
| CB10-0730 | L1073 | - Technician worklist | Pending individual verification |
| CB10-0731 | L1074 | - Result entry form | Pending individual verification |
| CB10-0732 | L1075 | - Reviewer worklist | Pending individual verification |
| CB10-0733 | L1076 | - Quality-control dashboard | Pending individual verification |
| CB10-0734 | L1077 | - Report approval interface | Pending individual verification |
| CB10-0735 | L1078 | - Patient laboratory results | Pending individual verification |
| CB10-0736 | L1079 | - Laboratory analytics | Pending individual verification |
| CB10-0737 | L1080 | - Administrative configuration | Pending individual verification |
| CB10-0738 | L1082 | Reuse: | Pending individual verification |
| CB10-0739 | L1084 | - Existing themes | Pending individual verification |
| CB10-0740 | L1085 | - Existing navigation | Pending individual verification |
| CB10-0741 | L1086 | - Existing authentication state | Pending individual verification |
| CB10-0742 | L1087 | - Existing Dio API client | Pending individual verification |
| CB10-0743 | L1088 | - Existing Riverpod patterns | Pending individual verification |
| CB10-0744 | L1089 | - Existing responsive components | Pending individual verification |
| CB10-0745 | L1090 | - Existing error handling | Pending individual verification |
| CB10-0746 | L1092 | Do not create a different visual identity for the laboratory. | Pending individual verification |
| CB10-0747 | L1094 | The new screens must feel like part of the same CareBridge Hospital application. | Pending individual verification |
| CB10-0748 | L1096 | ### Responsive requirements | Pending individual verification |
| CB10-0749 | L1098 | Support: | Pending individual verification |
| CB10-0750 | L1100 | - Desktop browsers | Pending individual verification |
| CB10-0751 | L1101 | - Laptops | Pending individual verification |
| CB10-0752 | L1102 | - Tablets | Pending individual verification |
| CB10-0753 | L1103 | - Android phone layouts | Pending individual verification |
| CB10-0754 | L1105 | Ensure: | Pending individual verification |
| CB10-0755 | L1107 | - Accessible labels | Pending individual verification |
| CB10-0756 | L1108 | - Visible keyboard focus | Pending individual verification |
| CB10-0757 | L1109 | - Screen-reader-friendly controls | Pending individual verification |
| CB10-0758 | L1110 | - Readable tables | Pending individual verification |
| CB10-0759 | L1111 | - Large text support | Pending individual verification |
| CB10-0760 | L1112 | - Appropriate form validation | Pending individual verification |
| CB10-0761 | L1113 | - Helpful loading states | Pending individual verification |
| CB10-0762 | L1114 | - Clear status indicators | Pending individual verification |
| CB10-0763 | L1116 | Target WCAG 2.2 AA where applicable. | Pending individual verification |
| CB10-0764 | L1120 | # PHASE 18 — INTEGRATION WITH EXISTING HOSPITAL FEATURES | Pending individual verification |
| CB10-0765 | L1122 | The laboratory must integrate with the existing hospital platform. | Pending individual verification |
| CB10-0766 | L1124 | ### Integration A — Patients | Pending individual verification |
| CB10-0767 | L1126 | Reuse the current patient identity and permissions. | Pending individual verification |
| CB10-0768 | L1128 | Do not duplicate patient records. | Pending individual verification |
| CB10-0769 | L1130 | ### Integration B — Doctors | Pending individual verification |
| CB10-0770 | L1132 | Allow authorized doctors to order tests and view permitted results. | Pending individual verification |
| CB10-0771 | L1134 | ### Integration C — Appointments | Pending individual verification |
| CB10-0772 | L1136 | Allow laboratory orders to reference appropriate visits or appointments when clinically and operationally valid. | Pending individual verification |
| CB10-0773 | L1138 | Do not require all laboratory orders to originate from appointments. | Pending individual verification |
| CB10-0774 | L1140 | ### Integration D — Pharmacy | Pending individual verification |
| CB10-0775 | L1142 | Keep existing pharmacy functionality working. | Pending individual verification |
| CB10-0776 | L1144 | Design future interfaces that allow appropriately authorized clinicians to use laboratory results in medication-review workflows, subject to clinical validation. | Pending individual verification |
| CB10-0777 | L1146 | Do not automatically change prescriptions or dispense medications based on laboratory values. | Pending individual verification |
| CB10-0778 | L1148 | ### Integration E — Administration | Pending individual verification |
| CB10-0779 | L1150 | Use existing hospital departments, staff accounts, campuses, permissions and audit infrastructure. | Pending individual verification |
| CB10-0780 | L1152 | ### Integration F — Notifications | Pending individual verification |
| CB10-0781 | L1154 | Use the existing notification architecture where appropriate. | Pending individual verification |
| CB10-0782 | L1156 | Clearly distinguish ordinary operational notifications from critical clinical-result communications. | Pending individual verification |
| CB10-0783 | L1158 | Do not create duplicate authentication or notification systems. | Pending individual verification |
| CB10-0784 | L1162 | # PHASE 19 — HEALTHCARE DATA INTEROPERABILITY | Pending individual verification |
| CB10-0785 | L1164 | Prepare the laboratory architecture for integration with external healthcare systems. | Pending individual verification |
| CB10-0786 | L1166 | Use HL7 FHIR R4 concepts as a reference, including: | Pending individual verification |
| CB10-0787 | L1168 | - Patient | Pending individual verification |
| CB10-0788 | L1169 | - Practitioner | Pending individual verification |
| CB10-0789 | L1170 | - Organization | Pending individual verification |
| CB10-0790 | L1171 | - Encounter | Pending individual verification |
| CB10-0791 | L1172 | - ServiceRequest | Pending individual verification |
| CB10-0792 | L1173 | - Specimen | Pending individual verification |
| CB10-0793 | L1174 | - Observation | Pending individual verification |
| CB10-0794 | L1175 | - DiagnosticReport | Pending individual verification |
| CB10-0795 | L1177 | Document field mappings. | Pending individual verification |
| CB10-0796 | L1179 | Create simple validated mapping tests using synthetic data. | Pending individual verification |
| CB10-0797 | L1181 | Do not claim full FHIR interoperability until conformant interfaces and exchange behavior have actually been tested. | Pending individual verification |
| CB10-0798 | L1183 | Create future integration interfaces for: | Pending individual verification |
| CB10-0799 | L1185 | - Laboratory analyzers | Pending individual verification |
| CB10-0800 | L1186 | - External reference laboratories | Pending individual verification |
| CB10-0801 | L1187 | - Hospital EHR systems | Pending individual verification |
| CB10-0802 | L1188 | - Diagnostic reporting systems | Pending individual verification |
| CB10-0803 | L1189 | - Point-of-care testing | Pending individual verification |
| CB10-0804 | L1191 | Do not claim physical laboratory instruments are connected unless real integration has been implemented and verified. | Pending individual verification |
| CB10-0805 | L1195 | # PHASE 20 — DATABASE INTEGRITY AND MIGRATIONS | Pending individual verification |
| CB10-0806 | L1197 | This phase is critical. | Pending individual verification |
| CB10-0807 | L1199 | Create additive Django migrations for the laboratory module. | Pending individual verification |
| CB10-0808 | L1201 | Do not delete or reset existing CareBridge migrations. | Pending individual verification |
| CB10-0809 | L1203 | The previous release's migration heads included: | Pending individual verification |
| CB10-0810 | L1205 | - care 0007 | Pending individual verification |
| CB10-0811 | L1206 | - identity 0001 | Pending individual verification |
| CB10-0812 | L1207 | - pharmacy_ops 0001 | Pending individual verification |
| CB10-0813 | L1209 | Verify the actual migration heads in the current workspace before creating new migrations. | Pending individual verification |
| CB10-0814 | L1211 | Laboratory migrations must preserve existing hospital and pharmacy data. | Pending individual verification |
| CB10-0815 | L1213 | Use: | Pending individual verification |
| CB10-0816 | L1215 | - Foreign-key integrity | Pending individual verification |
| CB10-0817 | L1216 | - Unique constraints | Pending individual verification |
| CB10-0818 | L1217 | - Indexed lookups | Pending individual verification |
| CB10-0819 | L1218 | - Check constraints | Pending individual verification |
| CB10-0820 | L1219 | - Transactional writes | Pending individual verification |
| CB10-0821 | L1220 | - Appropriate row locking | Pending individual verification |
| CB10-0822 | L1221 | - Safe concurrent status transitions | Pending individual verification |
| CB10-0823 | L1223 | Test: | Pending individual verification |
| CB10-0824 | L1225 | - Fresh database installation | Pending individual verification |
| CB10-0825 | L1226 | - Upgrading a populated synthetic CareBridge 1.0.1 database | Pending individual verification |
| CB10-0826 | L1227 | - Repeat migration execution | Pending individual verification |
| CB10-0827 | L1228 | - Migration consistency | Pending individual verification |
| CB10-0828 | L1229 | - Data preservation | Pending individual verification |
| CB10-0829 | L1230 | - Backup/restore on disposable environments | Pending individual verification |
| CB10-0830 | L1232 | Never overwrite or destroy existing hospital records merely to pass tests. | Pending individual verification |
| CB10-0831 | L1236 | # PHASE 21 — SECURITY AND PRIVACY | Pending individual verification |
| CB10-0832 | L1238 | Treat laboratory reports and medical data as highly sensitive. | Pending individual verification |
| CB10-0833 | L1240 | Implement: | Pending individual verification |
| CB10-0834 | L1242 | - Backend role authorization | Pending individual verification |
| CB10-0835 | L1243 | - Patient-specific access controls | Pending individual verification |
| CB10-0836 | L1244 | - Campus permissions | Pending individual verification |
| CB10-0837 | L1245 | - Session security | Pending individual verification |
| CB10-0838 | L1246 | - CSRF protection where appropriate | Pending individual verification |
| CB10-0839 | L1247 | - MFA for privileged users | Pending individual verification |
| CB10-0840 | L1248 | - Secure report storage | Pending individual verification |
| CB10-0841 | L1249 | - Audit logs | Pending individual verification |
| CB10-0842 | L1250 | - Sensitive data redaction | Pending individual verification |
| CB10-0843 | L1251 | - Safe report downloads | Pending individual verification |
| CB10-0844 | L1252 | - Rate limiting | Pending individual verification |
| CB10-0845 | L1253 | - Input validation | Pending individual verification |
| CB10-0846 | L1254 | - Secure error handling | Pending individual verification |
| CB10-0847 | L1255 | - Account revocation handling | Pending individual verification |
| CB10-0848 | L1256 | - Access logging | Pending individual verification |
| CB10-0849 | L1258 | Prevent: | Pending individual verification |
| CB10-0850 | L1260 | - Cross-patient report access | Pending individual verification |
| CB10-0851 | L1261 | - Unauthorized result release | Pending individual verification |
| CB10-0852 | L1262 | - Unauthorized specimen modification | Pending individual verification |
| CB10-0853 | L1263 | - Privilege escalation | Pending individual verification |
| CB10-0854 | L1264 | - Report URL guessing | Pending individual verification |
| CB10-0855 | L1265 | - Duplicate result approval | Pending individual verification |
| CB10-0856 | L1266 | - Silent modification of signed results | Pending individual verification |
| CB10-0857 | L1267 | - Patient data leakage through logs or exports | Pending individual verification |
| CB10-0858 | L1269 | Use fictional clinical data during development. | Pending individual verification |
| CB10-0859 | L1271 | Do not claim HIPAA, GDPR or other legal compliance merely because security controls have been implemented. | Pending individual verification |
| CB10-0860 | L1273 | Review requirements using OWASP ASVS and appropriate local legal frameworks. | Pending individual verification |
| CB10-0861 | L1277 | # PHASE 22 — AUTOMATED TESTING | Pending individual verification |
| CB10-0862 | L1279 | Write comprehensive tests. | Pending individual verification |
| CB10-0863 | L1281 | ## Django backend tests | Pending individual verification |
| CB10-0864 | L1283 | Cover: | Pending individual verification |
| CB10-0865 | L1285 | 1. Laboratory test catalog | Pending individual verification |
| CB10-0866 | L1286 | 2. Doctor order creation | Pending individual verification |
| CB10-0867 | L1287 | 3. Unauthorized order attempts | Pending individual verification |
| CB10-0868 | L1288 | 4. Duplicate-order prevention | Pending individual verification |
| CB10-0869 | L1289 | 5. Specimen accession uniqueness | Pending individual verification |
| CB10-0870 | L1290 | 6. Sample collection | Pending individual verification |
| CB10-0871 | L1291 | 7. Sample rejection | Pending individual verification |
| CB10-0872 | L1292 | 8. Specimen transfer | Pending individual verification |
| CB10-0873 | L1293 | 9. Campus isolation | Pending individual verification |
| CB10-0874 | L1294 | 10. Technician permissions | Pending individual verification |
| CB10-0875 | L1295 | 11. Result validation | Pending individual verification |
| CB10-0876 | L1296 | 12. Reviewer authorization | Pending individual verification |
| CB10-0877 | L1297 | 13. Report approval | Pending individual verification |
| CB10-0878 | L1298 | 14. Report release | Pending individual verification |
| CB10-0879 | L1299 | 15. Report amendments | Pending individual verification |
| CB10-0880 | L1300 | 16. Patient access restrictions | Pending individual verification |
| CB10-0881 | L1301 | 17. Critical-result communication | Pending individual verification |
| CB10-0882 | L1302 | 18. Acknowledgement tracking | Pending individual verification |
| CB10-0883 | L1303 | 19. Quality-control gates | Pending individual verification |
| CB10-0884 | L1304 | 20. Audit history | Pending individual verification |
| CB10-0885 | L1305 | 21. Transactional state transitions | Pending individual verification |
| CB10-0886 | L1306 | 22. Concurrent operations | Pending individual verification |
| CB10-0887 | L1307 | 23. Database migration compatibility | Pending individual verification |
| CB10-0888 | L1308 | 24. Existing pharmacy regressions | Pending individual verification |
| CB10-0889 | L1309 | 25. Existing appointment regressions | Pending individual verification |
| CB10-0890 | L1311 | ## Flutter tests | Pending individual verification |
| CB10-0891 | L1313 | Cover: | Pending individual verification |
| CB10-0892 | L1315 | - Laboratory navigation | Pending individual verification |
| CB10-0893 | L1316 | - Doctor order forms | Pending individual verification |
| CB10-0894 | L1317 | - Test selection | Pending individual verification |
| CB10-0895 | L1318 | - Specimen tracking | Pending individual verification |
| CB10-0896 | L1319 | - Technician worklists | Pending individual verification |
| CB10-0897 | L1320 | - Result entry | Pending individual verification |
| CB10-0898 | L1321 | - Report approval | Pending individual verification |
| CB10-0899 | L1322 | - Patient report visibility | Pending individual verification |
| CB10-0900 | L1323 | - Search and filtering | Pending individual verification |
| CB10-0901 | L1324 | - Pagination | Pending individual verification |
| CB10-0902 | L1325 | - Loading states | Pending individual verification |
| CB10-0903 | L1326 | - Error messages | Pending individual verification |
| CB10-0904 | L1327 | - Mobile responsiveness | Pending individual verification |
| CB10-0905 | L1328 | - Form validation | Pending individual verification |
| CB10-0906 | L1329 | - Accessibility behavior | Pending individual verification |
| CB10-0907 | L1331 | ## Browser integration tests | Pending individual verification |
| CB10-0908 | L1333 | Where the environment supports Chromium or another compatible browser, verify complete workflows against Django and PostgreSQL. | Pending individual verification |
| CB10-0909 | L1335 | Do not claim tests passed unless they actually ran. | Pending individual verification |
| CB10-0910 | L1339 | # PHASE 23 — COMPLETE END-TO-END WORKFLOWS | Pending individual verification |
| CB10-0911 | L1341 | Test the following scenario using synthetic records. | Pending individual verification |
| CB10-0912 | L1343 | ### Scenario A — Ordinary laboratory test | Pending individual verification |
| CB10-0913 | L1345 | 1. Authorized patient account exists. | Pending individual verification |
| CB10-0914 | L1346 | 2. Doctor opens the permitted patient's record. | Pending individual verification |
| CB10-0915 | L1347 | 3. Doctor orders a laboratory test. | Pending individual verification |
| CB10-0916 | L1348 | 4. The laboratory receives the order. | Pending individual verification |
| CB10-0917 | L1349 | 5. Collector identifies the patient. | Pending individual verification |
| CB10-0918 | L1350 | 6. Collector records a specimen. | Pending individual verification |
| CB10-0919 | L1351 | 7. The specimen receives a unique accession number. | Pending individual verification |
| CB10-0920 | L1352 | 8. The specimen is delivered to the laboratory. | Pending individual verification |
| CB10-0921 | L1353 | 9. Technician accepts it. | Pending individual verification |
| CB10-0922 | L1354 | 10. Technician enters synthetic results. | Pending individual verification |
| CB10-0923 | L1355 | 11. Reviewer checks results and quality status. | Pending individual verification |
| CB10-0924 | L1356 | 12. Reviewer approves the report. | Pending individual verification |
| CB10-0925 | L1357 | 13. Report becomes available to the appropriate doctor. | Pending individual verification |
| CB10-0926 | L1358 | 14. Authorized report release makes it available to the patient. | Pending individual verification |
| CB10-0927 | L1359 | 15. The patient opens or downloads the released report. | Pending individual verification |
| CB10-0928 | L1360 | 16. Audit history identifies all relevant actions. | Pending individual verification |
| CB10-0929 | L1362 | ### Scenario B — Rejected specimen | Pending individual verification |
| CB10-0930 | L1364 | 1. A specimen arrives with an invalid condition. | Pending individual verification |
| CB10-0931 | L1365 | 2. Authorized staff reject it using a structured reason. | Pending individual verification |
| CB10-0932 | L1366 | 3. The rejection is recorded. | Pending individual verification |
| CB10-0933 | L1367 | 4. The relevant team receives notification. | Pending individual verification |
| CB10-0934 | L1368 | 5. Recollection is requested where appropriate. | Pending individual verification |
| CB10-0935 | L1369 | 6. The rejected specimen cannot be treated as successfully processed. | Pending individual verification |
| CB10-0936 | L1371 | ### Scenario C — Critical result | Pending individual verification |
| CB10-0937 | L1373 | 1. A synthetic critical flag is produced under a configured test policy. | Pending individual verification |
| CB10-0938 | L1374 | 2. The system creates a critical communication event. | Pending individual verification |
| CB10-0939 | L1375 | 3. The responsible clinician is notified using the configured channel. | Pending individual verification |
| CB10-0940 | L1376 | 4. Communication and escalation attempts are recorded. | Pending individual verification |
| CB10-0941 | L1377 | 5. Acknowledgement is recorded separately. | Pending individual verification |
| CB10-0942 | L1378 | 6. The event cannot silently disappear without appropriate closure. | Pending individual verification |
| CB10-0943 | L1380 | ### Scenario D — Unauthorized access | Pending individual verification |
| CB10-0944 | L1382 | 1. Patient A signs in. | Pending individual verification |
| CB10-0945 | L1383 | 2. Patient A attempts to access Patient B's report. | Pending individual verification |
| CB10-0946 | L1384 | 3. The backend rejects access. | Pending individual verification |
| CB10-0947 | L1385 | 4. An unauthorized technician attempts to approve a report. | Pending individual verification |
| CB10-0948 | L1386 | 5. The backend rejects the action. | Pending individual verification |
| CB10-0949 | L1387 | 6. A staff account from another campus attempts to access restricted laboratory records. | Pending individual verification |
| CB10-0950 | L1388 | 7. The backend enforces the appropriate campus policy. | Pending individual verification |
| CB10-0951 | L1390 | ### Scenario E — Version upgrade | Pending individual verification |
| CB10-0952 | L1392 | 1. Start from a populated synthetic CareBridge 1.0.1 database. | Pending individual verification |
| CB10-0953 | L1393 | 2. Preserve a backup. | Pending individual verification |
| CB10-0954 | L1394 | 3. Apply CareBridge 1.1 migrations. | Pending individual verification |
| CB10-0955 | L1395 | 4. Verify existing hospital and pharmacy records. | Pending individual verification |
| CB10-0956 | L1396 | 5. Verify existing appointment workflows. | Pending individual verification |
| CB10-0957 | L1397 | 6. Verify laboratory models and APIs. | Pending individual verification |
| CB10-0958 | L1398 | 7. Confirm records were not lost. | Pending individual verification |
| CB10-0959 | L1399 | 8. Run the complete regression suite. | Pending individual verification |
| CB10-0960 | L1401 | All scenarios must have documented test results. | Pending individual verification |
| CB10-0961 | L1405 | # PHASE 24 — PERFORMANCE AND SCALABILITY | Pending individual verification |
| CB10-0962 | L1407 | Use representative synthetic workloads. | Pending individual verification |
| CB10-0963 | L1409 | The system must remain compatible with the existing: | Pending individual verification |
| CB10-0964 | L1411 | - 100 departments | Pending individual verification |
| CB10-0965 | L1412 | - 624 fictional doctors | Pending individual verification |
| CB10-0966 | L1413 | - Three campuses | Pending individual verification |
| CB10-0967 | L1415 | Create larger synthetic laboratory datasets for performance testing. | Pending individual verification |
| CB10-0968 | L1417 | Measure: | Pending individual verification |
| CB10-0969 | L1419 | - Order creation response time | Pending individual verification |
| CB10-0970 | L1420 | - Test search latency | Pending individual verification |
| CB10-0971 | L1421 | - Specimen lookup latency | Pending individual verification |
| CB10-0972 | L1422 | - Worklist pagination | Pending individual verification |
| CB10-0973 | L1423 | - Result submission time | Pending individual verification |
| CB10-0974 | L1424 | - Report-generation time | Pending individual verification |
| CB10-0975 | L1425 | - Report download behavior | Pending individual verification |
| CB10-0976 | L1426 | - Database query counts | Pending individual verification |
| CB10-0977 | L1427 | - Concurrent order processing | Pending individual verification |
| CB10-0978 | L1428 | - Concurrent result transitions | Pending individual verification |
| CB10-0979 | L1430 | Optimize database indexes and Django queries where benchmarks identify problems. | Pending individual verification |
| CB10-0980 | L1432 | Do not invent performance measurements. | Pending individual verification |
| CB10-0981 | L1434 | Document test hardware and environment limitations. | Pending individual verification |
| CB10-0982 | L1438 | # PHASE 25 — FLUTTER WEB AND ANDROID BUILDS | Pending individual verification |
| CB10-0983 | L1440 | The new CareBridge 1.1 must retain web and Android compatibility. | Pending individual verification |
| CB10-0984 | L1442 | Verify: | Pending individual verification |
| CB10-0985 | L1444 | - Flutter analysis | Pending individual verification |
| CB10-0986 | L1445 | - Flutter test suite | Pending individual verification |
| CB10-0987 | L1446 | - Flutter Web release build | Pending individual verification |
| CB10-0988 | L1447 | - Android platform configuration | Pending individual verification |
| CB10-0989 | L1448 | - Android debug build where available | Pending individual verification |
| CB10-0990 | L1450 | The new application must display: | Pending individual verification |
| CB10-0991 | L1452 | **CareBridge Hospital 1.1** | Pending individual verification |
| CB10-0992 | L1454 | Keep the application package identity consistent with the existing project unless an explicit technical reason requires a change. | Pending individual verification |
| CB10-0993 | L1456 | Do not accidentally downgrade Android's version code. | Pending individual verification |
| CB10-0994 | L1458 | Preserve the signing configuration when available and authorized. | Pending individual verification |
| CB10-0995 | L1460 | If signing material differs, warn that Android may reject an in-place update. | Pending individual verification |
| CB10-0996 | L1462 | If the toolchain supports it, build a separate ARM64 debug APK. | Pending individual verification |
| CB10-0997 | L1464 | Verify the actual output file, size, signing information, package identity, version code and SHA-256 checksum. | Pending individual verification |
| CB10-0998 | L1466 | Do not report successful phone testing if no physical device was connected. | Pending individual verification |
| CB10-0999 | L1470 | # PHASE 26 — FINAL PROJECT PACKAGING | Pending individual verification |
| CB10-1000 | L1472 | After implementation and available automated verification, prepare: | Pending individual verification |
| CB10-1001 | L1474 | ### Artifact 1 | Pending individual verification |
| CB10-1002 | L1476 | `CareBridge-1.1-Project.zip` | Pending individual verification |
| CB10-1003 | L1478 | Include: | Pending individual verification |
| CB10-1004 | L1480 | - Complete Flutter source | Pending individual verification |
| CB10-1005 | L1481 | - Android platform source | Pending individual verification |
| CB10-1006 | L1482 | - Django REST Framework backend | Pending individual verification |
| CB10-1007 | L1483 | - Laboratory module | Pending individual verification |
| CB10-1008 | L1484 | - Existing pharmacy module | Pending individual verification |
| CB10-1009 | L1485 | - Existing hospital functionality | Pending individual verification |
| CB10-1010 | L1486 | - PostgreSQL migrations | Pending individual verification |
| CB10-1011 | L1487 | - Configuration examples | Pending individual verification |
| CB10-1012 | L1488 | - Compiled Flutter Web build when available | Pending individual verification |
| CB10-1013 | L1489 | - Test suite | Pending individual verification |
| CB10-1014 | L1490 | - Updated documentation | Pending individual verification |
| CB10-1015 | L1491 | - Project launcher and deployment instructions | Pending individual verification |
| CB10-1016 | L1493 | Do not include real credentials, production secrets or actual patient data. | Pending individual verification |
| CB10-1017 | L1495 | ### Artifact 2 | Pending individual verification |
| CB10-1018 | L1497 | `CareBridge-1.1-Android-Debug.apk` | Pending individual verification |
| CB10-1019 | L1499 | Provide this separately if the Android build succeeds. | Pending individual verification |
| CB10-1020 | L1501 | Do not create an empty placeholder. | Pending individual verification |
| CB10-1021 | L1503 | ### Artifact 3 | Pending individual verification |
| CB10-1022 | L1505 | `CareBridge-1.1-Test-Report.md` | Pending individual verification |
| CB10-1023 | L1507 | Document: | Pending individual verification |
| CB10-1024 | L1509 | - Backend tests | Pending individual verification |
| CB10-1025 | L1510 | - Flutter tests | Pending individual verification |
| CB10-1026 | L1511 | - Web build results | Pending individual verification |
| CB10-1027 | L1512 | - Android build results | Pending individual verification |
| CB10-1028 | L1513 | - Browser test results | Pending individual verification |
| CB10-1029 | L1514 | - Migration tests | Pending individual verification |
| CB10-1030 | L1515 | - Performance tests | Pending individual verification |
| CB10-1031 | L1516 | - Skipped tests | Pending individual verification |
| CB10-1032 | L1517 | - Known defects | Pending individual verification |
| CB10-1033 | L1518 | - Clinical safety limitations | Pending individual verification |
| CB10-1034 | L1519 | - Required future physical-phone tests | Pending individual verification |
| CB10-1035 | L1521 | ### Artifact 4 | Pending individual verification |
| CB10-1036 | L1523 | `CareBridge-1.1-Release-Notes.md` | Pending individual verification |
| CB10-1037 | L1525 | Describe: | Pending individual verification |
| CB10-1038 | L1527 | - New laboratory features | Pending individual verification |
| CB10-1039 | L1528 | - Hospital and pharmacy compatibility | Pending individual verification |
| CB10-1040 | L1529 | - Database migrations | Pending individual verification |
| CB10-1041 | L1530 | - UI changes | Pending individual verification |
| CB10-1042 | L1531 | - Permission changes | Pending individual verification |
| CB10-1043 | L1532 | - API changes | Pending individual verification |
| CB10-1044 | L1533 | - Known limitations | Pending individual verification |
| CB10-1045 | L1535 | Ensure the project ZIP passes integrity and independent extraction checks. | Pending individual verification |
| CB10-1046 | L1537 | Provide actual downloadable files only when successfully generated. | Pending individual verification |
| CB10-1047 | L1541 | # PHASE 27 — DOCUMENTATION AND FINAL AUDIT | Pending individual verification |
| CB10-1048 | L1543 | Create or update: | Pending individual verification |
| CB10-1049 | L1545 | - docs/CAREBRIDGE_1_1_RELEASE_NOTES.md | Pending individual verification |
| CB10-1050 | L1546 | - docs/CAREBRIDGE_1_1_AUDIT.md | Pending individual verification |
| CB10-1051 | L1547 | - docs/CAREBRIDGE_1_1_ROADMAP.md | Pending individual verification |
| CB10-1052 | L1548 | - docs/CAREBRIDGE_1_1_TASKS.md | Pending individual verification |
| CB10-1053 | L1549 | - docs/LABORATORY_ARCHITECTURE.md | Pending individual verification |
| CB10-1054 | L1550 | - docs/LABORATORY_DATABASE_DESIGN.md | Pending individual verification |
| CB10-1055 | L1551 | - docs/LABORATORY_API_DOCUMENTATION.md | Pending individual verification |
| CB10-1056 | L1552 | - docs/LABORATORY_PERMISSIONS.md | Pending individual verification |
| CB10-1057 | L1553 | - docs/LABORATORY_QUALITY_CONTROL.md | Pending individual verification |
| CB10-1058 | L1554 | - docs/LABORATORY_CRITICAL_RESULT_POLICY.md | Pending individual verification |
| CB10-1059 | L1555 | - docs/LABORATORY_REPORTS.md | Pending individual verification |
| CB10-1060 | L1556 | - docs/SECURITY_REVIEW.md | Pending individual verification |
| CB10-1061 | L1557 | - docs/TEST_RESULTS.md | Pending individual verification |
| CB10-1062 | L1558 | - docs/MIGRATION_VERIFICATION.md | Pending individual verification |
| CB10-1063 | L1559 | - docs/ANDROID_BUILD_STATUS.md | Pending individual verification |
| CB10-1064 | L1560 | - docs/KNOWN_LIMITATIONS.md | Pending individual verification |
| CB10-1065 | L1561 | - docs/CLINICAL_VALIDATION_REQUIRED.md | Pending individual verification |
| CB10-1066 | L1563 | Explain which features are: | Pending individual verification |
| CB10-1067 | L1565 | - Implemented | Pending individual verification |
| CB10-1068 | L1566 | - Tested | Pending individual verification |
| CB10-1069 | L1567 | - Partially implemented | Pending individual verification |
| CB10-1070 | L1568 | - Blocked | Pending individual verification |
| CB10-1071 | L1569 | - Pending hardware testing | Pending individual verification |
| CB10-1072 | L1570 | - Pending professional clinical validation | Pending individual verification |
| CB10-1073 | L1572 | Do not mark an incomplete workflow as complete. | Pending individual verification |
| CB10-1074 | L1574 | Do not claim compliance, accreditation, or production clinical readiness without independent evidence. | Pending individual verification |
| CB10-1075 | L1578 | # 28. GLOBAL PROFESSIONAL STANDARDS | Pending individual verification |
| CB10-1076 | L1580 | Use these references as design guidance: | Pending individual verification |
| CB10-1077 | L1582 | - WHO Laboratory Quality Management System handbook | Pending individual verification |
| CB10-1078 | L1583 | - ISO 15189:2022 medical laboratory quality and competence principles | Pending individual verification |
| CB10-1079 | L1584 | - HL7 FHIR R4 diagnostics resources | Pending individual verification |
| CB10-1080 | L1585 | - OWASP ASVS | Pending individual verification |
| CB10-1081 | L1586 | - WCAG 2.2 AA | Pending individual verification |
| CB10-1082 | L1587 | - Established healthcare privacy and audit-control practices | Pending individual verification |
| CB10-1083 | L1589 | These references guide architecture and validation planning. | Pending individual verification |
| CB10-1084 | L1591 | They do not automatically confer standards compliance or clinical accreditation. | Pending individual verification |
| CB10-1085 | L1593 | All laboratory-specific clinical rules, result reference intervals, critical thresholds and report approval policies require qualified laboratory-professional review before real use. | Pending individual verification |
| CB10-1086 | L1597 | # 29. CRITICAL CODING RULES | Pending individual verification |
| CB10-1087 | L1599 | Follow every rule below. | Pending individual verification |
| CB10-1088 | L1601 | 1. Preserve the original CareBridge 1.0.1. | Pending individual verification |
| CB10-1089 | L1602 | 2. Develop only inside the new CareBridge 1.1 working copy. | Pending individual verification |
| CB10-1090 | L1603 | 3. Keep Flutter Web, Dart, Django REST Framework and PostgreSQL. | Pending individual verification |
| CB10-1091 | L1604 | 4. Do not duplicate existing patient or doctor models. | Pending individual verification |
| CB10-1092 | L1605 | 5. Preserve existing appointment functionality. | Pending individual verification |
| CB10-1093 | L1606 | 6. Preserve existing pharmacy functionality. | Pending individual verification |
| CB10-1094 | L1607 | 7. Preserve existing permissions unless safely extended. | Pending individual verification |
| CB10-1095 | L1608 | 8. Add the laboratory as an integrated module. | Pending individual verification |
| CB10-1096 | L1609 | 9. Avoid destructive migrations. | Pending individual verification |
| CB10-1097 | L1610 | 10. Use genuine backend APIs. | Pending individual verification |
| CB10-1098 | L1611 | 11. Do not create fake dashboard actions. | Pending individual verification |
| CB10-1099 | L1612 | 12. Use reusable Flutter components. | Pending individual verification |
| CB10-1100 | L1613 | 13. Keep styling consistent across the hospital. | Pending individual verification |
| CB10-1101 | L1614 | 14. Validate all submitted data. | Pending individual verification |
| CB10-1102 | L1615 | 15. Enforce authorization on the backend. | Pending individual verification |
| CB10-1103 | L1616 | 16. Record sensitive operations in audit logs. | Pending individual verification |
| CB10-1104 | L1617 | 17. Protect laboratory reports. | Pending individual verification |
| CB10-1105 | L1618 | 18. Keep signed report revisions. | Pending individual verification |
| CB10-1106 | L1619 | 19. Prevent duplicate specimen accession identifiers. | Pending individual verification |
| CB10-1107 | L1620 | 20. Prevent unauthorized report approval. | Pending individual verification |
| CB10-1108 | L1621 | 21. Never invent medical result validation. | Pending individual verification |
| CB10-1109 | L1622 | 22. Use synthetic patient and clinical data only. | Pending individual verification |
| CB10-1110 | L1623 | 23. Add focused automated tests. | Pending individual verification |
| CB10-1111 | L1624 | 24. Run available test suites. | Pending individual verification |
| CB10-1112 | L1625 | 25. Fix verified failures. | Pending individual verification |
| CB10-1113 | L1626 | 26. Record exact test outcomes. | Pending individual verification |
| CB10-1114 | L1627 | 27. Preserve documentation. | Pending individual verification |
| CB10-1115 | L1628 | 28. Do not claim physical Android testing without a device. | Pending individual verification |
| CB10-1116 | L1629 | 29. Do not create fake APK files. | Pending individual verification |
| CB10-1117 | L1630 | 30. Do not mark incomplete tasks as completed. | Pending individual verification |
| CB10-1118 | L1631 | 31. Work through implementation phases in dependency order. | Pending individual verification |
| CB10-1119 | L1632 | 32. Keep recoverable progress checkpoints. | Pending individual verification |
| CB10-1120 | L1633 | 33. Avoid unnecessary changes outside the laboratory integration scope. | Pending individual verification |
| CB10-1121 | L1634 | 34. Disclose missing external integrations and clinical requirements. | Pending individual verification |
| CB10-1122 | L1635 | 35. Produce the final deliverables when possible. | Pending individual verification |
| CB10-1123 | L1639 | # 30. REQUIRED ACCEPTANCE CRITERIA | Pending individual verification |
| CB10-1124 | L1641 | CareBridge 1.1 is software-complete for the planned synthetic laboratory milestone only when: | Pending individual verification |
| CB10-1125 | L1643 | - The original CareBridge 1.0.1 is preserved. | Pending individual verification |
| CB10-1126 | L1644 | - The new project clearly identifies itself as CareBridge 1.1. | Pending individual verification |
| CB10-1127 | L1645 | - Existing hospital modules remain functional. | Pending individual verification |
| CB10-1128 | L1646 | - Existing pharmacy workflows remain functional. | Pending individual verification |
| CB10-1129 | L1647 | - Laboratory database models and migrations are implemented. | Pending individual verification |
| CB10-1130 | L1648 | - Laboratory permissions are enforced. | Pending individual verification |
| CB10-1131 | L1649 | - Doctors can submit authorized laboratory orders. | Pending individual verification |
| CB10-1132 | L1650 | - Specimens can be collected and tracked. | Pending individual verification |
| CB10-1133 | L1651 | - Technicians can enter permitted results. | Pending individual verification |
| CB10-1134 | L1652 | - Reviewers can approve results. | Pending individual verification |
| CB10-1135 | L1653 | - Patients can access only officially released reports. | Pending individual verification |
| CB10-1136 | L1654 | - Report amendments preserve history. | Pending individual verification |
| CB10-1137 | L1655 | - Critical-result notification workflows record acknowledgements correctly. | Pending individual verification |
| CB10-1138 | L1656 | - Quality-control status affects release according to configured policy. | Pending individual verification |
| CB10-1139 | L1657 | - Multi-campus permissions are enforced. | Pending individual verification |
| CB10-1140 | L1658 | - Laboratory Flutter screens are functional. | Pending individual verification |
| CB10-1141 | L1659 | - Django REST APIs are connected to the frontend. | Pending individual verification |
| CB10-1142 | L1660 | - Database migration tests pass where the environment permits. | Pending individual verification |
| CB10-1143 | L1661 | - Relevant backend and Flutter tests pass. | Pending individual verification |
| CB10-1144 | L1662 | - Web build succeeds when tools are available. | Pending individual verification |
| CB10-1145 | L1663 | - Android source remains compatible. | Pending individual verification |
| CB10-1146 | L1664 | - Release documentation is accurate. | Pending individual verification |
| CB10-1147 | L1665 | - Remaining clinical validation tasks are identified. | Pending individual verification |
| CB10-1148 | L1667 | If any acceptance criterion is unverified, record it explicitly. | Pending individual verification |
| CB10-1149 | L1669 | Do not claim complete international hospital equivalence or clinical deployment readiness. | Pending individual verification |
| CB10-1150 | L1673 | # 31. EXECUTION AND PROGRESS REPORTING | Pending individual verification |
| CB10-1151 | L1675 | Begin implementing immediately. | Pending individual verification |
| CB10-1152 | L1677 | Do not produce only an architecture proposal or static UI mockup. | Pending individual verification |
| CB10-1153 | L1679 | After each phase: | Pending individual verification |
| CB10-1154 | L1681 | 1. Summarize the actual code changes. | Pending individual verification |
| CB10-1155 | L1682 | 2. Identify affected files. | Pending individual verification |
| CB10-1156 | L1683 | 3. List new database migrations. | Pending individual verification |
| CB10-1157 | L1684 | 4. Identify new endpoints. | Pending individual verification |
| CB10-1158 | L1685 | 5. Identify new Flutter screens. | Pending individual verification |
| CB10-1159 | L1686 | 6. Report executed tests. | Pending individual verification |
| CB10-1160 | L1687 | 7. Report failures. | Pending individual verification |
| CB10-1161 | L1688 | 8. Fix relevant errors. | Pending individual verification |
| CB10-1162 | L1689 | 9. Update the phase checklist. | Pending individual verification |
| CB10-1163 | L1690 | 10. Continue to the next feasible phase. | Pending individual verification |
| CB10-1164 | L1692 | Do not repeatedly request confirmation for ordinary technical decisions. | Pending individual verification |
| CB10-1165 | L1694 | Make reasonable engineering choices based on existing project conventions. | Pending individual verification |
| CB10-1166 | L1696 | If a complex requirement depends on unavailable clinical policies, physical equipment, external interfaces or legal approval, implement safe infrastructure and synthetic workflows, mark the clinical dependency unresolved, and proceed with independent work. | Pending individual verification |
| CB10-1167 | L1698 | If the Codex session cannot finish every phase, preserve a complete, resumable checklist showing exactly which work is complete, partially complete or pending. | Pending individual verification |
| CB10-1168 | L1700 | Do not misrepresent an unfinished implementation as fully complete. | Pending individual verification |
| CB10-1169 | L1704 | # 32. FINAL MASTER INSTRUCTION | Pending individual verification |
| CB10-1170 | L1706 | **START BUILDING CAREBRIDGE HOSPITAL 1.1 NOW.** | Pending individual verification |
| CB10-1171 | L1708 | Your immediate sequence is: | Pending individual verification |
| CB10-1172 | L1710 | 1. Inspect the current project. | Pending individual verification |
| CB10-1173 | L1711 | 2. Preserve CareBridge 1.0.1 unchanged. | Pending individual verification |
| CB10-1174 | L1712 | 3. Create a separate CareBridge 1.1 working copy. | Pending individual verification |
| CB10-1175 | L1713 | 4. Update the new version identity. | Pending individual verification |
| CB10-1176 | L1714 | 5. Audit the existing backend, frontend and migrations. | Pending individual verification |
| CB10-1177 | L1715 | 6. Design the integrated laboratory architecture. | Pending individual verification |
| CB10-1178 | L1716 | 7. Implement laboratory database models and API endpoints. | Pending individual verification |
| CB10-1179 | L1717 | 8. Integrate doctor laboratory orders. | Pending individual verification |
| CB10-1180 | L1718 | 9. Implement specimen collection, identification and tracking. | Pending individual verification |
| CB10-1181 | L1719 | 10. Implement technician worklists and result entry. | Pending individual verification |
| CB10-1182 | L1720 | 11. Implement authorized result review and approval. | Pending individual verification |
| CB10-1183 | L1721 | 12. Implement critical-result communication and quality-control workflows. | Pending individual verification |
| CB10-1184 | L1722 | 13. Implement secure laboratory report generation. | Pending individual verification |
| CB10-1185 | L1723 | 14. Integrate patient laboratory result access. | Pending individual verification |
| CB10-1186 | L1724 | 15. Add multi-campus laboratory management and reports. | Pending individual verification |
| CB10-1187 | L1725 | 16. Build professional Flutter interfaces. | Pending individual verification |
| CB10-1188 | L1726 | 17. Run automated and integration tests. | Pending individual verification |
| CB10-1189 | L1727 | 18. Fix regressions. | Pending individual verification |
| CB10-1190 | L1728 | 19. Verify database migration compatibility. | Pending individual verification |
| CB10-1191 | L1729 | 20. Build Flutter Web and Android artifacts when supported. | Pending individual verification |
| CB10-1192 | L1730 | 21. Prepare the complete CareBridge 1.1 project package. | Pending individual verification |
| CB10-1193 | L1731 | 22. Produce accurate release notes and verification reports. | Pending individual verification |
| CB10-1194 | L1733 | Remember: | Pending individual verification |
| CB10-1195 | L1735 | **This is CareBridge Hospital 1.1, NOT CareBridge 1.0.1.** | Pending individual verification |
| CB10-1196 | L1737 | Keep the existing hospital and pharmacy platform intact. | Pending individual verification |
| CB10-1197 | L1739 | The new result must be one integrated hospital application with a professional Laboratory Information System, not a disconnected laboratory demo. | Pending individual verification |
| CB10-1198 | L1741 | Deliver the most complete, testable CareBridge 1.1 implementation supported by the available cloud workspace. | Pending individual verification |
| CB10-1199 | L1743 | **BEGIN THE ACTUAL DEVELOPMENT.** | Pending individual verification |

## CB11 Nursing 1.4.0/CareBridge-1.4-Completion-Prompt.pdf

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB11-0001 | p1.1.1 | CAREBRIDGE HOSPITAL 1.4 / COPYABLE CODEX PROMPT | Pending individual verification |
| CB11-0002 | p1.2.1 | Start from build 30001 | Pending individual verification |
| CB11-0003 | p1.3.1 | Assignment | Pending individual verification |
| CB11-0004 | p1.4.1 | Continue CareBridge Hospital 1.4 Nursing in this workspace. | Pending individual verification |
| CB11-0005 | p1.4.2 | Extract the build 30001 ZIP to a new directory. | Pending individual verification |
| CB11-0006 | p1.4.3 | Record its SHA-256, preserve it and prior releases, and checkpoint before each migration. | Pending individual verification |
| CB11-0007 | p1.4.4 | Use fictional records only. | Pending individual verification |
| CB11-0008 | p1.4.5 | Keep Flutter, Riverpod, GoRouter, Dio, Django REST Framework and PostgreSQL. | Pending individual verification |
| CB11-0009 | p1.4.6 | Implement and test each remaining milestone. | Pending individual verification |
| CB11-0010 | p1.5.1 | Establish the baseline | Pending individual verification |
| CB11-0011 | p1.6.1 | Read BUILD_30001.md, backend/nursing, the nursing tests, the Flutter nursing workspace and docs/openapi.yaml. | Pending individual verification |
| CB11-0012 | p1.6.2 | Reproduce tests on a disposable PostgreSQL database. | Pending individual verification |
| CB11-0013 | p1.6.3 | Run Flutter analysis, widget tests, the Web release build and live Chromium nursing tests. | Pending individual verification |
| CB11-0014 | p1.6.4 | Record commands, environment, counts and failures. | Pending individual verification |
| CB11-0015 | p1.6.5 | Preserve established idempotency and prior API callers. | Pending individual verification |
| CB11-0016 | p1.7.1 | Medication orders and follow-up | Pending individual verification |
| CB11-0017 | p1.8.1 | Retain the explicit finite elapsed-time training courses. | Pending individual verification |
| CB11-0018 | p1.8.2 | For wall-clock recurrence, store the time zone and an explicit policy for skipped or repeated local times. | Pending individual verification |
| CB11-0019 | p1.8.3 | Test DST boundaries, holds, discontinuation and revised schedules. | Pending individual verification |
| CB11-0020 | p1.8.4 | Gate PRN eligibility, limits, partial-dose accounting, waste and delayed-dose follow-up on approved structured rules. | Pending individual verification |
| CB11-0021 | p1.8.5 | Never infer directions from free text or create an automatic repeat dose. | Pending individual verification |
| CB11-0022 | p1.9.1 | Bedside acceptance | Pending individual verification |
| CB11-0023 | p1.10.1 | Open a selected patient and due dose. | Pending individual verification |
| CB11-0024 | p1.10.2 | Display identity, allergies, medicine, dose, route, scheduled time and selected lot. | Pending individual verification |
| CB11-0025 | p1.10.3 | Require an explicit outcome. | Pending individual verification |
| CB11-0026 | p1.10.4 | Test authentication expiry, transfer, missing supply, reversed dispenses, stale verification, duplicate submit, second checker and a lost response. | Pending individual verification |
| CB11-0027 | p1.10.5 | Retain actual and recorded times. | Pending individual verification |
| CB11-0028 | p1.10.6 | Display corrections wherever outcomes are counted. | Pending individual verification |
| CB11-0029 | p1.11.1 | Synthetic integration and local acceptance 1 / 3 | Pending individual verification |
| CB11-0030 | p2.1.1 | CAREBRIDGE HOSPITAL 1.4 / COPYABLE CODEX PROMPT | Pending individual verification |
| CB11-0031 | p2.2.1 | Complete the software workflows | Pending individual verification |
| CB11-0032 | p2.3.1 | Workforce | Pending individual verification |
| CB11-0033 | p2.4.1 | Extend the existing user and profile records with date-bounded campus appointments, qualification and training history, eligibility and availability. | Pending individual verification |
| CB11-0034 | p2.4.2 | Add requested, accepted and manager-approved swaps. | Pending individual verification |
| CB11-0035 | p2.4.3 | Recheck both shifts under lock. | Pending individual verification |
| CB11-0036 | p2.4.4 | Implement rotations, overtime and a published shift calendar with local dates. | Pending individual verification |
| CB11-0037 | p2.4.5 | Preserve history when policies or attendance change. | Pending individual verification |
| CB11-0038 | p2.5.1 | Nursing documentation | Pending individual verification |
| CB11-0039 | p2.6.1 | Build a shift-level dashboard across assigned patients with due doses, open tasks, handovers, alerts, transfers and discharge work. | Pending individual verification |
| CB11-0040 | p2.6.2 | Extend linked plan tasks with priority, escalation and review. | Pending individual verification |
| CB11-0041 | p2.6.3 | Add traceable handover drafts and amendments. | Pending individual verification |
| CB11-0042 | p2.6.4 | Preserve finalized assessments, observation authors, measurement times and original EHR notes. | Pending individual verification |
| CB11-0043 | p2.7.1 | Reporting and safety | Pending individual verification |
| CB11-0044 | p2.8.1 | Add structured incident categories and dated corrective actions. | Pending individual verification |
| CB11-0045 | p2.8.2 | Define denominators, effective time, documentation time, correction handling and local date boundaries for each report. | Pending individual verification |
| CB11-0046 | p2.8.3 | Include historical coverage using the policy and assignment effective at the time. | Pending individual verification |
| CB11-0047 | p2.8.4 | Measure privacy-preserving multi-campus reports. | Pending individual verification |
| CB11-0048 | p2.8.5 | Record delivery attempts, confirmations, acknowledgements and escalations separately. | Pending individual verification |
| CB11-0049 | p2.9.1 | Interoperability | Pending individual verification |
| CB11-0050 | p2.10.1 | Use an independent merge copy for the real LIS. | Pending individual verification |
| CB11-0051 | p2.10.2 | Inspect both migration graphs and identity, campus, encounter and release permissions. | Pending individual verification |
| CB11-0052 | p2.10.3 | Test released, corrected, withdrawn and unauthorized results. | Pending individual verification |
| CB11-0053 | p2.10.4 | Add FHIR R4 exchange only for supported resources. | Pending individual verification |
| CB11-0054 | p2.10.5 | Validate payloads, identifiers, status mappings and access controls with synthetic fixtures. | Pending individual verification |
| CB11-0055 | p2.10.6 | Test round trips before advertising interoperability. | Pending individual verification |
| CB11-0056 | p2.11.1 | Synthetic integration and local acceptance 2 / 3 | Pending individual verification |
| CB11-0057 | p3.1.1 | CAREBRIDGE HOSPITAL 1.4 / COPYABLE CODEX PROMPT | Pending individual verification |
| CB11-0058 | p3.2.1 | Run local and hardware acceptance | Pending individual verification |
| CB11-0059 | p3.3.1 | Accessibility and scale | Pending individual verification |
| CB11-0060 | p3.4.1 | Exercise keyboard and screen-reader navigation, error recovery and mobile/tablet layouts. | Pending individual verification |
| CB11-0061 | p3.4.2 | Benchmark schedule, worklist, chart, observation, medication command and audit queries on a stated synthetic dataset. | Pending individual verification |
| CB11-0062 | p3.4.3 | Report machine, database version, warm-up, concurrency, timings and failures. | Pending individual verification |
| CB11-0063 | p3.4.4 | Run simultaneous requests and verify committed database outcomes. | Pending individual verification |
| CB11-0064 | p3.5.1 | Android and equipment | Pending individual verification |
| CB11-0065 | p3.6.1 | Check flutter doctor and installed/licensed Android SDK. | Pending individual verification |
| CB11-0066 | p3.6.2 | Build a debug APK only if supported. | Pending individual verification |
| CB11-0067 | p3.6.3 | Use aapt or apkanalyzer and apksigner to verify package ID, version, minimum SDK, ABI and certificate SHA-256. | Pending individual verification |
| CB11-0068 | p3.6.4 | Compare the signer to an actual earlier APK before attempting an in-place upgrade on a disposable device. | Pending individual verification |
| CB11-0069 | p3.6.5 | Record offline behavior, reconnection, session restore and duplicate prevention. | Pending individual verification |
| CB11-0070 | p3.6.6 | Distinguish manual entry, simulated input and physical scanner or monitor events. | Pending individual verification |
| CB11-0071 | p3.7.1 | Clinical and deployment gates | Pending individual verification |
| CB11-0072 | p3.8.1 | Keep restricted workflows disabled until the hospital provides authorized policies, formulary, competency definitions and reviewed clinical instruments. | Pending individual verification |
| CB11-0073 | p3.8.2 | Record policy version, approver and applicable scope. | Pending individual verification |
| CB11-0074 | p3.8.3 | Test device pairing and alert delivery with the actual equipment and authorized destination. | Pending individual verification |
| CB11-0075 | p3.8.4 | Do not claim bedside safety, clinical approval or successful hardware testing from a simulation. | Pending individual verification |
| CB11-0076 | p3.9.1 | Deliverables | Pending individual verification |
| CB11-0077 | p3.10.1 | Rehearse a populated upgrade and restore, compare old rows and run regressions from a clean extraction. | Pending individual verification |
| CB11-0078 | p3.10.2 | Deliver source ZIP, Web build, verified APK if built, SHA-256 hashes, migration evidence, integration notes and a checklist separating implemented, tested, blocked and pending items. | Pending individual verification |
| CB11-0079 | p3.10.3 | Keep the release designated for synthetic integration and local acceptance. | Pending individual verification |
| CB11-0080 | p3.11.1 | Synthetic integration and local acceptance 3 / 3 | Pending individual verification |

## CB12 Rediology, 1.5/CareBridge-1.5-Remaining-Work-Prompt.pdf

| ID | Location | Source statement | Current evidence |
|---|---|---|---|
| CB12-0001 | p1.1.1 | CAREBRIDGE RADIOLOGY / COPYABLE CODEX PROMPT | Pending individual verification |
| CB12-0002 | p1.2.1 | Resume from build 40001 | Pending individual verification |
| CB12-0003 | p1.3.1 | Baseline and scope | Pending individual verification |
| CB12-0004 | p1.4.1 | Continue CareBridge Hospital 1.5 Radiology from CareBridge-1.5-Radiology-40001.zip in a new working directory. | Pending individual verification |
| CB12-0005 | p1.4.2 | Preserve the ZIP and record its checksum. | Pending individual verification |
| CB12-0006 | p1.4.3 | Read BUILD_40001.md before the historical build 40000 reports. | Pending individual verification |
| CB12-0007 | p1.4.4 | Keep Flutter Web and Android, Django REST Framework and PostgreSQL. | Pending individual verification |
| CB12-0008 | p1.4.5 | Use only synthetic images, staff, facilities and patient data. | Pending individual verification |
| CB12-0009 | p1.5.1 | Reproduce the evidence | Pending individual verification |
| CB12-0010 | p1.6.1 | Install the pinned project dependencies, apply migrations to a disposable database, then run Django checks, migration drift checks, pytest, Flutter analysis and widget tests. | Pending individual verification |
| CB12-0011 | p1.6.2 | Build Flutter Web and run the compiled browser tests. | Pending individual verification |
| CB12-0012 | p1.6.3 | Record command, version, fixture, result and failure for every check. | Pending individual verification |
| CB12-0013 | p1.6.4 | Verify that prior hospital, pharmacy, EHR, inpatient and nursing workflows still work. | Pending individual verification |
| CB12-0014 | p1.7.1 | Archive and image acceptance | Pending individual verification |
| CB12-0015 | p1.8.1 | Run a private Orthanc and DICOMweb plugin with a dedicated synthetic campus. | Verified with synthetic campus data and a disposable loopback archive. [Archive evidence](RIS_PACS_DICOM_INTEGRATION.md) |
| CB12-0016 | p1.8.2 | Follow the archive setup in the project. | Verified the documented loopback setup using a per-campus test override. [Setup and result](RIS_PACS_DICOM_INTEGRATION.md) |
| CB12-0017 | p1.8.3 | Reproduce the STOW, identity reconciliation, instance inventory, image retrieval and browser preview. | Passed on the compiled build 50003 Web app with Chrome and Orthanc. [Archive evidence](RIS_PACS_DICOM_INTEGRATION.md) |
| CB12-0018 | p1.8.4 | Test ambiguous identifiers, revoked access, wrong campus, stale session, timeouts and oversized content. | Verified by five archive boundary cases in the 166-test Django regression. [Integration results](INTEGRATION_TEST_RESULTS.md) |
| CB12-0019 | p1.8.5 | Extend pagination beyond 200 instances, add series navigation and multi-frame handling with explicit limits. | Pending individual verification |
| CB12-0020 | p1.9.1 | Scanner and external systems | Pending individual verification |
| CB12-0021 | p1.10.1 | Connect an authorized test modality using its conformance statement, AE titles and configured endpoint. | Pending individual verification |
| CB12-0022 | p1.10.2 | Validate worklist query, scheduled procedure steps, cancellation, arrival, UID ownership and reconciliation after resend. | Pending individual verification |
| CB12-0023 | p1.10.3 | Record the actual device or simulator used. | Pending individual verification |
| CB12-0024 | p1.10.4 | Keep diagnostic viewing, clinical suitability and hardware acceptance pending until reviewed. | Pending individual verification |
| CB12-0025 | p1.11.1 | Copy all three pages into Codex when continuing local acceptance. 1 / 3 | Pending individual verification |
| CB12-0026 | p2.1.1 | CAREBRIDGE RADIOLOGY / COPYABLE CODEX PROMPT | Pending individual verification |
| CB12-0027 | p2.2.1 | Complete clinical and operational workflows | Pending individual verification |
| CB12-0028 | p2.3.1 | Orders, rooms and workforce | Pending individual verification |
| CB12-0029 | p2.4.1 | Preserve structured clinical questions, clarification, rejection and waitlisting. | Pending individual verification |
| CB12-0030 | p2.4.2 | Add a revisioned calendar with timezone and daylight-saving tests, distinct room assets, service logs, staff availability and multi-campus appointments. | Pending individual verification |
| CB12-0031 | p2.4.3 | Require a policy for waitlist prioritization and reassignment. | Pending individual verification |
| CB12-0032 | p2.4.4 | Recheck scanner, room, staff and patient conflicts in a single transaction. | Pending individual verification |
| CB12-0033 | p2.5.1 | Screening and reports | Pending individual verification |
| CB12-0034 | p2.6.1 | Use reviewed, versioned modality-specific screening and report templates. | Pending individual verification |
| CB12-0035 | p2.6.2 | Record implant/device evidence with its authoritative source, contrast reaction history and approved review. | Pending individual verification |
| CB12-0036 | p2.6.3 | Reference authorized LIS releases and actual eMAR administrations only after integrating their real sources. | Pending individual verification |
| CB12-0037 | p2.6.4 | Add independent review, correction-request and entered-in-error actions. | Pending individual verification |
| CB12-0038 | p2.6.5 | Preserve prior report and PDF versions and define what each audience sees during correction. | Pending individual verification |
| CB12-0039 | p2.7.1 | Communications and coordination | Pending individual verification |
| CB12-0040 | p2.8.1 | Connect an authorized synthetic delivery endpoint. | Pending individual verification |
| CB12-0041 | p2.8.2 | Use an outbox with retries, idempotency and redacted logs. | Pending individual verification |
| CB12-0042 | p2.8.3 | Distinguish queued, sent, delivered, clinician-acknowledged and closed. | Pending individual verification |
| CB12-0043 | p2.8.4 | Use the configured deadline to escalate unresolved findings to an authorized recipient. | Pending individual verification |
| CB12-0044 | p2.8.5 | Test duplicate callbacks, outage and acknowledgement during escalation. | Pending individual verification |
| CB12-0045 | p2.8.6 | Link transport and preparation work to real inpatient and nursing assignments. | Pending individual verification |
| CB12-0046 | p2.9.1 | Quality, analytics and interoperability | Pending individual verification |
| CB12-0047 | p2.10.1 | Extend corrective actions with owners, deadlines and closure evidence. | Pending individual verification |
| CB12-0048 | p2.10.2 | Add date-filtered utilization, downtime and identity discrepancy metrics with stated denominators. | Pending individual verification |
| CB12-0049 | p2.10.3 | Validate scoped exports, the generated OpenAPI action contracts and FHIR payloads against a real test receiver. | Pending individual verification |
| CB12-0050 | p2.10.4 | Document any unsupported search or lifecycle behavior. | Pending individual verification |
| CB12-0051 | p2.11.1 | Copy all three pages into Codex when continuing local acceptance. 2 / 3 | Pending individual verification |
| CB12-0052 | p3.1.1 | CAREBRIDGE RADIOLOGY / COPYABLE CODEX PROMPT | Pending individual verification |
| CB12-0053 | p3.2.1 | Verify and package the next increment | Pending individual verification |
| CB12-0054 | p3.3.1 | Browser scenarios | Pending individual verification |
| CB12-0055 | p3.4.1 | Run the complete actor journey through the compiled UI: physician order, scheduler booking, technician screening, reader authorization, completion, archive preview, reporting, release and patient PDF download. | Pending individual verification |
| CB12-0056 | p3.4.2 | Verify PDF content and revision, cross-patient denial, an amendment and gated image access. | Pending individual verification |
| CB12-0057 | p3.4.3 | Repeat with keyboard-only navigation, screen readers, small phones and server failures. | Pending individual verification |
| CB12-0058 | p3.5.1 | Load and upgrade | Pending individual verification |
| CB12-0059 | p3.6.1 | Use stated synthetic campus, order, series and instance counts. | Pending individual verification |
| CB12-0060 | p3.6.2 | Exercise overlapping bookings, report finalization races, simultaneous image reads and stale credential changes. | Pending individual verification |
| CB12-0061 | p3.6.3 | Report median and tail latency, failures and hardware. | Pending individual verification |
| CB12-0062 | p3.6.4 | Back up a populated 40001 database including RIS records. | Pending individual verification |
| CB12-0063 | p3.6.5 | Rehearse upgrade and restore, comparing prior row content and permissions. | Pending individual verification |
| CB12-0064 | p3.7.1 | Android acceptance | Pending individual verification |
| CB12-0065 | p3.8.1 | Check Flutter doctor, installed Android platform, build tools and licenses. | Pending individual verification |
| CB12-0066 | p3.8.2 | Build an ARM64 debug APK only when supported. | Pending individual verification |
| CB12-0067 | p3.8.3 | Verify package ID, version code, minimum SDK, ABI, checksum and certificate against the earlier actual APK. | Pending individual verification |
| CB12-0068 | p3.8.4 | On authorized equipment, test login, secure session restore, network changes, protected report saving and image retrieval. | Pending individual verification |
| CB12-0069 | p3.8.5 | Record emulator and physical-phone results separately. | Pending individual verification |
| CB12-0070 | p3.9.1 | Release decision | Pending individual verification |
| CB12-0071 | p3.10.1 | Deliver a new source ZIP, verified Web build, test report, migration evidence and actual APK if built. | Pending individual verification |
| CB12-0072 | p3.10.2 | Include a table of completed, partial and pending items. | Pending individual verification |
| CB12-0073 | p3.10.3 | Keep secrets, image archives and clinical records out of the ZIP. | Pending individual verification |
| CB12-0074 | p3.10.4 | Treat institutional PACS integration, equipment acceptance and clinical approval as independent sign-offs. | Pending individual verification |
| CB12-0075 | p3.11.1 | Copy all three pages into Codex when continuing local acceptance. 3 / 3 | Pending individual verification |

See [current implementation progress](IMPLEMENTATION_PROGRESS.md) and the [source audit](MASTER_SOURCE_AUDIT.md).
