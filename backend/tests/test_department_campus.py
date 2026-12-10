import pytest
from care.models import Department, User

pytestmark = pytest.mark.django_db


def test_move_department_with_assigned_doctor(scenario, client_for):
    user = User.objects.create_user(username="directory-manager", role="system_admin")
    client = client_for(user)
    url = f"/api/v1/departments/{scenario.department.pk}/"
    response = client.patch(url, {"location": scenario.second.pk}, format="json")
    assert response.status_code == 400
    scenario.department.refresh_from_db()
    assert scenario.department.location_id == scenario.doctor.location_id
    assert client.patch(url, {"overview": "New description"}, format="json").status_code == 200
    empty = Department.objects.create(name="Synthetic service", group="Support", location=scenario.campus)
    response = client.patch(f"/api/v1/departments/{empty.pk}/", {"location": scenario.second.pk}, format="json")
    assert response.status_code == 200
    empty.refresh_from_db()
    assert empty.location_id == scenario.second.pk


def test_department_lookup_filters_by_selected_campus(scenario, client_for):
    Department.objects.create(name="West service", group="Support", location=scenario.second)
    client = client_for()
    url = "/api/v1/departments/"
    reply = client.get(url, {"location": scenario.campus.pk})
    assert reply.status_code == 200
    assert [row["id"] for row in reply.data["results"]] == [scenario.department.pk]
    assert client.get(url, {"location": "invalid"}).status_code == 400


def test_pharmacy_store_keeps_department_at_its_campus(scenario, client_for):
    from pharmacy_ops.models import Store

    manager = User.objects.create_user(username="test-store-manager", role="pharmacy_manager", location=scenario.campus)
    director = User.objects.create_user(username="test-director", role="system_admin")
    dept = Department.objects.create(name="Synthetic pharmacy department", group="Support", location=scenario.campus)
    result = client_for(manager).post("/api/v1/pharmacy/stores/", {"kind": "department", "department": dept.pk,
                                                              "name": "Synthetic dispensary"}, format="json")
    assert result.status_code == 201
    result = client_for(director).patch(f"/api/v1/departments/{dept.pk}/", {"location": scenario.second.pk}, format="json")
    assert result.status_code == 400
    dept.refresh_from_db()
    assert dept.location_id == Store.objects.get(department=dept).campus_id
