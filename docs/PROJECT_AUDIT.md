# CareBridge project audit

See the [current milestone audit and test results](MODERNIZATION_AUDIT.md) for the verified enterprise baseline, campus auditor and recovery changes.

## Scope and method

The comparison baseline is the previously delivered CareBridge-Hospital-VSCode.zip with care migrations 0001–0003. The source includes a Flutter Web application, a same-origin Django REST API, identity and care applications, local launcher, PostgreSQL Compose service, reverse proxy, compiled frontend, OpenAPI schema and automated tests. This review used the source, migration definitions, existing test assertions and test runs. Screenshots were used only as evidence of presentation. See TEST_RESULTS.md for the release run.

## Baseline findings and priorities

| Area and source | Classification at baseline | Evidence and action |
| --- | --- | --- |
| Identity and account recovery, backend/identity and care/accounts.py | Implemented and verified; security-critical | Patient signup, session login, CSRF, reset tokens, privileged TOTP replay prevention and revision-based revocation have automated coverage. Preserve these paths and require MFA for new pharmacy roles. Review real mail delivery separately. |
| Campus and role boundaries, care/services.py and care/views.py | Implemented but needing improvement | Patients see personal bookings, doctors see their linked appointments, reception and campus admins see their campus. New stock, order, lookup and reporting endpoints must start from the authorized queryset before filtering or pagination. |
| Public homepage, public.dart and public/* | Implemented but needing improvement | Home, physician and department detail, booking, locations, content and contact are routed. Homepage fetched whole result pages for small previews. Specialty joins could duplicate search results; deep-linked filters and local-day slot selection needed tests. |
| Department and physician data | Implemented and verified | The repeatable seed creates 100 departments and 624 fictional physician profiles across three campuses. Directory scale is a dataset count, not a throughput benchmark. |
| Appointment management | Implemented and verified | Future-slot checks, active-booking uniqueness, row locks, cancellation, confirmation, rescheduling, audit events and patient notifications are implemented. Real concurrent database tests cover competing requests. |
| Reception desk and physician schedule | Broken UI wiring; incomplete contact lookup | The API allowed receptionists to create scoped slots, while the dashboard hid the Schedule section for that role. The original appointment list provided no scoped patient search. Fix the navigation and add paginated search with patient identifiers in the request body. |
| Patient and physician portals | Implemented but needing improvement | Patients manage their appointments and see personal prescriptions. Doctors write orders only for their own eligible visits. Profile, notifications and date-aware availability all require regression coverage after navigation changes. |
| Administrator workspace | Implemented but needing improvement | Directory and content management, operational counts, role assignments and audit listing exist. Audit consistency on writes and user directory query efficiency need improvement. |
| Core pharmacy | Implemented and verified; requiring clinical validation | The four existing pharmacy API groups implement formulary, batches, prescriptions and stock ledger. Tests cover held and expired lots, rollback on shortage, replay, ownership and two concurrent dispensers. The initial release issues full quantities and supports three synthetic medicines. |
| Enterprise dispensing | Missing; security-critical | Partial fills, batch verification, reversals, explicit recall state, prescription lifecycle history and reconciliation require new record types, quantified movements, deterministic locking and scoped tests. |
| Procurement and distribution | Missing | The baseline has a campus foreign key on a stock lot. It has no independent satellite-store identity, supplier, purchase workflow, transfer lifecycle or destination acceptance. Preserve existing lots as central inventory during upgrades. |
| Operational pharmacy reporting | Incomplete | Basic paginated ledger and expiry/hold filters exist. Aggregate alerts, low-stock thresholds and cross-campus summaries require scoped database queries. |
| Accessibility and responsive behavior | Implemented but needing improvement | Original widget tests exercised public layouts at 375, 768, 1024 and 1440 pixels, and pharmacy receipt forms at 375 and 1200. Keyboard, screen-reader, zoom and contrast evaluation still require directed testing. |
| Security and privacy | Security-critical | Original authenticated API replies had no consistent explicit private/no-store policy. Contact searches and report exports need audience limits. Production mail, backups, secret rotation and access reviews remain operator-owned. |
| Reliability and performance | Incomplete | Core paths have pagination, indexes and row locks. Broad directory fetches, global scans and N+1 queries need targeted fixes. Benchmark a representative workload before setting capacity or uptime claims. |
| Clinical and future interfaces | Requiring clinical validation; missing | There is no validated interaction checker, clinical drug knowledge base, EHR, laboratory, imaging, insurance or certified e-prescribing integration. Keep them separate from the synthetic transaction workflow. |

## Implementation order

1. Preserve the pre-upgrade archive and verify the baseline independently of new modifications.
2. Close campus and role access gaps. Validate stock restrictions, review transitions, rollback and retries at database level.
3. Repair public and reception navigation and complete the role-appropriate pharmacy interfaces.
4. Introduce store identity, traceable transactions, procurement, transfers and reconciliations through forward migrations.
5. Add scoped reporting, ledger-backed audit trails and representative end-to-end verification. Publish the updated source with its matching compiled Flutter release.

Each release item, component owner boundary and verification result is recorded in DEVELOPMENT_ROADMAP.md, IMPLEMENTATION_CHECKLIST.md and TEST_RESULTS.md.
