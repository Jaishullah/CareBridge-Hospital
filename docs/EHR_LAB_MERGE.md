# CareBridge 1.1 Laboratory + 1.2 EHR integration plan

| Evidence stage | Status |
|---|---|
| Independent EHR implementation | Build 4, verified against PostgreSQL and Flutter |
| Interface and synthetic simulation | ehr/laboratory.py defines ReportHeader and the provider boundary. Tests substitute authorized headers for a local laboratory order. |
| Laboratory 1.1 code or migrations imported | Pending external input |
| Live order dispatch, laboratory report carriage or result-release workflow | Pending external input |
| Combined release verified | Pending external input |

EHR owns encounter UUIDs, chart documentation and local order UUIDs. LIS should own accessions, specimen, release, correction and diagnostic values. An authorized report header must match order UUID, encounter UUID, patient account and campus. The consumer selects the newest version; retracted, unreleased, conflicting or mismatched metadata suppresses the report. A patient must independently qualify for the signed chart. In production the provider hook returns no headers in this release. Tests substitute only fictional metadata; no patient result is fabricated.

1. Preserve and checksum the final Laboratory ZIP. Obtain its real migration leaves, model identity strategy, role definitions, release state machine and API schema.
2. Create a third integration copy. Compare both trees with the original 1.0.1. Reconcile changes to care.User roles, the booking service, Flutter dashboard/routes, version code, settings and API registration. The common care leaf was 0007. This branch now has care.0008_alter_user_role and ehr.0006_entry_withdrawal. EHR 0004 also depends on care.0008. Review actual conflicts before creating a Django merge migration; preserve the names and behavior of already-applied migrations.
3. Implement an authenticated LIS adapter. For a booked visit resolve the immutable appointment UUID and clinical UUID. For an unscheduled visit use the clinical UUID and server-derived identities. Across independent databases, build an explicit patient/doctor/campus crosswalk. Reject ambiguous or mismatched identities; never use a name match as authority.
4. Specify idempotency, retries, reference ranges, units, result amendments, release audiences, withdrawals, provenance, error recovery and the record of who reviewed an abnormal result. The build 4 header interface assumes a single versioned report stream per order; extend the key with stable report identity before supporting multiple independent reports per order.
5. Rehearse from fresh install, populated 1.0.1, real 1.1, build 3 and build 4. Verify backup restore, map new FKs, compare existing clinical and pharmacy rows, and retain both branches' audit events. Coordinate separate databases explicitly if they diverged.
6. Run both complete test suites plus duplicate/out-of-order deliveries, cross-campus/other-patient denial, result corrections and retraction, unscheduled visits, signed release, pharmacy regressions, role changes, web and device sessions. Verify actual report review and follow-up with synthetic data.
7. If reconciliation fails, close the integration path, retain event offsets, restore the matched snapshot and binaries, then explicitly reconcile later writes. Declare a combined Laboratory/EHR release only after the source, migrations and end-to-end workflows pass together.
