# Remaining milestones in dependency order

1. Review scopes and releases with clinical, nursing and privacy owners. Agree on proxy, emergency access, clinical consent, document sealing and whether cross-campus access is allowed. Preserve denial until explicitly authorized.
2. Receive and fingerprint the actual Laboratory 1.1 archive. Execute EHR_LABORATORY_1_1_INTEGRATION.md against a separate merge workspace; resolve care-role and migration conflicts explicitly.
3. Implement release-authorized report values, amendment and review/follow-up with the real LIS. Exercise duplicate, reordered, withdrawn and delayed reports for both booked and unscheduled encounters.
4. Validate scheduled/inpatient care-plan tasks, inpatient encounter states and handovers with end users before broadening outpatient permissions. Add document quarantine/scanning before admitting binary uploads.
5. Benchmark medication-heavy charts and simultaneous clinician workflows. Run independent accessibility/clinical review and Android emulator plus physical-device tests, including logout, session restoration and mid-write network loss.
6. Establish site operations, restore drills, retention and incident handling, then obtain the responsible institution's deployment decision.
