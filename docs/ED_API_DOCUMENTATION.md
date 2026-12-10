# ED REST API

All paths start at /api/v1/emergency/. GET workspace/ returns allowed units and triage capability. Unit-relative paths are units/{unit}/board/, spaces/, staff/, inbox/, report/ and visits/{uuid}/. Visit detail contains a paginated ED timeline and recent eligible EHR entries. POST actions/{name}/ uses a UUID request_key and unit. Visit mutations also require visit and revision. A replay returns the original payload. Different input under the same key returns 409. Refer to docs/openapi.yaml for per-action request definitions and emergency/inputs.py for validation.

Actions include arrive, assign-team, triage, move, clean, procedure, prehospital, observation-start, observation-end, handover, escalate, acknowledge, decide, ward-handover, accept-transfer, depart link-identity, laboratory-order, correct-decision, discharge-summary, observation-task and complete-task. Browser writes use session CSRF. Keep a request key stable during retries.

### Arrival-cohort metrics

The report accepts optional start and end dates in hospital local time, inclusive. Default is seven calendar days ending today. Maximum is 366 days. Daily and source counts count arrivals. Assessment volume includes reassessments belonging to those arrivals. Mean time to triage uses the first recorded triage event. Decision latency uses the latest effective decision. Length of stay includes departed visits. Completed boarding uses departed admission visits with a decision timestamp. Time units are minutes. Missing endpoint timestamps exclude the interval from its mean. Empty durations are null. Current occupancy and boarding totals are independent of the historical date filter.
