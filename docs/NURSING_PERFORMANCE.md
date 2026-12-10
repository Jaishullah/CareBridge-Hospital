# Serial synthetic API benchmark

Tests ran on the shared x86-64 workspace against PostgreSQL 16.2 with Python 3.12.16. Thirty in-process authenticated DRF GETs per route, one active nurse, placement and scheduled dose, two fixture campuses. Each timing includes the complete API handler. These samples exclude network transit and browser rendering. Shared-host contention and the small fixture preclude capacity projections.

- shifts/ 6.54 ms median; 9.49 ms p95
- assignments/ 24.08 ms median; 32.72 ms p95
- observations/ 9.77 ms median; 14.07 ms p95
- medication-schedules/ 19.49 ms median; 35.02 ms p95
- chart/1/ 18.32 ms median; 31.91 ms p95
