# Backend verification
Executed 27 November 2026 using Python 3.12.14, Django 5.2.19, Django REST Framework 3.17.2, psycopg 3.3.9, pytest 9.2.0 and a real PostgreSQL 16.2 server. All records were fictional.

| Check | Observed result |
| --- | --- |
| Django system check | Passed, 0 issues |
| Migration drift check | No changes detected |
| Generate and validate docs/openapi.yaml | Passed, no schema warnings or errors |
| Migrate a fresh PostgreSQL database and create the rate-limit cache table | Passed |
| Load the directory | 100 departments and 624 physicians |
| pytest API and database suites | **11 passed in 3.29 seconds** (second successful run) |
| Two independent connections competing for one appointment slot | Passed |
| Patient registration, login, logout and CSRF | Passed |
| Reception confirmation, doctor visibility, cross-user and location boundaries | Passed |
| Cancellation, rescheduling, slot release and database uniqueness | Passed |
| Privileged MFA, authenticator replacement, email verification and password recovery | Passed |

To reproduce with a disposable PostgreSQL development database, set DATABASE_URL, DJANGO_SECRET_KEY and DJANGO_DEBUG=1. The test role must be able to create a separate test database. From backend/ with the project virtual environment activated:

```sh
python -m pip install -r requirements-test.txt
python manage.py check
python manage.py migrate --noinput
python manage.py createcachetable
python manage.py seed_demo
python -m pytest -q --tb=short
```

The first attempt launched PostgreSQL and pytest in separate isolated command environments, which produced connection-refused errors before any test ran. Running both in the same environment produced the result above. The suite covers selected workflows and one two-client concurrency case. It does not measure production load or certify clinical use, security or regulatory compliance.

The pharmacy release passed all 15 PostgreSQL tests. Four pharmacy tests cover prescription ownership, campus permissions, receipt and order replay, pharmacist review, batch holds, expired stock, split-lot dispensing by expiry, rollback on shortage, and competing dispensers on independent database connections. The updated schema validated and running the demo seed twice succeeded.
