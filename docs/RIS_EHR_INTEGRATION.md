# EHR integration

Imaging orders reuse ehr.Encounter and resolve its patient, doctor and campus. The scoped EHR chart API adds radiology_reports for the current encounter. The report reader sees only their assigned cases and doctors see signed reports on their orders. The patient API returns the latest explicitly released version owned by that patient. Patient appointments expose only operational details.
