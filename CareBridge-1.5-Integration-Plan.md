# CareBridge Hospital 1.5 integration plan

| Source | Actual integration |
|---|---|
| Hospital, pharmacy and identity | Existing code and migrations retained. RIS reuses users, campus, departments and authenticated sessions. No pharmacy stock or prescription writes. |
| EHR 1.2 | Orders reference actual encounters. Signed and released reports are subject to clinical or patient access checks. |
| Inpatient 1.3 and Nursing 1.4 | Included baseline code. Encounters can be shared. Dedicated transport tasks, ward preparation and nurse-specific imaging notifications remain pending. |
| Laboratory 1.1 | Independent release. No merged lab migrations or renal-result feed. |
| PACS | Synthetic identity contract only. No live scanner, archive or viewer configured. |
| FHIR | Read-only R4 DiagnosticReport JSON route for visible signed versions. No full FHIR server or terminology conformance claim. |

Preserve each archive. Branch from build 40000 for a future merge. Compare actual migration graphs and reconcile permission and role changes. Back up a populated synthetic database and rehearse restoration. Validate encounter, patient and campus identity, released versus withdrawn laboratory results and transfer behavior. Use a separate synthetic PACS to test unavailable, wrong-patient, ambiguous, duplicate, mismatched and successful retrieval. Accept exchange only after authorization checks and end-to-end regression against the combined code. Restore the complete matching database and application backup if a rehearsal fails.
