# ED upgrade and restore

Restored a disposable PostgreSQL backup from 1.5 build 40001 and applied the integrated migrations. Content comparisons preserved 5,259 rows across all 97 original CareBridge application tables examined. A separate rehearsal from Laboratory 1.1 preserved 5,300 rows across all 46 original application tables examined. These are separate upgrades. Combining two independently populated live installations would require identity reconciliation and its own validation. The default Django test suite also created a fresh database. Django reported no pending model changes.

The new migration files are care.0011_alter_user_role, emergency.0001_initial, emergency.0002_visit_nursing_assignment, the preserved laboratory.0001_initial and laboratory.0002_laborder_encounter. The table checks include empty tables and compare counts and content digests using the seeded fictional datasets. Production backup recovery was outside this exercise.
