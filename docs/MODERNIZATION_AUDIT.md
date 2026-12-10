# CareBridge modernization milestone 1

## Release boundary

Reviewed the delivered enterprise archive, SHA-256 eb99290512a192d57fb9142d49b7b0577e35bfddac4deb6dd6dcd6cb098fedb8. It includes the compiled Flutter web entry point and JavaScript bundle. This audit supersedes the baseline column of PROJECT_AUDIT.md, which describes an earlier pharmacy version. The current full ZIP carries a fresh web build. The smaller source ZIP requires a Flutter build.

## Verification

| Check | Original archive | Updated archive |
| --- | --- | --- |
| PostgreSQL-backed Django tests | 30 passed | 32 passed |
| Flutter tests | 11 passed | 12 passed |
| Directory seed | 100 departments, 624 fictional physicians, 3 campuses | 100 departments, 624 fictional physicians |
| Migration chain | Clean database migrated | Clean database migrated through care.0006_campus_auditor. No pending model changes |
| Database backup | PostgreSQL custom-format dump restored into a separate database. Restored department, physician and campus counts matched | Repeat in deployment with representative data and recovery timing |
| Flutter release bundle | Present in ZIP | Rebuilt for offline web resources |
| OpenAPI | Generated from original source | Regenerated and validated |
| Browser journeys | Earlier report available | No new live-browser or full deployment run in this milestone |

No automated test failed in the final runs. Backend runs emitted an anyio/pytest deprecation warning. The release compiler reported an optional Cupertino font reference. Directed assistive-technology and browser testing remain open.

## Findings and actions

| Area | Evidence in the enterprise source | Decision and remaining work |
| --- | --- | --- |
| Identity and authorization | Privileged sessions require an enrolled TOTP revision. The built-in admin could admit Django staff accounts with model permissions independently of campus scope. | Restricted the built-in console to MFA-authenticated superusers. Added campus auditor selection, read-only audit workspace and API scope tests, including an unassigned auditor. The system administrator assigns the campus. |
| Recovery and audit | Enrollment supported replacement, but operations lacked independent console revocation. | Added idempotent revoke_mfa USERNAME. It removes the enrolled factor transactionally and records one campus event with the target ID. With no factor, the next privileged request invalidates the session. Re-enroll after operator identity verification. Evaluate external immutable logs separately. |
| Scheduling and integrity | Django booking service, active slot uniqueness and concurrent booking tests. Reception searches are scoped. | Next milestone should introduce clinic sessions, exceptions and waitlists, testing simultaneous allocation, cancellation and local-time boundaries. |
| Pharmacy | care/inventory.py, care/pharmacy.py, pharmacy_ops and reporting cover lot eligibility, partial fills, reversals, holds, recalls, procurement and transfer receipt. Transaction and concurrency regressions pass. | Keep these workflows during future migrations. Pharmacist review of dispensing policy, reconciliation and terminology remains necessary. |
| Data and architecture | Flutter/Riverpod and Dio use the Django REST API. PostgreSQL holds identity, appointments, stock and audit history. Existing migration files remain intact. | New migration changes role choices only. Plan synthetic encounter and result-release models before linking to pharmacy and billing. |
| Public and staff experience | Public directory, patient booking and responsive pharmacy tests pass. The new auditor widget test confirms the initial view and excludes management controls. | Test keyboard navigation, screen readers, zoom, translated labels and slow connections. |
| Clinical coverage | Archive lacks integrated encounter charts, laboratory sign-off, imaging reports, admission/bed workflow and billing reconciliation. | Implement and verify each vertical workflow before including it in the released application. |
| Deployment | Compiled archive, server launcher, Compose and reverse-proxy sources present. | Production HTTPS, SMTP, monitoring, sustained load, backup retention, failover, privacy review and clinical validation remain open. |

## Directory measurements

40 sequential warm Django test-client requests per URL, seeded PostgreSQL, first page, single process. Counts include pagination and list queries. Percentiles use nearest rank. Measurements exclude network transport and browser rendering.

| Resource | Matches | SQL statements | Median ms | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| Departments | 100 | 2 | 3.17 | 5.12 |
| Physicians | 624 | 2 | 6.73 | 10.67 |
| Physicians matching cardiology | 32 | 2 | 13.07 | 26.08 |

## Patient-service benchmarks

Mayo Clinic's patient app and Cleveland Clinic's MyChart provide references for connecting appointments and patient information. Shifa's public entry points place doctor discovery and diagnostic reports within reach of patients. These observations inform priorities for result release and portal navigation. Internal hospital architectures were not assessed.

- https://www.mayoclinic.org/apps/mayo-clinic
- https://my.clevelandclinic.org/online-services/mychart
- https://www.shifa.com.pk/home
