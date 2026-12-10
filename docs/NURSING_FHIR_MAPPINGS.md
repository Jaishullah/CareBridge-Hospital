# FHIR R4 design mapping

Patient and staff map conceptually to Patient, Practitioner and PractitionerRole. Placement and assignment relate to Encounter and CareTeam. EHR vitals and plans relate to Observation and CarePlan. Nursing work relates to Task. The prescription, supply event and administration correspond to MedicationRequest, MedicationDispense and MedicationAdministration. EHR allergy entries correspond to AllergyIntolerance. Command receipts and authored history supply potential AuditEvent and Provenance fields. Nursing has no validated FHIR exchange adapter.

Reference: https://hl7.org/fhir/R4/medicationadministration.html
