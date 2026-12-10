# Populated upgrade rehearsal

A read-only PostgreSQL dump of the synthetic reviewed 1.3 database was restored to a separate database. Applied nursing.0001 through 0003 and ran migrate --check. A second migration invocation had no pending operations. Row counts and SHA-256 digests of sorted JSON row contents matched before and after for 57 care, pharmacy, identity, EHR and inpatient tables containing 5,315 rows. This comparison excludes framework-owned tables and external databases.
