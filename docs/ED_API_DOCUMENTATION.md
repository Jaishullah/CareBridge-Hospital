# ED REST API

All paths start at /api/v1/emergency/. GET workspace/ returns allowed units and triage capability. Unit-relative paths are units/{unit}/board/, spaces/, areas/, staff/, inbox/, report/, exceptional-departures/ and visits/{uuid}/. Visit detail contains a paginated ED timeline and recent eligible EHR entries. POST actions/{name}/ uses a UUID request_key and unit. Visit mutations also require visit and revision. A replay returns the original payload. Different input under the same key returns 409. Refer to docs/openapi.yaml for per-action request definitions and emergency/inputs.py for validation.

Actions include arrive, assign-team, triage, move, clean, procedure, prehospital, observation-start, observation-end, handover, escalate, acknowledge, decide, ward-handover, accept-transfer, depart, record-exceptional-departure, link-identity, laboratory-order, correct-decision, discharge-summary, observation-task and complete-task. Browser writes use session CSRF. Keep a request key stable during retries.

### Arrival-cohort metrics

The report accepts optional start and end dates in hospital local time, inclusive. Default is seven calendar days ending today. Maximum is 366 days. Daily and source counts count arrivals. Assessment volume includes reassessments belonging to those arrivals. Mean time to triage uses the first recorded triage event. Decision latency uses the latest effective decision. Length of stay includes departed visits. Completed boarding uses routine departed admission visits with a decision timestamp. Exceptional departures are counted separately by documented type. The reported cohort uses the arrival date. Consultation metrics count sent referrals and the first recorded acceptance or decline. The response-time mean includes only requests with a valid recorded first response. Time units are minutes. Missing endpoint timestamps exclude the interval from its mean. Empty durations are null. Current occupancy and boarding totals are independent of the historical date filter.

### Exceptional departure

`record-exceptional-departure` requires the unit, visit, revision, idempotency key, `kind` (`before-evaluation` or `patient-directed`), `departed_at` and `detail`. It preserves the prior clinical decision and writes an independently timestamped event. The treating physician's `exceptional-departures/` list and ED detail read use the existing unit and patient scope.

### Diagnostic follow-up after departure

Use `offer-result-follow-up`, `accept-result-follow-up` and `close-result-follow-up` for an eligible exceptional departure or a discharge with an open review. The offer records a recipient and detail. The designated physician accepts the current offer by event ID. The current reviewer can read `units/{unit}/result-followups/{visit}/` for the latest released Laboratory and radiology reports for the encounter and close follow-up with a reason. The action endpoint requires the current visit revision and a stable request key. Acceptance grants read-only diagnostic review and leaves original clinical authorship and source acknowledgments in their respective workflows.

### Synthetic ED medication administration

The physician creates an ED-linked prescription and enters the dispensed order into the existing nursing eMAR. The pharmacy ledger records the issue. The ED nursing workflow verifies the patient and package identifiers, presents the existing allergy and dose review, and records administration or non-administration. A required independent check uses a separate named, authorized ED nurse. Corrections use the existing review path and preserve the original event. This functionality requires `NURSING_EMAR_DEMO` and the fictional `TRAIN-EMAR-01` training product.

### Departure corrections

`GET units/{unit}/departures/` shows departures from the treating physician’s current assignments or the on-duty ED manager’s unit. It reports the original event and time, current departure time and type, current visit revision, and the latest correction ID. `correct-departure` records a reason, the original event and latest correction when present, and the corrected occurrence time. Exceptional departures may also correct the documented type. A revisioned event retains the previous facts and provenance. Corrections preserve prior decisions, diagnostic follow-up responsibility and the physical bay turnover event.

### Observation plans and consultations

`observation-plan` records the review time and named member of the active care team during an open observation period. Visit detail includes the current plan plus up to 30 effective EHR readings per measurement in observed-time order. Measurements retain their documented units, authors and source IDs. The server performs no clinical interpretation.

The treating physician can record a response deadline for a sent referral with `consultation-deadline`. After the deadline, `escalate-consultation` may notify a named, duty-granted ED physician. The receiving physician acknowledges the escalation from the ED inbox. The EHR referral keeps its original recipient and response history. The ED request uses the existing visit revision and command receipt.

### Temporary capacity and surge duty

An on-duty ED manager can declare and end temporary capacity and grant and end surge duty. The capacity and surge-staffing directories show active and historical records. A capacity declaration can register temporary bay labels. After capacity expires or ends, those bays cannot receive new patients. Existing placements and normal turnover remain recorded. Surge duty applies to active same-campus doctors and nurses for the recorded period and preserves the original duty expiry. Temporary duty does not grant triage permissions.

The manager report counts daily occupancy at the end of each date in the configured hospital time zone, including carryover visits. Current workload totals report assigned clinicians, unassigned visits, and pending Laboratory items and radiology orders. The workload payload contains aggregate counts.

## Build 50004 ED endpoints

All commands use `POST /api/v1/emergency/actions/{action}/` with the existing command idempotency key.

| Workflow | Commands and reads |
| --- | --- |
| Resuscitation | `resuscitation-start`, `resuscitation-event`, `resuscitation-end`, and `resuscitation-addendum`. Read `units/{unit}/visits/{visit}/resuscitation/` for the paginated timeline and current revision. |
| Restricted documentation | `record-safeguarding` with `category`, `detail`, and optional `original_record`. Read `units/{unit}/visits/{visit}/safeguarding/` with explicit campus authorization and current clinical assignment. |
| Campus transfer | `offer-campus-transfer` uses `receiving_duty` and `detail` with the active origin visit and revision. Use `accept-campus-transfer`, `decline-campus-transfer`, `withdraw-campus-transfer`, or `receive-campus-transfer` against the `transfer` ID. Physical receipt requires `patient_reference`, `patient_name`, and `source_departed_at` including its UTC offset. Read `units/{unit}/campus-transfers/` for the named sending or receiving scope and `units/{unit}/campus-transfer-options/` for configured receiving duties. |
| Campus comparison | Read `units/{unit}/campus-comparison/` for the previous complete calendar month. The manager needs active duty and explicit comparison access within the same hospital. |

All `units/...` paths are under `/api/v1/emergency/`. See [clinical workflows](ED_CLINICAL_WORKFLOWS.md) for configuration and role boundaries.
