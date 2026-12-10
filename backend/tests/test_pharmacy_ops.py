from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.db import connections
from django.utils import timezone
from rest_framework.test import APIClient

from care.models import BatchRecall, Hospital, HospitalLocation, Medicine, PharmacyEvent, PharmacyLot, User
from pharmacy_ops.models import Store

API = "/api/v1/pharmacy/"
pytestmark = pytest.mark.django_db


def user(name, role, campus):
    return User.objects.create_user(username=name, role=role, location=campus)


@pytest.fixture
def setup(scenario):
    s = scenario
    s.manager = user("east_manager", "pharmacy_manager", s.campus)
    s.other_manager = user("west_manager", "pharmacy_manager", s.second)
    s.tech = user("east_tech", "pharmacy_tech", s.campus)
    s.store = Store.objects.create(name="West inpatient", campus=s.second, kind="inpatient")
    s.med = Medicine.objects.create(name="Demo transfer", code="TRAIN", unit="unit")
    s.batch = PharmacyLot.objects.create(medicine=s.med, location=s.campus, lot="TRAIN-A",
                                         expiry=timezone.localdate()+timedelta(days=30), balance=10)
    return s


def test_purchase_request_order_receipt_and_scope(setup, client_for):
    s = setup
    tech, mgr, west = map(client_for, (s.tech, s.manager, s.other_manager))
    assert tech.post(API+"suppliers/", {"name":"Demo"}).status_code == 403
    supplier = mgr.post(API+"suppliers/", {"name":"Demo"}).data["id"]
    assert west.get(API+"suppliers/").data["count"] == 0
    body = {"supplier":supplier,"quantity":5,"code":"TRAIN","request_key":str(uuid4())}
    create = tech.post(API+"purchases/", body)
    assert create.status_code == 201, create.data
    assert tech.post(API+"purchases/", body).data["id"] == create.data["id"]
    assert tech.post(API+"purchases/", {**body,"quantity":7}).status_code == 400
    path = API+f"purchases/{create.data['id']}/"
    receipt = {"lot":"DELIVERY", "expiry":s.batch.expiry}
    assert tech.post(path+"receive/", receipt).status_code == 400
    assert west.post(path+"approve/").status_code == 404
    assert tech.post(path+"approve/").status_code == 403
    assert mgr.post(path+"approve/").data["status"] == "Ordered"
    for _ in range(2):
        assert tech.post(path+"receive/", receipt).data["status"] == "Received"
    assert tech.post(path+"receive/", {**receipt,"lot":"OTHER"}).status_code == 400
    assert PharmacyLot.objects.get(lot="DELIVERY").balance == 5
    assert PharmacyEvent.objects.filter(kind="Purchased").count() == 1
    assert client_for(s.patient).get(API+"purchases/").status_code == 403


def test_transfer_accept_cancel_and_hospital_boundaries(setup, client_for):
    s = setup
    mgr, west = client_for(s.manager), client_for(s.other_manager)
    outside = HospitalLocation.objects.create(name="External campus", hospital=Hospital.objects.create(name="Another hospital"))
    foreign_store = Store.objects.create(name="External", kind="central", campus=outside)
    body = {"lot":s.batch.pk,"quantity":6,"destination":s.store.pk,"request_key":str(uuid4())}
    assert mgr.post(API+"transfers/", {**body,"destination":foreign_store.pk}).status_code == 404
    assert foreign_store.pk not in [i["id"] for i in mgr.get(API+"stores/?destinations=true").data["results"]]
    assert client_for(s.tech).post(API+"transfers/", body).status_code == 403
    create = mgr.post(API+"transfers/", body)
    assert create.status_code == 201, create.data
    assert mgr.post(API+"transfers/",body).data["id"] == create.data["id"]
    path = API+f"transfers/{create.data['id']}/"
    assert mgr.post(path+"accept/").status_code == 404
    assert west.get(API+"transfers/").data["count"] == 1
    for _ in range(2):
        assert west.post(path+"accept/").data["status"] == "Accepted"
    assert mgr.post(path+"cancel/").status_code == 400
    assert PharmacyLot.objects.get(pk=s.batch.pk).balance == 4
    assert PharmacyLot.objects.get(store=s.store, lot=s.batch.lot).balance == 6
    assert sum(PharmacyEvent.objects.values_list("delta", flat=True)) == 0
    central = Store.objects.create(campus=s.campus,kind="central",name="East central")
    second = west.post(API+"transfers/", {**body,"quantity":2,"lot":PharmacyLot.objects.get(store=s.store).pk,
        "destination":central.pk,"request_key":str(uuid4())})
    assert second.status_code == 201
    path = API+f"transfers/{second.data['id']}/"
    assert west.post(path+"cancel/").data["status"] == "Cancelled"
    assert mgr.post(path+"accept/").status_code == 400


def test_recall_blocks_destination_even_with_no_existing_balance(setup, client_for):
    s = setup
    mgr, west = client_for(s.manager), client_for(s.other_manager)
    body = {"lot":s.batch.pk,"quantity":6,"destination":s.store.pk,"request_key":str(uuid4())}
    create = mgr.post(API+"transfers/", body)
    assert create.status_code == 201
    BatchRecall.objects.create(location=s.second, medicine=s.med, lot=s.batch.lot, actor=s.other_manager, note="Training recall")
    assert west.post(API+f"transfers/{create.data['id']}/accept/").status_code == 400
    assert not PharmacyLot.objects.filter(location=s.second).exists()
    assert not PharmacyEvent.objects.filter(kind__startswith="Transfer").exists()
    assert PharmacyLot.objects.get(pk=s.batch.pk).balance == 10


@pytest.mark.django_db(transaction=True)
def test_competing_transfer_acceptances_cannot_overdraw(setup, client_for):
    s = setup
    mgr = client_for(s.manager)
    body = {"lot":s.batch.pk,"quantity":6,"destination":s.store.pk}
    ids = [mgr.post(API+"transfers/", {**body,"request_key":str(uuid4())}).data["id"] for _ in range(2)]
    barrier = Barrier(2)
    def accept(pk):
        try:
            client = APIClient()
            client.force_authenticate(User.objects.get(pk=s.other_manager.pk))
            barrier.wait(timeout=10)
            return client.post(API+f"transfers/{pk}/accept/").status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(accept, ids)) == [200,400]
    assert PharmacyLot.objects.get(pk=s.batch.pk).balance == 4
    assert PharmacyLot.objects.get(store=s.store).balance == 6
