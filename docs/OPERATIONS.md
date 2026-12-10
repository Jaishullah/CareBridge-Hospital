# Operations guide

## Local containers

The local stack binds its HTTP and PostgreSQL ports to loopback. Run `py start.py --compose` to generate local secrets and build the images. PostgreSQL persists in a named volume across container restarts. The first container build requires access to GitHub, Flutter’s artifact host, pub.dev, PyPI and the container registries. Use `docker compose logs -f backend web` for startup progress. Use `docker compose stop` to stop without removing data.

The native launcher uses the same database container and serves Flutter and Django on one origin at port 8000. The full container stack serves Caddy on port 8080. Choose one running application mode per database.

## HTTPS staging on Linux

Use a staging domain pointing to the host and Docker Compose 2.24.4 or newer. Supply fresh database and Django secrets through a protected environment or .env file with mode 0600. Set HOSPITAL_DOMAIN to your real staging hostname. Caddy handles certificates on ports 80 and 443. The HTTPS override keeps PostgreSQL internal, enables secure session and CSRF cookies and forwards requests to Django. Only the proxy should be able to reach the application process. Persistent volumes hold PostgreSQL, the collected admin assets and Caddy's certificate state. The HTTPS startup applies migrations and does not seed demonstration data automatically.

```sh
docker compose -f compose.yaml -f deploy/compose.https.yaml config --quiet
docker compose -f compose.yaml -f deploy/compose.https.yaml up -d --build
docker compose -f compose.yaml -f deploy/compose.https.yaml exec backend python manage.py check --deploy
```

Configure a reviewed SMTP provider and an HTTPS public origin for password reset and optional email verification. Verify the delivery and reset flow using disposable accounts. Validate redirects, certificate renewal, role boundaries, administrator recovery and the restore procedure against the deployed environment. The Docker/HTTPS configuration requires operator testing before real use.

## Database backup and restore drill

Use a PostgreSQL client compatible with the server major version. Keep database URLs in your process environment. Store backup archives and the application's Django secret in separate, access-controlled backups. The TOTP encryption key is derived from that secret. Losing it requires fresh staff enrollment.

```powershell
pg_dump --format=custom --no-owner --file=carebridge.dump --dbname=$env:DATABASE_URL
pg_restore --list carebridge.dump
# RESTORE_DATABASE_URL must point to a newly created, empty, disposable database.
pg_restore --exit-on-error --single-transaction --no-owner --dbname=$env:RESTORE_DATABASE_URL carebridge.dump
```

Point a separate application instance at the restored database, run migrate/check, compare directory and booking counts, and exercise a fictional login and booking. Do not run a restore over the active database. Set recovery targets, backup retention and restore frequency with the deployment owner.

## Monitoring

Use /api/v1/health/ as a database-backed readiness check. Monitor response latency, elevated server errors, database connections and free storage. Log request IDs, route names and return codes. Restrict access to logs and exclude appointment details, credentials, session cookies and recovery links. Benchmark the intended appointment concurrency and database size on the target infrastructure.
