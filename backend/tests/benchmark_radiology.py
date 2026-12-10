"""Small serial synthetic API benchmark. Run explicitly on PostgreSQL."""
import platform
from statistics import median
from time import perf_counter
import pytest
from .test_inpatient import ip,api
from .test_radiology import ris,BASE
from radiology.models import ImagingOrder


@pytest.mark.django_db
def test_worklist_read(ris):
    ImagingOrder.objects.bulk_create([ImagingOrder(encounter=ris.enc,procedure_id=ris.proc,requester=ris.s.physician,
        indication="Fictional benchmark",priority="routine") for _ in range(299)])
    client=api(ris.scheduler)
    for path in ["orders/","orders/?state=requested&page=5"]:
        samples=[]
        for i in range(21):
            start=perf_counter()
            response=client.get(BASE+path)
            assert response.status_code==200 and response.json()["count"]==300
            if i:samples.append((perf_counter()-start)*1000)
        print(platform.machine(),path,"median ms",round(median(samples),2),"p95 ms",round(sorted(samples)[18],2))
