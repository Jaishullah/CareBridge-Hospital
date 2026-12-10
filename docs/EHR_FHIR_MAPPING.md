# FHIR R4 interchange slice

| Source | Export |
|---|---|
| Shared patient account | Patient with encounter-local collection reference and display name |
| Responsible doctor/user | Practitioner |
| Signed booked or unscheduled outpatient encounter | Encounter, ambulatory class, subject, participant and period |
| Encounter diagnosis | Condition with textual diagnosis, clinical and verification status |
| Allergy | AllergyIntolerance with substance, reaction, status and recorded verification |
| Numeric observation | Observation with LOINC code, numeric value, UCUM unit and effective time |
| Paired blood pressure | Observation 85354-9, components 8480-6 and 8462-4, mm[Hg] |

The collection omits withdrawn and superseded entries. A fixed namespace gives stable local references; separate installations must agree a namespace and identifier crosswalk before exchange. The official [FHIR R4 specification](https://hl7.org/fhir/R4/) and [vital-signs definitions](https://hl7.org/fhir/R4/observation-vitalsigns.html) informed these mappings.

Future adapter work includes MedicationRequest, MedicationDispense, MedicationStatement, CarePlan, ServiceRequest, released DiagnosticReport, DocumentReference, Consent, Provenance and AuditEvent. Internal records do not imply these resources are exported. SMART authorization, remote search/import, terminology licensing, implementation-guide profiles and receiver conformance remain unverified.
