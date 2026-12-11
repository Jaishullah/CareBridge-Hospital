# Local performance verification

## 11 December 2026

All four synthetic benchmark tests passed in 102.96 seconds on Windows AMD64 with Python 3.13.7 and PostgreSQL 16.16. The tests used Django's local API test client and a disposable database. Timings describe this machine and test setup.

| Area | Operation | Samples | Median, ms | 95th percentile, ms |
|---|---|---:|---:|---:|
| Emergency | Board, page 1 | 20 | 87.17 | 112.12 |
| Emergency | Board, page 6 filtered to priority 2 | 20 | 106.19 | 149.08 |
| Nursing | Shifts | 30 | 68.31 | 94.48 |
| Nursing | Assignments | 30 | 245.64 | 397.95 |
| Nursing | Observations | 30 | 86.91 | 115.45 |
| Nursing | Medication schedules | 30 | 91.61 | 160.28 |
| Nursing | Patient chart | 30 | 98.76 | 168.63 |
| Radiology | Orders | 20 | 18.15 | 20.69 |
| Radiology | Requested orders, page 5 | 20 | 13.64 | 23.89 |
| Laboratory | Catalog search | 20 | 19.09 | 41.36 |
| Laboratory | Accession lookup | 20 | 54.70 | 75.54 |
| Laboratory | Worklist page 2 | 20 | 60.07 | 86.15 |
| Laboratory | Create an order | 20 | 69.02 | 112.26 |
| Laboratory | Submit a result | 20 | 63.41 | 129.86 |
| Laboratory | Approve and snapshot a report | 20 | 102.26 | 131.89 |
| Laboratory | Download a released PDF | 20 | 37.04 | 56.98 |
| Laboratory | Concurrent creates, four workers | 20 | 493.47 | 721.58 |
| Laboratory | Concurrent submissions, four workers | 20 | 549.87 | 626.53 |

The Emergency benchmark created 600 visits, Radiology used 300 orders, and Laboratory used 1,000 orders with matching items and specimens. The Nursing benchmark used the small medication workflow fixture. The serial Laboratory SQL counts ranged from two for catalog search to 22 for approval and snapshot. The raw results are available locally in .carebridge/benchmarks-current.log.

Run these benchmarks from backend with the workspace's PostgreSQL and Django environment configured.

```powershell
python -m pytest -q -s -p no:cacheprovider tests/benchmark_laboratory.py tests/benchmark_emergency.py tests/benchmark_nursing.py tests/benchmark_radiology.py
```
