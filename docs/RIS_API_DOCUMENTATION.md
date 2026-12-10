# Radiology API

Use GET workspace/ for role capabilities and GET {resource}/ for paginated rows beneath /api/v1/radiology/. Filter orders by accession, state, modality or scheduled calendar day. POST actions/{name}/ requires a UUID request_key and all fields shown. Retrying identical input with the same actor and key returns the prior result. Use timezone offsets. Clinical operations require the current order revision. The PDF and FHIR routes are reports/{id}/pdf/ and reports/{id}/fhir/.

| Action | Input fields in addition to request_key |
|---|---|
| procedure | code, name, modality, contrast |
| equipment | department, room, name, modality |
| availability | equipment, available, reason |
| credential | staff, modality, expires |
| revoke | credential, reason |
| request | encounter, procedure, indication, priority |
| schedule | order, revision, equipment, technologist, reader, starts, ends |
| cancel | order, revision, reason |
| arrive | order, revision, patient_identifier |
| screen | order, revision, policy, preparation, mri, contrast, decision |
| authorize-screening | order, revision, policy, decision |
| start | order, revision |
| complete | order, revision, study_uid |
| draft | order, revision, findings, impression |
| finalize | order, revision, confirm |
| release | order, revision |
| amend | order, revision, findings, impression, reason |
| notify | order, revision, message |
| acknowledge | communication |
| communication-step | communication, kind, detail |
| quality-issue | order, revision, category, description |
