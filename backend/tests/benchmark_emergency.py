from statistics import median
from time import perf_counter
import pytest
from django.utils import timezone
from emergency.models import Visit
from .test_inpatient import ip, api
from .test_emergency import ed, BASE


@pytest.mark.django_db
def test_board_read_sample(ed):
    Visit.objects.bulk_create(
        [
            Visit(
                unit=ed.unit,
                patient=ed.s.patient,
                arrived=timezone.now(),
                source="walk-in",
                rank=1 + i % 3,
            )
            for i in range(600)
        ]
    )
    client = api(ed.nurse)
    url = BASE + f"units/{ed.unit.pk}/board/"
    for params in ({"page": 1}, {"page": 6, "priority": 2}):
        samples = []
        for i in range(21):
            start = perf_counter()
            response = client.get(url, params)
            assert response.status_code == 200 and len(response.json()["results"]) == 30
            if i:
                samples.append((perf_counter() - start) * 1000)
        print(
            params,
            "median ms",
            round(median(samples), 2),
            "p95 ms",
            round(sorted(samples)[18], 2),
        )
