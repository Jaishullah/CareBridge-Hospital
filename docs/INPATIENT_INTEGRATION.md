# CareBridge Hospital 1.3 — Integration plan

The 1.3 branch builds on the frozen 1.2 EHR and its hospital and pharmacy schema. The separate Laboratory 1.1 archive is available for comparison. Its models, migrations and workflows have yet to be merged or verified together with this release.

## Contracts and ownership

Use the existing care patient/user, doctor, campus, department and appointment identifiers. The admission request references the existing EHR encounter. The stay owns bed movements and operational status. EHR owns clinical documentation and pharmacy owns prescriptions, stock and dispensing. A future laboratory order should carry stable order and patient IDs, campus, requesting practitioner, and optional encounter, stay and appointment references. Enforce that all linked records refer to the same patient and authorized context. Preserve accession identity, result release status and amendment history in Laboratory. The EHR should read only results released to the current viewer.

The inpatient API lives under /api/v1/inpatient/. Read workspace/ for available actions and scoped records, then use actions/{action}/ with a stable UUID request_key. Retry an uncertain write with its original payload and key. Reuse with changed inputs is a conflict. See openapi.yaml for action fields. Future event consumers should deduplicate by source system and event ID, acknowledge delivery, and reconcile failed messages independently of the database transaction.

## Rehearsal and rollback

1. Checkpoint the application, compiled assets, installed migration history, database and protected media for both releases. Verify restoration into isolated PostgreSQL databases. Record existing Android application ID, signing-certificate fingerprint and highest deployed version code for each distribution.
2. Create a third integration copy. Compare both migration graphs, role choices, permissions, identity/MFA settings, API routes, Flutter navigation and generated schema. Both branches contain care.0008_alter_user_role with different role changes. A matching migration name cannot establish matching schema or application state.
3. Design and review a forward reconciliation migration for the union of roles and all dependencies. Preserve already-applied histories and test upgrades separately from both installed branches and from an empty database. Avoid faking migration application. Keep a mapping for any renamed, unapplied branch migration.
4. Link laboratory orders to existing identities with nullable context links first. Backfill only verified associations, enforce authorization on the server, and reject inconsistent links. Exercise cancellation, amendment, access after transfer and patient-facing release with synthetic records.
5. Compare row counts and whole-row digests for pre-existing business tables in each upgrade rehearsal. Run hospital, pharmacy, EHR, inpatient and Laboratory suites, concurrency and browser tests. Review the combined OpenAPI document, clinician access and mobile routes.
6. Build with a version code above every distributed variant and confirm the certificate before testing upgrades on devices. Require independent clinical and privacy acceptance before deployment. If rehearsal fails, stop writers and restore the matching app, database and media checkpoint together. Reconcile any later writes separately before reopening access.

## Prospective interoperability

| Local concept | Candidate HL7 FHIR R4 resource |
|---|---|
| Patient identity, stay, longitudinal episode | Patient, Encounter, EpisodeOfCare |
| Campus, ward, room, bed | Location hierarchy |
| Responsible clinician and assigned nurses | CareTeam |
| Admission request, operational workflow | ServiceRequest, Task |
| Care plan and linked documents | CarePlan, DocumentReference |
| Attribution and access auditing | Provenance, AuditEvent |

A future HL7 v2 interface can map admission, transfer and discharge to A01, A02 and A03. Cancellation messages A11, A12 and A13 require an approved reversal workflow, durable event identity, ordering and acknowledgments. No live ADT feed or inpatient FHIR conformance certification is included. Agree identifiers, profiles, privacy rules and message replay semantics with each receiver before integration testing.

References: https://hl7.org/fhir/R4/encounter.html and https://terminology.hl7.org/7.4.0/ValueSet-v2-0003.html
