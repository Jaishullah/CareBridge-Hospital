# EHR API • build 4

All paths below start at /api/v1/ehr/. Use Django session authentication and CSRF for POST. The generated docs/openapi.yaml lists the actual paths and request schemas. In this table CONTEXT means appointments/{booking-id}/ for a booked visit, or encounters/{encounter-uuid}/ for an unscheduled visit. The latter requires an existing authorized encounter.

| Endpoint | Contract |
|---|---|
| GET CONTEXT | Identity, current encounter/revision, signed history, findings, allergy review, visible prescriptions and physician medication-snapshot digest. The current visit includes order summaries, document metadata, medication reviews and permitted assignments. |
| POST appointments/{id}/start/ | Open the booked visit once. Repeated starts return its UUID. |
| GET/POST intake/ | Role-scoped paginated queue; patient creation requires doctor, reason and request_key. Retry returns the existing request unless the payload changed. |
| GET intake/doctors/ | Eligible physicians with active doctor login and matching campus. Supports public clinician name search and pagination. |
| POST intake/{id}/decision/ | Accept/decline by addressed physician; withdraw by requesting patient. Acceptance creates the independent encounter. |
| POST CONTEXT entries/, sign/, consent/, export/ | Typed clinical fields plus revision for new entries. Correct with corrects and reason. Sign and consent require current revision. Export checks the current grant. |
| POST CONTEXT entries/{id}/withdraw/ | Revision and reason. Preserves the entry and records the withdrawal. |
| POST CONTEXT timeline/?page=N | Optional kind and q in the JSON body. Pages of 20 stable ordered rows, including correction/withdrawal markers. Search matches supported headings, conditions, medicines, substances or measurement labels. |
| POST CONTEXT orders/ | revision, request_key, kind, priority, destination, request. Replay of identical order content returns the original ID. |
| POST CONTEXT orders/{uuid}/transition/ | revision, target status, reason. A requested referral additionally requires recipient. Locally requested laboratory/imaging/procedure orders have no external dispatch. |
| GET referrals/recipients/, referrals/ | Campus physician selector and minimum-necessary incoming handover list. |
| POST referrals/{uuid}/respond/ | Named recipient acknowledges, declines or completes a referral with a reason. Further chart access requires an independent care relationship. |
| POST CONTEXT medication-reviews/ | revision, snapshot, outcome, explanation. Refuses stale prescription or reported-use snapshots, including changes that do not alter the encounter revision. |
| POST CONTEXT documents/ | revision, title, visibility and either body text or multipart file. One valid UTF-8 .txt attachment with text/plain MIME type at most 16,000 bytes. Revision requires previous and reason. |
| GET CONTEXT documents/{id}/download/ | Scoped, audited text/plain attachment with generated filename and no-store headers. |
| GET CONTEXT available-nurses/; POST CONTEXT nursing/ | Physician selects an eligible same-campus nurse and assigns 1–24 hours using the current revision. |
| POST CONTEXT nursing/{id}/revoke/ | Physician revokes the assignment at the displayed revision. |
| GET nursing/; POST nursing/{id}/record/ | Assigned nurse sees active work only and records a vital or nursing note at the displayed revision. |

Normal failures include 400 for field validation, 403 for ineligible actors, 404 for inaccessible objects and 409 for stale state or invalid transitions. On an ambiguous network outcome reread the relevant queue or encounter before retrying.
