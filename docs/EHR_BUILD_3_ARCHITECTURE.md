# CareBridge Hospital 1.2 — outpatient EHR architecture and source audit

## Upload reviewed

The supplied archive has 197 entries. Its SHA-256 is a9a87c7e96e97846b63e3418a0ace10303d3410524952b7cc9727c29ce380cff. The pre-existing compiled Web client and historical QA documents describe the 1.0.1 baseline. The executable source, migrations and tests governed reuse decisions. See EHR_RELEASE.md for this build's evidence.

| Capability | Evidence in 1.0.1 | Behavior in 1.2 |
|---|---|---|
| Patient, clinician, campus and access | Existing. care.User, PatientProfile, Doctor, HospitalLocation, doctor/user association, Django session and CSRF, privileged-factor middleware | Same identities and login. Clinical scope additionally requires the documenting doctor, appointment and campus. A same-campus administrator cannot open a chart. |
| Scheduling and encounter | Partial. Appointment, AppointmentSlot and AppointmentStatusHistory record bookings and status changes | One persistent outpatient encounter per booking, with original slot, opening clinician, timestamps and signing revision. |
| Patient chart and histories | Partial. Account profile and appointment dashboard exist. No visit history of clinical findings | Visit documentation, previous signed encounters, findings across accessible visits and medical/surgical/family/social history entries. |
| Allergies and diagnoses | Missing. Directory specialties describe clinicians, not patients | Substance, reaction, status, condition and diagnostic status. Corrections keep previous values. |
| Vital signs | Missing | Numeric temperature, pulse, oxygen saturation, height and weight, each with one fixed unit. Entry timestamps reflect recording time. |
| Notes, care plan, sign-off | Missing | Typed documentation, goals, actions and follow-up. Draft is private to its author. Signing releases it. After signing, use attributed corrections and addenda. |
| Medication history | Partial. Prescription links to appointment, prescriber, medicine and pharmacy; quantities, actions and reversals exist | Read existing orders and dispensed quantity in scope. Separate patient/caregiver/external statements describe reported medication use. |
| Consent and disclosure | Missing. Sign-in and email verification establish account control | Versioned, encounter-specific patient decisions for local FHIR export. Revocation prevents subsequent exports. It cannot recall an earlier copy. |
| Audit | Partial. care.AuditEvent, prescription actions, inventory ledger, and identity events | Clinical reads, starts, entries, signing, consent and exports use the existing campus audit stream. Changes and their authors also persist in the chart. |
| Interoperability and laboratory | No FHIR endpoint, order accession or clinical laboratory result model in this archive | A bounded, synchronous FHIR collection export. LIS contract proposal only. |

### Baseline implementation surfaces

The Django URL root mounts the care router, pharmacy_ops operations and identity endpoints at /api/v1/. The baseline migration leaves are care.0007, identity.0001 and pharmacy_ops.0001. care.0005 links the pharmacy store branch. The EHR migration introduces only its own three tables. The single shared booking-service edit prevents rescheduling a documented encounter. Existing authentication, stock mutation, procurement, prescription review, dispense/reversal, reporting and admin code continue to own their workflows.

Flutter uses one Dart application for Web and Android. The GoRouter configuration composes account and public routes. The dashboard reads appointment cards through Riverpod. The mobile client uses the native encrypted-session transport and configurable backend address; same-origin Web uses cookies. EHR calls go through the same Dio wrapper, which attaches CSRF and checks for session changes. Clinical text is not added to the Android vault. Existing tests cover patient journeys, booking collisions, identity, campus audit, directory, pharmacy, procurement, reports and reception lookup. Flutter baseline suites cover layout, booking, transport, auth, API errors and pharmacy.

## Design references and decisions

