"""Small reproducible serial API benchmark using synthetic fixtures."""
import platform
import statistics
from time import perf_counter

import pytest
from django.db import connection
from .test_inpatient import ip, api
from .test_nursing import duty, shift, med, BASE


@pytest.mark.django_db
def test_worklist_latency(med):
    n = api(med.nurse)
    with connection.cursor() as cur:
        cur.execute("SHOW server_version")
        print("PostgreSQL", cur.fetchone()[0], "Python", platform.python_version(), platform.machine())
    for path in ["shifts/", "assignments/", "observations/", "medication-schedules/", f"chart/{med.placement}/"]:
        samples = []
        for _ in range(30):
            start = perf_counter()
            assert n.get(BASE+path).status_code == 200
            samples.append((perf_counter()-start)*1000)
        print(f"{path} {statistics.median(samples):.2f} ms median; {sorted(samples)[28]:.2f} ms p95")
