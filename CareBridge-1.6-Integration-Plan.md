# CareBridge Hospital 1.6 integration plan

| Module | Verified source and boundary |
|---|---|
| EHR 1.2 | ED creates or links one existing EHR Encounter. Structured observations and notes use EHR APIs and revision checks. |
| Pharmacy | Prescribing, dispensing and stock continue in the original pharmacy domain. The ED does not infer administration from an order. A dedicated ED medication journey remains unverified. |
| Nursing 1.4 | ED nursing assignments reuse EHR assignments. Registered nursing competency controls still apply. Inpatient eMAR retains its placement requirements. ED-specific eMAR is pending. |
| Inpatient 1.3 | Requests, reservations and stays remain inpatient-owned. Receiving acknowledgement and physical admission coordinate ED turnover. |
| Radiology 1.5 | Existing RIS accepts eligible encounters and released reports remain in the EHR. ED-specific order-to-result browser acceptance is pending. |
| Laboratory 1.1 | Actual 1.1 LIS source is integrated in the 1.6 copy. An ED clinician creates an encounter-linked LabOrder through the original LIS service. The assigned physician sees specimen statuses, pending critical acknowledgement and current released values in ED detail. Unreleased or in-amendment values are withheld there. Patient report delivery uses the original LIS release rules. Physical analyzers and external LIS interfaces have not been connected. |

Preserve all migration histories. Rehearse future merges on copies with synthetic data and verify patient, campus, encounter and status semantics. Require explicit permissions for released results and preserve original event provenance.

### Independent laboratory line

The input CareBridge-1.1-Project.zip passed archive integrity checking with SHA-256 326d072c2d13622c108475c10ecc5272ce2e6a0ba643e529e2443f44cc2a3894. The lab and hospital lines contain different care.0008 files that both adjust the role choices. The integrated project retains the complete 1.5 care migration history. New care.0011 brings the role choices together. The original laboratory.0001 migration is included byte-for-byte. Laboratory.0002 adds a nullable EHR encounter reference. Outpatient orders remain valid. This upgrade does not combine rows from two separately deployed patient databases. Identity resolution across such deployments needs a separate migration project. Legacy EHR ClinicalOrder laboratory requests and the nursing contract are separate from the new ED-to-LIS order action.
