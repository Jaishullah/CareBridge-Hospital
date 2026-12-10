"""Explicit disposable PostgreSQL benchmark. Run pytest -q -s tests/benchmark_laboratory.py."""
import json
import math
import platform
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.core.management import call_command
from django.db import connection, connections, close_old_connections

from care.models import Department, Doctor, HospitalLocation, User
from laboratory.models import LabOrder, LabOrderItem, LabReport, LabResult, LabSpecimen, LabTest
from tests.test_laboratory_workflow import action, collect, control, get, lab, ok, order, post

N = 20


def measure(name, operation):
    elapsed, queries = [], []
    for index in range(N + 1):
        count = 0

        def query_counter(execute, sql, params, many, context):
            nonlocal count
            count += 1
            return execute(sql, params, many, context)

        with connection.execute_wrapper(query_counter):
            started = time.perf_counter()
            response = operation(index)
            body = b"".join(response.streaming_content) if response.streaming else response.content
            duration = (time.perf_counter() - started) * 1000
        assert response.status_code in (200, 201) and body, (name, response.status_code, body[:220])
        if index:
            elapsed.append(duration)
            queries.append(count)
    print(json.dumps(dict(operation=name, requests=N, p50_ms=round(statistics.median(elapsed), 2),
                          p95_ms=round(sorted(elapsed)[math.ceil(.95*N)-1], 2),
                          sql_min=min(queries), sql_max=max(queries))))


@pytest.mark.django_db(transaction=True)
def test_laboratory_benchmark(lab):
    call_command("seed_demo", verbosity=0)
    LabTest.objects.bulk_create([
        LabTest(category=lab.test.category, campus=lab.campus, name=f"Training assay {i:03}", code=f"TRAIN{i:03}")
        for i in range(200)
    ])
    orders = LabOrder.objects.bulk_create([LabOrder(doctor=lab.doctor, patient=lab.patient, origin=lab.campus,
                                                    campus=lab.campus, appointment=lab.visit) for _ in range(1000)])
    items = LabOrderItem.objects.bulk_create([
        LabOrderItem(order=o, test=lab.test, name=lab.test.name, code=lab.test.code, result_type="numeric", status="draft")
        for o in orders
    ])
    specimens = LabSpecimen.objects.bulk_create([
        LabSpecimen(item=i, campus=lab.campus, collected_by=lab.collector, received_by=lab.tech, status="received")
        for i in items
    ])
    LabResult.objects.bulk_create([LabResult(item=i, entered_by=lab.tech, value="1.0", flag="unflagged") for i in items])
    control(lab, "pass")
    with connection.cursor() as cursor:
        cursor.execute("SHOW server_version")
        pg = cursor.fetchone()[0]
    print(json.dumps(dict(dataset={m.__name__: m.objects.count() for m in
                                  (Department, Doctor, HospitalLocation, LabTest, LabOrder, LabOrderItem, LabSpecimen)},
                          postgres=pg, machine=platform.machine(), python=platform.python_version())))
    measure("catalog search", lambda i: get(lab.doctor, "tests/", search="Training assay 01"))
    measure("accession lookup", lambda i: get(lab.tech, "worklist/", accession=str(specimens[i].accession)))
    measure("worklist page 2", lambda i: get(lab.tech, "worklist/", page=2))
    measure("order creation", lambda i: post(lab.doctor, "orders/", {"appointment": lab.visit.pk, "tests": [lab.test.pk]}))
    measure("result submission", lambda i: action(lab.tech, items[i].pk, "submit"))
    measure("report approval and snapshot", lambda i: action(lab.reviewer, items[i].pk, "approve"))
    for item in items[:N+1]:
        ok(action(lab.reviewer, item.pk, "release"))
    refs = list(LabReport.objects.order_by("id").values_list("reference", flat=True))
    measure("released PDF download", lambda i: get(lab.patient, f"reports/{refs[i]}/download/"))

    for operation in ("create", "submit"):
        latencies = []
        for group in range(5):
            gate = Barrier(4)

            def worker(idx):
                close_old_connections()
                try:
                    who = User.objects.get(pk=lab.doctor.pk if operation=="create" else lab.tech.pk)
                    gate.wait(timeout=10)
                    start = time.perf_counter()
                    response = (post(who, "orders/", {"appointment": lab.visit.pk, "tests":[lab.test.pk]})
                                if operation=="create" else action(who, items[50+group*4+idx].pk, "submit"))
                    ok(response)
                    return (time.perf_counter()-start)*1000
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=4) as pool:
                latencies.extend(pool.map(worker, range(4)))
        print(json.dumps(dict(operation=f"concurrent {operation}", workers=4, requests=len(latencies),
                              p50_ms=round(statistics.median(latencies),2), p95_ms=round(sorted(latencies)[18],2))))
