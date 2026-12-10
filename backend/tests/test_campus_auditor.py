import pyotp
import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from care.models import AuditEvent, User
from identity.models import Authenticator
from identity.services import store_factor

pytestmark = pytest.mark.django_db


def test_auditor_reads_only_campus_events(scenario, client_for):
    user = User.objects.create_user(username="reviewer", role="auditor", location=scenario.campus)
    for location in (scenario.campus, scenario.second, None):
        AuditEvent.objects.create(location=location, action="review", object_type="test", object_id="1")
    client = client_for(user)
    endpoint = "/api/v1/admin/audit/"
    assert client.get(endpoint).json()["count"] == 1
    assert client.get(endpoint, {"campus": scenario.second.pk}).status_code == 403
    assert client.post(endpoint, {}).status_code == 405
    assert client.get("/api/v1/admin/users/").status_code == 403
    user.location = None
    user.save()
    assert client.get(endpoint).json()["count"] == 0


def test_staff_console_and_revocation(campus):
    user = User.objects.create_user(username="staff-review", role="auditor", location=campus, is_staff=True)
    store_factor(user, pyotp.random_base32())
    client = APIClient()
    client.force_login(user)
    session = client.session
    session["mfa_revision"] = str(Authenticator.objects.get(user=user).revision)
    session.save()
    assert client.get("/api/v1/admin/audit/").status_code == 200
    assert client.get("/admin/").status_code == 403
    call_command("revoke_mfa", user.username)
    call_command("revoke_mfa", user.username)
    assert AuditEvent.objects.filter(action="mfa.console_revoke", object_id=str(user.pk)).count() == 1
    assert client.get("/api/v1/admin/audit/").status_code == 403
    assert client.get("/api/v1/auth/me/").json()["user"] is None
