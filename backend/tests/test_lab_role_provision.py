import secrets

import pyotp
import pytest
from rest_framework.test import APIClient

from care.models import AuditEvent, User
from identity.services import store_factor
from tests.test_identity import send


pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("lab_role", User.LAB_ROLES)
def test_laboratory_role_requires_authorized_provisioning_campus_and_mfa(campus, client_for, lab_role):
    password = secrets.token_urlsafe(24)
    staff = User.objects.create_user(username="synthetic-lab-account", password=password)
    operator = User.objects.create_user(username="synthetic-operator", role="system_admin")
    site_admin = User.objects.create_user(username="synthetic-site-admin", role="admin", location=campus)
    endpoint = f"/api/v1/admin/users/{staff.pk}/"
    payload = {"role": lab_role, "location": campus.pk}
    assert client_for(site_admin).patch(endpoint, payload, format="json").status_code == 403
    admin = client_for(operator)
    assert admin.patch(endpoint, {"role": lab_role}, format="json").status_code == 400
    assert admin.patch(endpoint, payload, format="json").status_code == 200
    staff.refresh_from_db()
    assert (staff.role, staff.location_id) == (lab_role, campus.pk)
    assert AuditEvent.objects.filter(actor=operator, location=campus, action="account.scope",
                                     object_id=str(staff.pk)).exists()
    client = APIClient(enforce_csrf_checks=True)
    credentials = {"username": staff.username, "password": password}
    assert send(client, "login/", credentials).json()["code"] == "factor_enrollment_required"
    seed = pyotp.random_base32()
    store_factor(staff, seed)
    assert send(client, "login/", credentials).json()["code"] == "factor_required"
    result = send(client, "login/", {**credentials, "otp": pyotp.TOTP(seed).now()})
    assert result.status_code == 200
    assert result.json()["user"]["role"] == lab_role
    store_factor(staff, pyotp.random_base32())
    assert client.get("/api/v1/auth/me/").status_code == 403
    assert client.get("/api/v1/auth/me/").json()["user"] is None
