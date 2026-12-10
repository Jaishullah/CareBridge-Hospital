# Identity and administrator access

Patients register through the Flutter portal. Django issues a server-managed session. The public signup screen creates patient accounts. The initial directory contains fictional physician profiles; linking a physician login to a profile is an administrative action.

Use `py start.py --create-admin`, followed by `py start.py --enroll-mfa USERNAME`, with the same database and .env as the application. Enter the setup key in an authenticator on a trusted device, confirm a six-digit code in the terminal and use the next code to sign in through Flutter. In the container edition use `docker compose exec backend python manage.py` followed by the command instead. Django Admin uses the authenticated browser session. For an authorized recovery, the management command supports `enroll_mfa USERNAME --replace`, which invalidates existing privileged sessions.

Configure staff roles and campus in the administrative interface. Associate a doctor account with its physician profile. Enroll a factor for each privileged account. Test scope using different campus accounts. Use synthetic contact details in development.

The password recovery screen accepts a reset request and a token-bearing link. Set CAREBRIDGE_PUBLIC_ORIGIN to the externally visible origin before enabling real email. CAREBRIDGE_VERIFY_EMAIL=1 enables the optional patient verification requirement. Supply SMTP credentials using environment configuration. Debug console email prints messages to the trusted development terminal; never log such messages in a public or shared production log. Production email delivery and account recovery require a deployment-specific rehearsal.

Keep DJANGO_SECRET_KEY secret and backed up with tightly restricted access. Stored authenticator secrets depend on this key. Rotating or losing it requires a planned factor recovery.
