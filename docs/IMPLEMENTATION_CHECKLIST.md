# Implementation checklist

See the [current milestone audit and test results](MODERNIZATION_AUDIT.md) for the verified enterprise baseline, campus auditor and recovery changes.

Use this together with the release test report. An implemented entry identifies code available for inspection. Its verification status comes from TEST_RESULTS.md.

| Workstream | Implementation evidence | Remaining acceptance work |
| --- | --- | --- |
| Audit and baseline | PROJECT_AUDIT.md describes the earlier archive, role paths and component-level defects | Track issues against the release patients and staff actually receive. |
| Identity and privacy | Django sessions, CSRF, role and campus scoping, authenticator enrollment and object-scoped lookups | Stage real email, account recovery, access reviews and key rotation. |
| Hospital navigation and appointments | Flutter public and account routes, directory filters, appointment lookup and date views, campus scheduling | Perform assistive-technology and clinical-workflow usability studies. |
| Inventory foundation | Lot-level balances, stores, receipts, holds, recalls, counts and movement ledger | Rehearse physical stocktake, recall and disposal procedures. |
| Prescription and dispensing | Encounter-linked orders, authorization, lifecycle history, partial or complete dispensing, selection of a batch, barcode matching and reversal | Validate formulary identifiers, scanned devices, dispensing practice and physical return policy. |
| Purchasing and transfers | Supplier, purchase and transfer models, manager approval, transactional receiving and paired stock movements | Extend to partial supplier deliveries, invoicing and in-transit custody if required. |
| Reporting | Live dashboard and seven paginated report types with campus scope | Define operational targets and test peak-volume reporting. |
| Verification | Pytest and Flutter suites, forward migrations and OpenAPI schema | Read TEST_RESULTS.md for executed checks and unverified scenarios. |
| Future services | Boundaries defined for EHR, lab, radiology, wards, insurance and billing | Design each separately with clinical governance, privacy review and interface specifications. |
