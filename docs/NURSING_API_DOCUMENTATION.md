# Nursing REST API

Authenticated GET /api/v1/nursing/workspace/ returns role-specific resources and typed command fields. GET /api/v1/nursing/{resource}/ returns scoped results. GET /api/v1/nursing/chart/{placement}/ requires active duty. POST /api/v1/nursing/actions/{action}/ accepts a stable UUID request_key plus the listed fields. Send timestamps with a UTC offset. Received 201 means a new record, 200 means replay. Keep the same key and payload when retrying a lost response. Stale state or a changed payload under the same key yields 409. Supply the current revision when specified. Validation failures yield 400. Unauthorized or out-of-scope operations return 403 or 404. See docs/openapi.yaml for the general HTTP contracts.

| Action | Required role | Command fields |
|---|---|---|
| profile | admin | nurse, staff_code, title, qualification, supervisor, enabled |
| credential | admin | nurse, competency, reference, expires |
| revoke-credential | admin | credential |
| schedule | ward_manager | ward, nurse, starts, ends, category |
| approve-leave | admin | nurse, starts, ends, reason |
| shift-state | ward_manager | shift, revision, state |
| attendance | nurse | shift, state |
| assign-patient | ward_manager | shift, placement, function |
| end-duty | ward_manager | duty |
| observation | nurse | placement, measurement, value, observed_at, source |
| start-activity | nurse | placement, kind, detail, due |
| update-activity | nurse | activity, revision, detail, state |
| correct-note | nurse | placement, original, detail, reason |
| present-handover | nurse | placement, recipient, summary, outstanding, concerns, follow_up |
| acknowledge-handover | nurse | activity |
| change-order | doctor | order, revision, amount, unit, route, scheduled, reason |
| clarify-order | doctor | placement, prescription, amount, unit, route, scheduled |
| review-order | pharmacist | order, revision, confirm_routine_synthetic |
| stop-order | doctor | order, revision, state |
| verify-dose | nurse | placement, occurrence, patient_identifier, package_identifier, method |
| second-check | nurse | placement, occurrence, verification, patient_identifier, package_identifier, amount, unit, route, scheduled_time |
| record-administration | nurse | placement, occurrence, verification, supply, amount, unit, route, scheduled_time, occurred, confirm, allergy_reviewed |
| record-not-given | nurse | placement, occurrence, status, reason, occurred |
| request-correction | nurse | administration, kind, reason |
| approve-correction | ward_manager | correction |
| staffing-policy | admin | ward, reference, minimum_rest_minutes, maximum_shift_minutes, required_staff, assessment |
| shift-template | ward_manager | ward, name, zone, category |
| schedule-template | ward_manager | template, nurse, starts, ends |
| change-shift | ward_manager | shift, revision, nurse, starts, ends, reason |
| assessment-template | admin | name, version, prompts, policy |
| assess | nurse | placement, template, answers, observed |
| review-incident | ward_manager | activity, revision, state, detail |
| demo-alert-rule | admin | measurement, source_tag, reference |
| alert-step | doctor | alert, step, note |
