# Security and operational requirements

The packaged application is a synthetic-data demonstration. Clinical records, prescriptions, investigations, medical images, claims and treatment recommendations require separate governance, data models and access reviews.

## Current design

- Django sessions use an HttpOnly cookie and a one-hour session lifetime. Browser mutations send a masked CSRF token. Same-origin serving supports this flow.
- Public registration produces patient accounts. Appointment querysets restrict patients to their own records, physicians to appointments linked to their profile and receptionists or campus administrators to their own location.
- The booking service checks role, slot availability, deadlines and allowed transitions in the backend. PostgreSQL prevents a second active reservation in the same slot.
- Privileged roles require an enrolled authenticator. Password recovery, verification and MFA enrollment need a tested operator procedure. See IDENTITY.md for enrollment and recovery.
- Booking changes write history, audit and notification records. Application-layer access controls do not protect audit rows from a database owner.
- The development launcher uses loopback addresses and generates secrets. Keep local environment files, database dumps, passwords, OTP seeds and enrollment links outside source control.

## Before any public or clinical deployment

1. Set a controlled domain and serve the entire app over HTTPS. Set `DJANGO_DEBUG=0`, `DJANGO_HTTPS=1`, explicit allowed hosts and trusted origins. Set trusted-proxy forwarding only behind the organization's designated proxy. Confirm HTTPS redirects, cookie flags and HSTS on the deployed origin. Restrict database and backend ingress to their required networks.
2. Configure per-environment secrets, recovery procedures and mail credentials. Exercise email links on the exact public origin and test MFA enrollment, device loss, revocation and account removal. Review who can assign roles or change a campus.
3. Configure request throttling at the proxy and application. Test shared-proxy behavior, registration abuse and reset abuse. Set trusted proxy parameters to the actual network topology.
4. Limit log content, retention and operator access. Instrument latency, error rates, concurrent booking conflicts, database connection use, storage and failed logins. Define escalation thresholds and an owner.
5. Set recovery-time and recovery-point objectives. Schedule encrypted PostgreSQL backups and test restoration, including separate recovery of the keys needed by the identity subsystem. Time a full restore to staging.
6. Test the role matrix with two campuses, two patients and two clinicians. Verify that changing a record ID, date, campus, doctor or status cannot cross the allowed scope. Repeat after any new endpoint or admin permission is introduced.
7. Review declared and transitive dependencies, operating system images, browser headers, form validation, exported data and secrets handling. Run `python manage.py check --deploy` in the target environment. Document evidence against the chosen OWASP ASVS controls and track unresolved findings.
8. Complete independent privacy, accessibility, clinical safety and jurisdiction-specific legal reviews. Set patient-data retention, consent and deletion policies before collecting real information. Obtain written approval from accountable clinical and operational owners before introducing protected medical files.

These checks describe release work. Any certification or conformance decision requires separate evidence and review.

[Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/) · [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) · [OWASP authentication guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## Enterprise pharmacy access

Treat pharmacy manager, technician and pharmacist as independent roles. A campus assignment limits operations. Technicians work with stock and procurement; they cannot read individual prescriptions. Clinical verification and issuing require the pharmacist role. Managers correct issued movements, apply recalls, approve eligible purchase requests from other accounts and accept transfers into their campus. Patients and doctors see only their scoped prescription histories. Clinical notes and patient identifiers do not belong in aggregate operating reports.

Exercise authorization with different users on both transfer endpoints, test duplicate operations, and verify that dispensing never consumes held, recalled or expired stock. A pending transfer can be rejected at acceptance after the underlying stock changes. Keep synthetic identities and simulated barcode values in test environments. Review access to the unrestricted Django administration interface separately from DRF role controls. Define operator access to the database, restore media and logs; application-level audit records alone do not protect against privileged database edits.
