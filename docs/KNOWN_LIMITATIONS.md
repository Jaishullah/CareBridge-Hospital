# Known limitations

**December 2026 feature freeze.** See the [current verification report](FEATURE_FREEZE.md) for release status, Android versioning and outstanding acceptance checks. Earlier build results below retain their original scope.

This milestone covers outpatient documentation. Hospital admission/transfer/discharge, emergency care policy, break-glass, proxy access, cross-campus coverage, eMAR and diagnostic decision support remain outside the active workflows. Care plans have recorded goals/actions/status and corrections; a separate task scheduler, acknowledged due-date escalation and multidiscipline plan sign-off remain open.

Only the physician's own accessible clinical history is shown. Allergy reviews and medication statements are scoped observations, not a certified complete chart. Source and verification fields are optional for historical compatibility. There is no external terminology service, patient record merge workflow, imaging/binary document viewer, malware scanner or recipient-specific third-party consent policy. Unscheduled encounters support pending/accepted/declined/withdrawn intake and draft/signed documentation; an inpatient lifecycle, hold/resume and transfer are pending.

Non-referral orders are local requests. Laboratory 1.1, external results, report values and service transport remain pending. The protected document workflow accepts bounded plain text. Earlier released revisions can still be read according to their original release setting. Legal retention, retroactive sealing and archival policy require institutional decisions. The application audit trail is not tamper-proof against DB administrators. Long charts, multi-user peak load, broader WCAG review, Android installation and independent clinical verification remain open.


## 11 December 2026 active development checkpoint

The restored Laboratory backend needs current PostgreSQL migration, API and workflow testing. The project-local PostgreSQL connection was verified. The compatible Flutter installation and release builds remain pending. The [master checklist](MASTER_TASK_CHECKLIST.md) tracks outstanding integration and acceptance work.

The subsequent merged Django verification passed 145 tests. The 50001 and Laboratory 6001 migration rehearsals passed the checks documented in the [migration report](MASTER_MIGRATION_REPORT.md). Flutter compilation, full browser acceptance and Android remain outstanding.
