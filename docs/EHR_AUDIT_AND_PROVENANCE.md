# Provenance and access evidence

The author and recording time are server-assigned. Encounter.sign records the signing time; the responsible physician's identity and current authorized session determine who may sign. Documents retain the creating user, exact UTF-8 text, SHA-256 digest, predecessor, revision reason and release decision. Entry corrections retain the old fields and point to their predecessor. EntryWithdrawal preserves the source and reason while excluding it from current clinical projections.

Successful chart, timeline, intake, referral and nursing queue reads, file downloads, orders, assignment/revocation, document creation, medication reviews, consent/export and clinical writes create operational events. The EHR view base also logs authenticated 403/404 outcomes using the caller as the event object. Denied requests rejected by an upstream proxy or middleware are a separate logging boundary. Audit failure during transactional clinical writes rolls the clinical change back.

The normal clinical API offers no audit-update or delete operation. The database audit table is accessible to sufficiently privileged infrastructure users. Independent append-only retention, session correlation beyond application user identity, operational alerting and legal-signature validation are pending.
