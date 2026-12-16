# Emergency clinical documentation

Assigned physicians open the existing EHR to record notes, orders, observations, referrals and reviewed results under the existing endpoint rules. Procedure documentation creates an EHR note and an ED event referencing it. Assigned nurses record a nursing note or a vital through the EHR nursing endpoint. ED detail shows the most recent 30 current EHR allergy, vital and nursing entries for this encounter. Wider longitudinal histories and configurable observation task plans remain open.

## Build 50004 resuscitation and safeguarding

A current ED care-team member can start a resuscitation documentation episode, record an observation, intervention, or team update, and document the end. Event times require offsets and are checked against arrival, the episode window, and the recorded sequence. The timeline displays occurrence time, recording time, and the documenting clinician. Addenda point to the original event and retain the original wording. A current physician with active ED duty can still read the timeline and add a clarification after departure through the authorized endpoint.

Safeguarding and special-population notes are stored separately. A current care-team member first needs explicit institutional authorization in `ED_SAFEGUARDING_USERS_JSON`, which maps campus IDs to authorized doctor or nurse user IDs. An empty configuration leaves the workflow disabled. Restricted notes support append-only addenda and audited reads. They stay in the dedicated safeguarding view. Clinical policy, consent, disclosure, and retention approval remain institutional responsibilities. [Clinical validation](CLINICAL_VALIDATION_REQUIRED.md)

## Build 50004 cross-campus ED handovers

`ED_CAMPUS_TRANSFER_ROUTES_JSON` maps source ED unit IDs to authorized destination ED unit IDs. Routes apply between distinct campuses of the same hospital. The sending physician records the transfer decision, selects a named doctor on duty in a configured receiving ED, and documents the handover and outstanding work. The recipient accepts or declines. After acceptance, the receiving doctor verifies the patient reference and name and records the actual source departure time when confirming physical receipt.

Receipt opens a receiving ED visit and encounter, records the source departure and bay turnover, and assigns follow-up on outstanding source diagnostics to the on-duty sending physician. The receiving ED sees the documented handover in the new visit. The source encounter and diagnostics retain their campus and authorship. Routine external facility acceptance continues through the existing external-transfer workflow.

The ward manager's campus comparison requires a configured list of authorized campuses in `ED_COMPARISON_CAMPUSES_JSON`, keyed by manager user ID, and active duty in the manager's home ED. It reports arrival, departure, and triage counts for the previous complete calendar month. Counts below five are suppressed. [Permissions and endpoint details](ED_API_DOCUMENTATION.md)
