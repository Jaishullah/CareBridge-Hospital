# RIS database design

Procedure and Equipment are scoped to campus or department. Credential references an existing staff user and modality. ImagingOrder references one EHR encounter and tracks accession, booking and study UID. Screening and Report retain successive records. Communication, CommunicationStep, QualityIssue and Event preserve the responsible parties and times. Protected foreign keys limit deletion. Unique constraints cover accessions, study UIDs, per-order report versions and command replay. Migrations are care.0010, radiology.0001 and radiology.0002.
