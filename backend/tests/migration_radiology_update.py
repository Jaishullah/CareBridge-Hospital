import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone
from .test_inpatient import ip
from .test_radiology import ris
from radiology.models import Report


@pytest.mark.django_db(transaction=True)
def test_prior_ris_content(ris):
    before=Report.objects.create(order_id=ris.order,version=1,author=ris.reader,
        findings="Synthetic historical findings",impression="Training",signed=timezone.now(),released=timezone.now())
    graph=MigrationExecutor(connection)
    target=("radiology","0002_quality_communication_history")
    graph.migrate([target])
    historical=graph.loader.project_state([target]).apps
    def snapshot():
        records={}
        for model in historical.get_app_config("radiology").get_models():
            fields=[f.attname for f in model._meta.concrete_fields]
            records[model.__name__]=list(model.objects.order_by("pk").values_list(*fields))
        return records
    prior=snapshot()
    graph=MigrationExecutor(connection)
    graph.migrate(graph.loader.graph.leaf_nodes())
    assert snapshot()==prior
    assert Report.objects.get(pk=before.pk).technique==""
    print("Preserved",sum(map(len,prior.values())),"historical RIS rows across",len(prior),"tables")
