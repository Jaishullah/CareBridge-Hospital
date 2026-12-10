# CareBridge Hospital 1.4 integration plan

| Source | Package state | Integration boundary |
|---|---|---|
| Hospital and pharmacy | Present | Existing identity, prescription, lot and dispense are authoritative |
| EHR 1.2 | Present | Nurse duty links to existing EHR assignments; notes, observations and plans reuse Entry |
| Inpatient 1.3 | Reviewed source present | Current ward, bed placement, stay, transfer and discharge remain inpatient-owned |
| Laboratory 1.1 | Independent source, unmerged | Typed released-summary contract only; no live result transport |

1. Preserve the shipping releases and select a separate integration working copy. Export a PostgreSQL backup from synthetic staging and rehearse restoring it.
2. Compare the real Laboratory migration graph to the reviewed hospital, identity, EHR, pharmacy and inpatient branches. Resolve parallel migration leaves after comparing the actual operations, shared roles, authentication and settings. Keep historical migrations intact.
3. Map patient, ordering campus, performing campus, encounter and report-version identifiers. Implement the released-summary interface with authorization enforced by both nursing and the LIS. Exercise amended, withdrawn, unreleased and out-of-scope reports.
4. Keep released laboratory data read-only in the nursing chart. Require separate clinical review before enabling critical-result communication. Do not drive automatic medication or care-plan changes from the interface.
5. Test new installs, a populated upgrade, restore, permission regression, transfer, discharge, duplicated commands and pharmacy stock ownership. Compare row content and identity links. Test the compiled Flutter client against the merged backend.
6. Publish a separately versioned integration candidate only after the combined code passes. Roll back a failed rehearsal by restoring the complete pre-upgrade database and matching application package.

Clinical acceptance, Android certificate compatibility, scanner verification and operational readiness remain separate validation activities.
