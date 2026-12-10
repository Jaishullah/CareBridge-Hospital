# Nursing database relationships

Migrations 0001 and 0002 create workforce, duty, activity, medication and policy records. Additive migration 0003 adds order-revision snapshots and independent checks. New command-generated revisions have snapshots. Pre-existing historical order versions cannot be reconstructed from current values alone. Existing pharmacy events, EHR entries, inpatient placements and user records retain their original keys.

| Model | Fields declared in source |
|---|---|
| Profile | user, staff_code, title, qualification, supervisor, enabled |
| Credential | profile, competency, reference, expires, revoked, verifier |
| Shift | nurse, ward, starts, ends, category, status, revision, attended, left |
| Leave | nurse, starts, ends, reason, approver |
| Duty | shift, link, function |
| Activity | placement, nurse, kind, detail, due, status, revision, entry, recipient, acknowledged, created |
| ActivityEvent | activity, actor, state, detail, created |
| Order | prescription, stay, amount, unit, route, scheduled, author, reviewer, state, revision |
| Occurrence | order, version, due |
| Verification | occurrence, actor, placement, version, matched, method, created |
| Administration | occurrence, placement, actor, verification, version, status, amount, unit, route, reason, supply, occurred, recorded |
| Correction | original, author, reason, kind, reviewer, reviewed, created |
| Receipt | actor, campus, key, fingerprint, action, model, record, created |
| StaffingPolicy | ward, reference, minimum_rest_minutes, maximum_shift_minutes, required_staff, assessment |
| ShiftTemplate | ward, name, zone, category |
| AssessmentTemplate | campus, name, version, prompts, policy |
| AssessmentRecord | activity, template, answers, observed, corrects, reason |
| AlertRule | campus, measurement, source_tag, reference |
| ObservationAlert | rule, observation, physician, status, acknowledged |
| AlertStep | alert, actor, action, note, created |
| OrderRevision | order, version, actor, state, amount, unit, route, scheduled, reason, created |
| IndependentCheck | verification, reviewer, created |
