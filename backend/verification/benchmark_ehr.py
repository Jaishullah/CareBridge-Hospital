import json, statistics, time, resource
from django.db import connection, transaction
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from rest_framework.test import APIClient
from care.models import User, Doctor
from ehr.models import Encounter, Entry

with transaction.atomic():
    d = Doctor.objects.filter(user__isnull=False).first()
    patients = User.objects.bulk_create(
        [User(username=f"bench-synthetic-{n}", role="patient", password="!") for n in range(2000)]
    )
    visits = Encounter.objects.bulk_create(
        [
            Encounter(patient=p, doctor=d, campus=d.location, opened_by=d.user, signed=timezone.now())
            for p in patients
        ]
        + [
            Encounter(
                patient=patients[0], doctor=d, campus=d.location, opened_by=d.user, signed=timezone.now()
            )
            for _ in range(59)
        ]
    )
    for start in range(0, len(visits), 100):
        Entry.objects.bulk_create(
            [
                Entry(
                    encounter=v,
                    author=d.user,
                    kind="vital",
                    fields={"measurement": "weight", "value": "60.00"},
                )
                for v in visits[start : start + 100]
                for _ in range(20)
            ],
            batch_size=500,
        )
    c = APIClient()
    c.force_authenticate(d.user)
    url = f"/api/v1/ehr/encounters/{visits[0].pk}/"
    result = {}
    for name, call in [
        ("chart", lambda: c.get(url)),
        ("timeline", lambda: c.post(url + "timeline/", {"kind": "vital", "q": "weight"}, format="json")),
    ]:
        assert call().status_code == 200
        timings = []
        for _ in range(30):
            t = time.perf_counter()
            r = call()
            assert r.status_code == 200
            timings.append((time.perf_counter() - t) * 1000)
        with CaptureQueriesContext(connection) as queries:
            r = call()
        result[name] = dict(
            requests=30,
            errors=0,
            p50_ms=round(statistics.median(timings), 2),
            p95_ms=round(sorted(timings)[28], 2),
            sql=len(queries),
            response_bytes=len(r.content),
        )
    print(
        json.dumps(
            {
                "generated_patients": len(patients),
                "generated_visits": len(visits),
                "generated_entries": len(visits) * 20,
                "patient_visit_depth": 60,
                "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                "measurements": result,
            }
        )
    )
    transaction.set_rollback(True)
