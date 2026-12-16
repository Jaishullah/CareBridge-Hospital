# PostgreSQL migration verification

## 11 December 2026

Verification used PostgreSQL 16.16 on Windows in the workspace's loopback-only development cluster and synthetic databases. Before each upgrade, the source archive and the migration files were checked against their recovery copies.

| Starting point | Rehearsal | Preservation result |
|---|---|---|
| Integrated 1.6.0 build 50001 | Clean extraction, migrate, seed, run 134 backend tests, make a PostgreSQL custom-format backup, then upgrade | 5,247 rows across 121 original application tables matched their full original-column fingerprints |
| Standalone Laboratory 1.1 build 6001 | Clean extraction, migrate, seed including explicit equipment and incident history, back up, restore into a separate database and upgrade the restored copy | 5,304 rows across 48 original application tables matched at restore and after upgrade |

The row checks record counts and SHA-256 fingerprints of ordered JSON representations of all columns in the starting schema. The comparison accounts for additive nullable columns by taking the same original-column projection after migration.

The restored Laboratory migrations 0002_quality_records_and_due_time and 0003_optional_policy_windows match the standalone archive byte for byte. Migration 0004_merge_encounters_and_quality joins that line with build 50001's 0002_laborder_encounter. Django reported a consistent migration graph and no model changes after upgrading either starting point. Original application migrations, stock details and clinical authorship remain part of the development source history.

The local evidence files are .carebridge/migration-50001.json and .carebridge/migration-laboratory-6001.json. The synthetic database dumps are private runtime artifacts. Live clinical data, real-site operational recovery and other historical upgrade paths require their own verification.

### Treatment area migration

The populated PostgreSQL rehearsal migrated a disposable database from `emergency.0005_space_cleaner_spaceevent` to `emergency.0006_space_area`. The prior identifiers, unit, labels, operational status and cleaner references of both synthetic bay rows matched exactly. Both old rows received a blank area. After assigning an area to one bay, running migrations again preserved the assignment. The complete suite also applied the migration on a fresh test database.

### Pharmacy and eMAR upgrade to build 50002

The disposable PostgreSQL 16.16 rehearsal seeded a synthetic appointment, prescription, dispensed stock issue, inpatient stay, medication order, scheduled occurrence, verification and administration before applying `care.0012_prescription_ed_visit` and `nursing.0005_ed_medication_context`. Every original field matched across the six compared populated pharmacy and eMAR tables. The new ED links were null for the existing booking and inpatient records. Django reported no model changes after the migration.

### Build 50003 ED capacity and surge migration

The populated PostgreSQL rehearsal upgraded a synthetic ED from `emergency.0006_space_area` through `0007_capacity_and_surge_duty`. Every original field matched across five populated tables, covering duty, bay, visit, occupancy and event history. Existing duties and bays received null surge and temporary capacity links. The new history tables started empty.
