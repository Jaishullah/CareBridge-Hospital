# Permission matrix

| Actor | Read scope | Write scope |
|---|---|---|
| Patient | Own signed visits, own prescriptions, explicitly released document versions and own intake requests | Request or withdraw unscheduled intake, grant/revoke per-encounter export after signing |
| Documenting physician | Own patient relationship at assigned campus. A booked visit also requires assignment to the booking. | Open encounter, save/sign/amend/withdraw entries, create orders, assign/revoke nurses, reconcile, author documents, refer |
| Assigned nurse | Active, unexpired, unrevoked assignments for their current campus and open encounter | Nursing note or quantitative vital against current revision. No signing, general chart read, or medication administration |
| Receiving physician | Minimum referral request and patient identity addressed to them at their campus | Accept, decline or complete that referral |
| Pharmacist, technician, pharmacy manager | Existing role-scoped pharmacy operations | Existing dispensing, review, procurement or inventory permissions. EHR reconciliation is physician-only in this milestone |
| Receptionist | Existing scheduling scope | Booking operations |
| Auditor and administrators | Authorized operational audit metadata and administration according to existing role | No general clinical chart access via EHR APIs |
| Laboratory or emergency user | No special EHR role/grant exposed | Actual Laboratory integration and emergency override remain disabled |

Existing MFA applies to privileged users, including nurses. Ward assignment, substitute physician coverage, proxy/family access, and emergency access require institution-approved eligibility, expiry, notification and retrospective review before implementation. No borrowed account or global bypass is provided.