* Bahmni presents a patient dashboard and consultation workspace, with longitudinal history and visit-specific observations. This informed the chart findings and prior-visit navigation alongside encounter documentation. CareBridge currently scopes a doctor's longitudinal view to their own documented visits at their assigned campus. [Bahmni consultation pad](https://bahmni.atlassian.net/wiki/spaces/BAH/pages/5441617957/Consultation%2BPad)
* Epic documents exchange of clinical findings and signed/closed encounter summaries. CareBridge separates appointment completion from signing and patient release. Advanced exchanges and inter-organization identity matching remain outside this release. [Epic clinical exchange](https://open.epic.com/clinical/HL7v2)
* HL7 R4 distinguishes clinical problems, allergies, plans, observations and medication resources. The internal chart uses validated payloads per entry type. Export maps a documented subset into actual resources. [Clinical module](https://hl7.org/fhir/R4/clinicalsummary-module.html) · [Vital signs](https://hl7.org/fhir/R4/observation-vitalsigns.html)
* HL7 treats authorization, consent, audit and provenance as separate concerns. CareBridge keeps role scope, patient disclosure decisions, audit metadata and attributed changes distinct. The export is a collection for a single encounter. [Security and privacy](https://hl7.org/fhir/R4/secpriv-module.html) · [Bundle](https://hl7.org/fhir/R4/bundle.html)

## Persistence and access contract

Encounter.appointment is unique. Encounter.slot preserves the opening assignment; actor is derived from the authenticated user. Entry.fields is stored as PostgreSQL JSONB behind an explicit DRF schema per kind. Entry.corrects has a unique predecessor link. All entries stay accessible within authorized documentation history. Latest findings exclude superseded entries. Separate reports of the same condition are not automatically merged. ExportDecision is an append-only decision stream. Encounter.revision includes consent, clinical edits and signing. Writes lock the appointment then encounter. Competing writes with the same revision return one success and one conflict. No generic entry update/delete endpoint is exposed.

Patients see their signed encounters across campuses and their prescriptions. Doctors see only their own encounter records in the matching campus and prescriptions they issued there. Prescription data is a live view. The EHR has no inventory mutation route. Chart reads are audited with booking ID and campus; visit actions use the encounter UUID. Operational auditors can use existing campus-scoped audit APIs without reading clinical text. Database administrators retain infrastructure privileges. No WORM audit guarantee is made.

## REST API

Base path: `/api/v1/ehr/appointments/{integer-booking-id}/`. Use the authenticated session and CSRF header for all POSTs.

| Method and suffix | Request | Result |
|---|---|---|
| GET base path | none | Patient/campus/doctor, booking reference, can_open, current visit or null, scoped findings, prior signed visit links, prescription history. A patient never receives a draft. |
| POST start/ | {} | 201 plus encounter UUID, or 200 plus the same UUID on retry. Confirmed/completed visit must have reached its scheduled start. |
| POST entries/ | revision, kind, fields; optional corrects and reason together | Validated entry and incremented revision. Correction targets only a current entry of the same kind and visit. |
| POST sign/ | revision | Requires a draft with a note. Releases encounter and increments revision. |
| POST consent/ | revision, granted (boolean) | Patient only, signed visit. Creates a decision and increments revision. |
| POST export/ | {} | Consent-gated application/fhir+json Bundle. Intended for patient or documenting doctor. No automatic transfer to an external service. |

Entry fields are required unless otherwise specified. Exact choices and length limits live in backend/ehr/inputs.py.

| kind | fields |
|---|---|
| history | category (medical, surgical, family, social), subject, detail |
| allergy | substance, reaction, status (active, inactive, refuted) |
| diagnosis | condition, status (provisional, confirmed, resolved) |
| vital | measurement (heart_rate, temperature, weight, height, oxygen_saturation), decimal value |
| note, addendum | subject, detail |
| plan | goal, action, follow_up |
| medication_history | medicine, source (patient, caregiver, external record), status (taking, stopped, unknown) |

For example, POST `{"revision":0,"kind":"note","fields":{"subject":"Synthetic intake","detail":"Training fixture"}}`. The response `{"revision":1}` means the next edit must use revision 1. A 409 asks the caller to reload and review before submitting. A 400 means invalid input, 403 denies the action, and 404 can indicate a record outside the caller's scope. For an ambiguous network outcome reread the chart; the previous revision cannot append the same edit twice.

FHIR uses stable urn:uuid references to Patient, Practitioner, Encounter and the latest versions of applicable Condition, AllergyIntolerance and Observation entries. Observation codes use LOINC and fixed UCUM units. Narrative notes, family history, plans, prescriptions, consent, addenda, audit records and LIS data are excluded from this export. This project has no FHIR import/search server, SMART authorization, terminology service or profile certification.

## Review before wider use

This is a synthetic outpatient development release. Clinical validation, provider cross-cover/delegation, emergency access, chart reconciliation across physicians, purpose-specific consent for outside recipients, formal signatures, restricted notes, record retention, denial monitoring, export delivery security, accessibility and large-chart pagination require additional work. The chart is a scoped collection of recorded facts, not a verified complete patient history. Entry times denote documentation. Delayed observations, blood pressure panels and externally coded diagnoses need their own validation and workflow.
