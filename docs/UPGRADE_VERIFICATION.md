# CareBridge upgrade verification

## Source and deployment

The source baseline was CareBridge-Web-Android.zip from CareBridge-All.zip. It contained the Android host, care migration 0006, the campus auditor, pharmacy_ops and the Android reports. This revision adds care migration 0007 for booking request identity. Apply normal Django migrations before connecting upgraded clients. The archive includes the newly compiled Flutter web release and project sources. Installer measurements are supplied in the accompanying build report.

## Findings and verification

| Entry point | Behavior addressed | Evidence |
|---|---|---|
| Patient booking, any campus | A missing acknowledgement could leave a patient uncertain after the server had booked the slot. The Flutter form reuses a request key for the same submission. The server scopes replay to the patient and checks the original booking. | Real browser booking and API replay returned the same reference. Database tests cover conflicting reschedules, capacity and original ownership. |
| Patient and staff login | An extra session read could make a successful sign-in appear to fail. The client now consumes the acknowledged user. | Flutter acknowledgement test and separate live session tests. |
| Android server or user change | Late responses could cross the previous client lifetime. Retired clients discard delayed data and cookies. An uncertain write gets an explicit recovery message. | Native transport tests cover retirement, untrusted TLS, a lost acknowledgement and reconnecting. |
| Campus auditor | An explicit foreign-campus filter needed a clear denial. | PostgreSQL-backed auditor checks cover assigned scope, foreign requests, missing assignment and read-only access. |
| Small phone navigation | The header had insufficient room for actions under text scaling. A compact drawer exposes navigation and development settings. | Flutter layout tests and compiled browser booking at 390 × 844. |
| Doctor directory | Changed the search query to reduce work on the common path. | Measurements below. Tail latency warrants another run under controlled load. |

## Checks performed

* PostgreSQL-backed Django suite: 36 passed. One pytest dependency deprecation warning. No migration drift. Schema generation and validation ran.
* Flutter analysis: no issues. Flutter test suite: 20 passed. The Flutter web release built. The compiler warned about an optional Cupertino icon font.
* Chromium against the compiled web release and actual Django API: signed in through the same-origin API, activated Flutter semantics, opened a department- and campus-filtered directory, searched by doctor name, opened the profile, selected Request an appointment, chose a slot and submitted the booking using the keyboard. Verified directory filters, booking replay, session reload and logout using same-origin requests.
* Host-side native Dio transport against real Django: patient registration and login, CSRF, session rehydration and logout passed. A staff login required TOTP, permitted auditor reads and denied user administration. Secure storage was substituted in the host test. Device keystore persistence is a separate acceptance check.
* Restored a disposable PostgreSQL custom dump into a second database. Verified 624 doctors, 100 departments and 18 pharmacy lots. This establishes a sample restore only.
* Existing pharmacy tests passed for competing dispensers, partial fills, held/expired lots, recalls, duplicate operations, transfer acceptance, reversal, reconciliation and campus permissions. These checks exercise the API and database.
* No Android device or emulator was attached for installation, TalkBack, software keyboard, system back, rotation, force-stop or pharmacy UI testing.

## Local request measurements

APIClient, synthetic administrator, PostgreSQL, 624 doctors, 100 departments, 35 appointments, 18 lots. One warm-up request counted SQL statements. Thirty sequential requests per endpoint measured elapsed time, median and nearest-rank p95. Both revisions used the same seeded database. The baseline ran first on a shared build host.

| Endpoint | SQL queries before/after | Before p50 / p95 (ms) | After p50 / p95 (ms) |
|---|---|---|---|
| Doctor search for cardiology | 2 / 2 | 19.16 / 26.98 | 10.95 / 50.27 |
| Appointments | 2 / 2 | 15.98 / 38.56 | 6.96 / 30.33 |
| Pharmacy dashboard | 6 / 6 | 17.10 / 50.32 | 8.87 / 10.82 |

Doctor-search median improved and p95 increased in this sample. Shared-host variation affects attribution. These measurements exclude network and rendering time and do not establish concurrent-user capacity.

## Remaining priorities

1. Install on an ARM64 test device with a reachable test API. Check session expiry, user handoff, keystore persistence, MFA, wrong-certificate handling, physical loss of connectivity and a complete pharmacist workflow with fictional stock.
2. Exercise the entire public profile-to-booking path using TalkBack, verify focus recovery after errors, and check long names, large text, keyboard and back navigation on physical devices.
3. Measure directory tail latency over repeated interleaved runs and representative data volumes before making capacity claims. Validate alerting and repeat restore drills including ledger and audit reconciliation.
4. Review production signing and deployment separately. Laboratory and EHR interfaces require agreed data contracts, authorization and clinical-owner validation.
