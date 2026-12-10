# RIS architecture

Flutter requests authorized worklists from /api/v1/radiology/. The service resolves object scope before reading clinical content. Commands execute atomically under a PostgreSQL transaction lock with revision checks and per-actor idempotency keys. RIS owns orders, operational schedules, study references and authored reports. Images belong to an external PACS. No image archive is provisioned.
