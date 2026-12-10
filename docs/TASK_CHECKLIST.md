# Acceptance checklist

See the [current milestone audit and test results](MODERNIZATION_AUDIT.md) for the verified enterprise baseline, campus auditor and recovery changes.

| Item | How to verify |
| --- | --- |
| Local startup | Run the root launcher. Open the homepage and /api/v1/health/. |
| Directory | Search a physician, filter by campus, open the department and an associated profile. |
| Patient booking | Register a fictional patient, choose a future available slot and submit. Inspect the reference in the dashboard. |
| Permissions | Compare another patient's history, two receptionist campuses and a physician's own bookings in the automated API tests. |
| Slot capacity | Run backend/tests/test_concurrent_booking.py against PostgreSQL. |
| Staff review | Use an enrolled receptionist at the matching campus to confirm a request. Reopen the patient dashboard. |
| Identity | Enroll a staff authenticator and test a fresh TOTP, replay rejection and account recovery. |
| Responsive layout | Run the Flutter tests at 375, 768, 1024 and 1440 pixels. |
| Deployment | Check Docker Desktop on Windows, SMTP, certificate renewal, backup/restore and security configuration using a staging domain. |

See the verification reports for executed checks. Real patient data, unreviewed clinical content and clinical decision support remain outside this milestone.
