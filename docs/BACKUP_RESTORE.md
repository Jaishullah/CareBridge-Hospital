# PostgreSQL backup and restore rehearsal

Choose a synthetic source database in the private local cluster. Before applying migrations, retain its matching source commit or archive and create a custom-format PostgreSQL backup. Use a separate empty database for the restore and upgrade rehearsal.

```powershell
pg_dump --host 127.0.0.1 --port 55432 --username carebridge --format custom --file local-rehearsal.dump carebridge_development
createdb --host 127.0.0.1 --port 55432 --username carebridge carebridge_restore
pg_restore --host 127.0.0.1 --port 55432 --username carebridge --exit-on-error --dbname carebridge_restore local-rehearsal.dump
```

Use the PostgreSQL binaries from the system installation or from .carebridge/tools/pgsql/bin in this development workspace. Provide credentials through your local PostgreSQL password provider or the prompt. Keep backup files private.

Confirm the restore with counts and row fingerprints over the original columns and verify active migrations on the restored database. Run Django system checks, migration checks and workflow tests from the matching version. Apply the new migrations to the restored copy, then repeat the checks before using the new state for development. See the [migration evidence](MASTER_MIGRATION_REPORT.md) for the completed 6001 restore rehearsal.
