# Interoperability status

Build 1.6.0+50003, 13 December 2026, Asia/Kabul.

| Interface | Local evidence | Partner acceptance still open |
| --- | --- | --- |
| HL7 FHIR R4 | HL7's published 4.0.1 JSON schema validated the consented EHR bundle, the released Laboratory collection, and four signed Radiology DiagnosticReport cases for DX, CT, MR, and US. The Laboratory test also resolved all reference targets in the collection. | Agree profiles, coding systems, identifier mappings, supported operations, and exchange contracts. Run retrieval or delivery against the authorized partner endpoint, including consent and disclosure boundaries, errors, and retry behavior. |
| Admission, discharge and transfer and ambulance handover | Internal ED departure, result follow-up, and inpatient placement have local workflow tests. | Confirm the partner transport, event definitions, acknowledgements, duplicates, replay, and recovery for electronic handover and ADT. |
| DICOMweb and PACS | See the [archive integration and evidence](RIS_PACS_DICOM_INTEGRATION.md) for the current campus-scoped archive client and its test results. | Confirm vendor authentication, identifier mapping, supported SOP classes and transfer syntaxes, workload and outage handling, modality worklist, and access review. |
| External clinical delivery and notifications | CareBridge has local workflow and notification records. | Verify test endpoint delivery, acknowledgement, queue recovery, revocation, and a synthetic end-to-end journey with the receiving team. |

The FHIR checks establish JSON structure for the exercised exports. Partner profiles, clinical terminology, and transport each require their own evidence. [HL7 FHIR R4 schema downloads](https://hl7.org/fhir/R4/downloads.html)

Record the authorized partner, its test endpoint and interface version, supported profiles or service contract, a credential reference supplied through the approved channel, synthetic identifiers, expected and observed results, and the partner reviewer. See [integration test results](INTEGRATION_TEST_RESULTS.md) and [hardware acceptance](HARDWARE_ACCEPTANCE.md).
