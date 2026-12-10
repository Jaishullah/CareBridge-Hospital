# Synthetic walkthrough

1. Set up a fictional department, doctor and patient with the existing seed_ehr_training command. If evaluating nursing or handover, create distinct nurse and physician test accounts at the same campus, enroll their privileged MFA, and link the recipient physician's directory record.
2. A doctor opens a confirmed, started appointment in the dashboard. Alternatively a patient uses Unscheduled visits, selects an eligible physician and sends a request. The physician accepts it in their unscheduled queue. No appointment slot is created for this encounter.
3. Verify the patient identifier and campus. Add a sourced history, allergy or explicit allergy review, problem, diagnosis, observations, note and plan. Use Clinical timeline to search headings and compare records across authorized visits.
4. Assign a nurse for a bounded number of hours. The nurse opens Assigned patients and records permitted observations or a progress note. Revoke the assignment and verify it disappears. Completing a pharmacy dispense never creates a nursing administration.
5. Compare reported medicines with the prescription and dispensing history. Record a medication review. If pharmacy data changed, refresh the chart and review again.
6. Create a local order. For a referral, choose a receiving physician when marking it requested. The recipient opens Referral inbox and acknowledges, declines or completes the handover. Destination alone grants no access.
7. Author a clinical text document. Choose clinician-only or release with signed visit. Later edits create a new version and require a reason.
8. Sign a valid clinical note. The patient can review the signed chart and released versions. Post-sign changes use a reasoned correction, addendum or entered-in-error event. The patient can authorize a local FHIR collection and later revoke future exports.
