# Local PostgreSQL benchmark

The repeatable driver is backend/verification/benchmark_ehr.py. It runs inside a rollback-only transaction using Django's test client, an existing linked synthetic physician, PostgreSQL 16.2, and one process. It created 2,000 patients, 2,059 encounters and 41,180 observations. The queried patient had 60 visits with 20 observations each. Each route had one warm-up, 30 sequential timed requests and one separate SQL-count measurement.

| Endpoint and workload | Median | p95 | SQL statements | Response bytes | Errors / timed requests |
|---|---:|---:|---:|---:|---:|
| Signed encounter chart | 9.80 ms | 12.24 ms | 14 | 14,840 | 0 / 30 |
| Timeline search for weight, first page | 6.23 ms | 7.76 ms | 6 | 4,785 | 0 / 30 |

Process peak resident memory was 79,560 KiB and includes setup. These are warm local application timings, excluding a real network, TLS, browser rendering, login and external services. The separate PostgreSQL regression suite exercises simultaneous writes. This benchmark did not measure multi-user throughput, queue contention, unbounded medication-heavy charts, cold-cache behavior, or a sustained soak. Timeline, intake and referral queues are paginated. The full chart still loads current visit details and scoped longitudinal summaries together; high-volume medication/findings histories need a separately benchmarked pagination design.
