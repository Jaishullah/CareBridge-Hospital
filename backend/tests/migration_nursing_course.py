"""Populated build-30000 to build-30001 upgrade rehearsal on a disposable test database."""
import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from .test_inpatient import ip
from .test_nursing import med, duty, shift, verify, allergies, values, do


@pytest.mark.django_db(transaction=True)
def test_existing_outcome_survives(med):
    ip=med
    allergies(ip)
    pk=do(ip.nurse,"record-administration",**values(ip,verify(ip)))
    executor=MigrationExecutor(connection)
    executor.migrate([("nursing","0003_order_revision_independent_check")])
    def legacy_rows():
        with connection.cursor() as c:
            data={}
            for name in connection.introspection.table_names():
                if name.startswith(("care_","ehr_","identity_","pharmacy_ops_","inpatient_","nursing_")) and name!="nursing_courserevision":
                    c.execute(f'SELECT to_jsonb(t)::text FROM "{name}" t ORDER BY 1')
                    data[name]=c.fetchall()
            return data
    before=legacy_rows()
    executor=MigrationExecutor(connection)
    executor.migrate(executor.loader.graph.leaf_nodes())
    assert before==legacy_rows()
    from nursing.models import Administration
    assert Administration.objects.get(pk=pk).occurrence_id==ip.dose
    print("Verified",len(before),"tables and",sum(map(len,before.values())),"synthetic rows")
