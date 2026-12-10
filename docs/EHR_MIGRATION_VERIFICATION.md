# Upgrade and restore evidence

On PostgreSQL 16.2, a fresh 1.0.1 database was migrated and seeded with the hospital directory and pharmacy fixtures. An additional synthetic patient, linked physician, completed appointment, booking history and prescription were inserted. Sorted full-row JSON fingerprints were computed separately for each of 32 care, identity and pharmacy_ops tables. Total baseline rows were 5,256. The comparison excludes framework tables and explicitly added EHR tables.

A pg_dump custom-format snapshot restored to a second disposable database. Its 32 fingerprints matched. The restored database followed the direct upgrade path to the latest migrations; the original 32 table fingerprints matched again. Separately, the baseline was upgraded to build 3, a signed synthetic encounter/note was inserted, and build 4 migrations were applied. Patient, clinician and campus were backfilled correctly, original clinical text, signature timestamp and revision survived, and the baseline 32-table comparison matched before new build 4 fixtures were inserted. All tests also run against a fresh test DB.

Recovery requires matching application binaries and a verified database backup. A populated clinical migration should not be reversed on a live database without an approved reconciliation and recovery procedure.
