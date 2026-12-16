# Hardware acceptance

Build 1.6.0+50003, 13 December 2026, Asia/Kabul.

The Android debug APK installed and launched on an Android 14 emulator. The app connected to the disposable CareBridge API and restored its endpoint after restart. ADB reported zero connected targets during the physical-device inventory. Device model, firmware, hospital network configuration, and observed device output remain unrecorded.

| Equipment | Acceptance case with synthetic input | Current evidence |
| --- | --- | --- |
| Android handset | Install the APK on an authorized handset. Exercise sign-in, session restoration, role navigation, a protected report, and reconnect during a retried write. Verify one stored operation, logout, and account revocation. | Emulator startup and endpoint persistence passed. Physical installation and workflow checks are open. |
| Barcode scanner and label printer | Print a specimen label, scan it into the same order, and repeat with an unreadable label, a duplicate scan, and a different order. Confirm traceability from print through custody. | Local Laboratory custody and worklist tests ran with synthetic identifiers. Scanner and printer checks are open. |
| Analyzer and point-of-care device | Reconcile a simulated result to its order and specimen. Verify units, device identifiers, duplicates, rejection, and recovery. Apply the local release process before patient disclosure. | Local released Laboratory exports have test coverage. Instrument transport and result reconciliation with a partner are open. |
| Modality and PACS | Use a synthetic study in the authorized archive to verify identity reconciliation, image availability, access scope, and outage recovery. Confirm any vendor worklist and study transfer contract against the equipment. | See [archive verification](RIS_PACS_DICOM_INTEGRATION.md). Physical modality and vendor acceptance are open. |
| Bedside monitor | Send a synthetic reading with a timestamp and units. Verify patient and encounter assignment, disconnect behavior, and reconciliation on restore. | Existing observation workflows provide local records. A device feed and hardware verification are open. |
| External clinical system and notification endpoint | Verify a synthetic handoff or notification, acknowledgement, duplicate delivery, and retry against the authorized partner endpoint. | [Interoperability status](INTEROPERABILITY_STATUS.md) records the local checks and the remaining partner acceptance. |

For each actual session, record the device model, firmware or software version, connector and test endpoint, configuration reference, timestamp, synthetic input, expected and actual output, errors, reviewer, and disposition. The hospital biomedical or IT owner approves the test inventory and network access. The named clinical owner reviews the observed workflow for each device before activation.
