# Archive contract

backend/radiology/pacs.py defines a server-side archive lookup interface and tests for an unconfigured archive, timeout, missing study, mismatched identity and a unique match. No remote endpoint or credentials are supplied to Flutter. The UI displays PACS disconnected. Live Orthanc, QIDO-RS, WADO-RS, STOW-RS, modality worklist, PACS reconciliation and an authorized image viewer remain pending. Keep signed report access available during an archive outage.

Reference: https://dicom.nema.org/medical/dicom/current/output/html/part18.html
