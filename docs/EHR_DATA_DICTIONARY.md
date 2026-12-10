# Clinical data dictionary

| Entity | Identity, content, and lifecycle |
|---|---|
| Encounter | UUID, shared patient/doctor/campus, optional appointment/slot, opening user/time, signed time, integer revision. Outpatient draft becomes signed after a valid clinical note. |
| VisitRequest | Patient, desired physician and campus, bounded reason, retry key, creation time and optional resulting encounter. Patient can withdraw pending requests. The addressed clinician accepts or declines them. |
| Entry | Author, encounter, typed JSONB fields and creation time. A correction identifies one prior entry of the same kind and retains a reason. Documented kinds cover clinical/nursing notes, addenda, histories, problems, allergies and reviews, diagnoses, vital signs, paired blood pressure, medication statements and plans. |
| EntryWithdrawal | Unique reference to original entry, acting physician, reason, timestamp. Retains the original content and excludes it from active findings and FHIR export. |
| ClinicalOrder | UUID, encounter-scoped retry key, clinician, request, destination, priority, type, status and optional receiving physician. Medication orders follow the original pharmacy workflow. |
| OrderEvent | Immutable application event containing order, transition, actor, time and reason. Referrals can progress from requested to accepted and completed, or declined. |
| ClinicalDocument | An immutable version with title, UTF-8 body, SHA-256 digest, release setting, author, encounter and optional predecessor/reason. Earlier versions retain their recorded visibility. |
| MedicationReview | Reviewer, encounter, time, review outcome/explanation, snapshot of visible prescription facts and reported-entry IDs. Review integrity uses a server-computed digest. |
| NursingAssignment | Encounter, nurse, assigning physician, start/expiry and revocation time. Signing the encounter removes it from the nurse's worklist. |
| ExportDecision | Patient actor, signed encounter, grant/revoke flag, recorded time. Most recent decision controls that encounter's FHIR export. |
| care.AuditEvent | Existing actor, action, object ID/type, campus and timestamp. Negative access events record the caller and campus without reproducing submitted chart text. |

Vital values retain numeric precision at validation and in canonical decimal strings within JSONB. Supported units include beats/min, breaths/min, degrees Celsius, percent, cm, kg and mmHg. An optional clinical observation time differs from the database recording time. A blood-pressure panel retains both values. No automatic range diagnosis, substitution or dosing calculation is performed.
