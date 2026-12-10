# CareBridge Hospital 1.2 • EHR development build 4

**December 2026 feature freeze.** See the [current verification report](FEATURE_FREEZE.md) for release status, Android versioning and outstanding acceptance checks. Earlier build results below retain their original scope.

This is an independent EHR build on the preserved 1.0.1 hospital and pharmacy source, extending the previously verified 1.2 build 3. Flutter package metadata is 1.2.0+4. Laboratory 1.1 remains external.

* Physicians and patients can open booked charts or initiate and accept an unscheduled outpatient consultation. The clinical record has its own patient, physician, facility and UUID.
* Charts support clinical history with source, longitudinal problems, allergy review, paired blood pressure, respiratory rate, effective observation time, note type, care-plan status, revisions, addenda and entered-in-error history.
* Nurses can record notes and vitals during explicit, time-limited assignments. The physician can revoke access; transfer to another campus, expiry or signature also closes the worklist item.
* Medication reconciliation captures a checked snapshot of existing prescription, dispensing and reported-use facts. Conflicting updates require a fresh review.
* Clinicians can create local laboratory, imaging and procedure requests, and route a referral to a named same-campus physician. A recipient can accept, decline or complete the request with minimum-necessary access.
* Private UTF-8 chart documents support release settings, authorized downloads, immutably linked versions and limited multipart .txt uploads through the API. Flutter supports composing and reading text versions.
* The dashboard adds unscheduled visits, referral inbox and nursing worklist. Charts include a searchable paginated timeline, allergy summary and workflow panels. The original Flutter Web/Android session and transport are retained.
* The laboratory header contract has a disconnected provider and synthetic regression fixtures. No specimens, results, external orders, or laboratory tables are fabricated.

Build 4 includes care.0008 and ehr.0002–0006 in addition to the prior migration history. See EHR_TEST_RESULTS.md, EHR_MIGRATION_VERIFICATION.md, KNOWN_LIMITATIONS.md and EHR_LABORATORY_1_1_INTEGRATION.md for evidence and remaining work.
