# CareBridge Hospital 1.3 development record

Baseline: frozen 1.2 project, SHA-256 44da33f793f4787a1636c789916c0f44731f9ce8e69f87c17186f29efd42d891. Input passed ZIP CRC. Development uses an independent extraction. Existing 1.2 baseline suites run before source changes.

A. Reuse care.User, Doctor, HospitalLocation and Department; link the existing ehr.Encounter rather than copying a chart. Keep appointments, EHR entries and pharmacy ledgers authoritative.
B. Implement the physical hierarchy and transactionally protected bed assignment/reservation.
C. Link physician-initiated requests to an existing chart. Separate operational approval and placement.
D. Hold the source bed through acceptance and acknowledged handover. Keep a movement history.
E. Separate discharge planning, physician approval, recorded departure, cleaning and inspection.
F. Deliver role-scoped worklists and the bed board in the existing Flutter session.
G/H. Verify with synthetic PostgreSQL, Flutter and browser workflows; inspect fresh extraction and publish artifacts.

## Delivery record

| Milestone | Implementation and inspection points |
|---|---|
| A | Checked frozen source and baseline suites. Reused care, ehr and identity records. |
| B | backend/inpatient/models.py, workflow.py and queries.py implement bed eligibility, reservations, constraints and locked placement. |
| C | Admission requests, decisions and stays are written via inpatient actions. backend/ehr/views.py supplies current inpatient context to the chart. |
| D | Transfer, placement history and handover resources retain the source bed until completion. Ward duties and stay nursing links scope assignments. |
| E | Clinical clearance and administrative departure are separate actions. Turnover and inspection govern bed reuse. |
| F | frontend/lib/features/inpatient/workspace.dart and account dashboard, admin and EHR entry points provide scoped lists, forms, reports and bed board filters. backend/ehr/nursing.py exposes assigned care-plan details. |
| G | backend/tests/test_inpatient.py, backend/tests/browser_inpatient.py and frontend/test/inpatient_test.dart exercise synthetic workflows. Results and gaps appear in INPATIENT_VERIFICATION.md. |
| H | Source and compiled Flutter Web are supplied with the integration plan and verification report. Android SDK unavailable. |

Database changes are care.0009_alter_user_role, inpatient.0001_initial and inpatient.0002_staynurse_wardduty. API wiring lives in backend/config and backend/inpatient/urls.py and views.py. Operational reads include wards, rooms, beds, availability, reservations, admission requests, admissions, assignments, transfers, handovers, discharges, turnover, ward duties, dashboard, reports and audit. The server limits both rows and fields by role and scope.

Reports count physical installed beds including inactive beds. Divide occupied beds by installed beds for installed-capacity occupancy. Generic availability is further restricted by request-specific requirements at placement. Daily admissions use the requested ward and departures use the final ward. Mean length of stay and completed transfer time are expressed in hours.

The requirements review added inpatient.0003_room_maintenance and the room-maintenance command, fixed expired reservation reads and clinical handover timestamps, and completed the tabular bed board. See INPATIENT_REQUIREMENTS_AUDIT.md for the detailed review.
