# Android readiness audit

See the [1.0.1 stabilization results and phone checklist](STABILIZATION_AND_PHONE_TEST.md).

See the [current upgrade verification](UPGRADE_VERIFICATION.md) for the latest changes, results and open device checks.

The starting point was the delivered enterprise release with care migration 0006, campus auditors, privileged TOTP, prescriptions, lot inventory, procurement, transfers, audit reports and 32 backend regression tests. Django’s API authenticates database-backed sessions, returns masked CSRF tokens through auth/me and enforces permissions inside its views and services. The previous frontend supplied a browser-relative base URL and relied on browser cookies. It had no Android project.

The Android host now launches the same Flutter entry point, Riverpod providers, GoRouter routes, Material screens and Dio client. The platform wrapper was generated with Flutter 3.38.5. Its package is org.carebridge.hospital, minimum API 24. The launcher icons derive from the existing hospital web icon. Internet access is declared. Android backup is disabled. Debug builds permit cleartext for local development, with API endpoint restrictions in Dart. The main manifest disables cleartext for release.

Native authentication uses Django’s existing session, CSRF token refresh before writes, and staff MFA flow. The native adapter retains only the session and CSRF cookies and sends them exclusively to the selected origin. Redirects are disabled. The Kotlin channel encrypts the cookie jar with a non-exportable Android Keystore AES-GCM key and binds the ciphertext to the origin. Passwords and OTPs are never persisted by this adapter. Expired cookies are omitted. The server enforces session expiry, rotation and revocation. Switching debug endpoints removes the previous cookie jar. The browser continues using its existing cookie path. The health check on server selection and CSRF handshake before writes fail closed on connectivity errors. Protected reads are checked by the server on the actual request.

No backend model, migration, role, pharmacy transaction or clinical rule was changed. All accounts and medicines used for development verification are synthetic.
