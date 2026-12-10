"""Real DB-backed browser sessions; synthetic accounts and an in-memory email backend."""
import secrets
from urllib.parse import parse_qs, urlsplit

import pyotp
import pytest
from django.core import mail
from rest_framework.test import APIClient

from care.models import User
from identity.services import store_factor

pytestmark = pytest.mark.django_db
AUTH = "/api/v1/auth/"


def send(client, endpoint, data):
    token = client.get(AUTH + "me/").json()["csrfToken"]
    return client.post(AUTH + endpoint, data, format="json", HTTP_X_CSRFTOKEN=token)


def emailed_token(message):
    link = next(line for line in message.body.splitlines() if line.startswith("http"))
    params = parse_qs(urlsplit(urlsplit(link).fragment).query)
    return {field: params[field][0] for field in ("uid", "token")}


def test_privileged_login_and_factor_rotation():
    client = APIClient(enforce_csrf_checks=True)
    password = secrets.token_urlsafe(24)
    user = User.objects.create_user(username="desk-identity", password=password, role="receptionist")
    credentials = {"username": user.username, "password": password}
    assert send(client, "login/", credentials).json()["code"] == "factor_enrollment_required"
    seed = pyotp.random_base32()
    store_factor(user, seed)
    assert send(client, "login/", credentials).json()["code"] == "factor_required"
    otp = pyotp.TOTP(seed).now()
    assert send(client, "login/", {**credentials, "otp": otp}).status_code == 200
    assert client.get(AUTH + "me/").json()["user"]["username"] == user.username
    other = APIClient(enforce_csrf_checks=True)
    assert send(other, "login/", {**credentials, "otp": otp}).json()["code"] == "factor_rejected"
    store_factor(user, pyotp.random_base32())
    assert client.get(AUTH + "me/").status_code == 403
    assert client.get(AUTH + "me/").json()["user"] is None


def test_optional_verification_and_password_recovery(settings, monkeypatch):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    monkeypatch.setenv("CAREBRIDGE_VERIFY_EMAIL", "1")
    patient = {"username": "verify-patient", "password": secrets.token_urlsafe(24),
               "email": "patient@example.invalid", "first_name": "Fictional", "last_name": "Patient"}
    client = APIClient(enforce_csrf_checks=True)
    registration = send(client, "register/", patient)
    assert registration.status_code == 201
    assert registration.json()["verification_required"] is True
    assert registration.json()["user"] is None
    credentials = {"username": patient["username"], "password": patient["password"]}
    assert send(client, "login/", credentials).json()["code"] == "verification_required"
    assert send(client, "verify/", emailed_token(mail.outbox[-1])).status_code == 200
    assert send(client, "login/", credentials).status_code == 200
    assert send(client, "logout/", {}).status_code == 200
    assert send(client, "password-reset/", {"email": patient["email"]}).status_code == 200
    reset = emailed_token(mail.outbox[-1])
    password = secrets.token_urlsafe(24)
    assert send(client, "password-reset/confirm/", {**reset, "password": password}).status_code == 200
    assert send(client, "password-reset/confirm/", {**reset, "password": password}).status_code == 400
    assert send(client, "login/", {**credentials, "password": password}).status_code == 200


def test_expired_session_cannot_book(scenario):
    from datetime import timedelta
    from django.contrib.sessions.models import Session
    from django.utils import timezone
    from care.models import Appointment, Notification
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(scenario.patient)
    token = client.get(AUTH+"me/").json()["csrfToken"]
    Session.objects.filter(session_key=client.session.session_key).update(expire_date=timezone.now()-timedelta(seconds=1))
    result = client.post("/api/v1/appointments/", {"slot":scenario.first.pk,"phone":"5550100"},
                         format="json", HTTP_X_CSRFTOKEN=token)
    assert result.status_code == 403
    assert client.get(AUTH+"me/").json()["user"] is None
    assert not Appointment.objects.exists() and not Notification.objects.exists()
