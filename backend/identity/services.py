import base64
import logging
import os
import smtplib
import time
import uuid
from urllib.parse import urlencode

from cryptography.fernet import Fernet
import pyotp
from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.tokens import PasswordResetTokenGenerator, default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.response import Response
from care.models import AuditEvent
from .models import Authenticator, VerifiedAddress


def privileged(user):
    return user.is_staff or user.is_superuser or user.role != "patient"


def audit(user, event):
    AuditEvent.objects.create(actor=user, location_id=user.location_id, action=event,
                              object_type="user", object_id=str(user.pk))


def encryption_key():
    digest = salted_hmac("carebridge.identity.totp.key.v1", b"encryption",
                         algorithm="sha256").digest()
    return Fernet(base64.urlsafe_b64encode(digest))


@transaction.atomic
def store_factor(user, secret, counter=-1):
    ciphertext = encryption_key().encrypt(secret.encode())
    factor, _ = Authenticator.objects.update_or_create(
        user=user, defaults={"encrypted_secret": ciphertext, "last_counter":counter, "revision":uuid.uuid4()})
    audit(user, "identity.factor.enrolled")
    return factor


def matched_counter(secret, code, instant=None):
    if not isinstance(code, str) or len(code) != 6 or not code.isascii() or not code.isdecimal():
        return None
    now = time.time() if instant is None else instant
    totp = pyotp.TOTP(secret)
    current = int(now // totp.interval)
    for counter in (current, current - 1, current + 1):
        if constant_time_compare(totp.at(counter * totp.interval), code):
            return counter
    return None


def email_required(user):
    return os.getenv("CAREBRIDGE_VERIFY_EMAIL") == "1" and not privileged(user)


class VerificationToken(PasswordResetTokenGenerator):
    key_salt = "carebridge.identity.verify_email.v1"

    def _make_hash_value(self, user, timestamp):
        confirmed = VerifiedAddress.objects.filter(user=user, email__iexact=user.email).exists()
        return f"{user.pk}:{user.email}:{user.password}:{timestamp}:{confirmed}"


verify_token = VerificationToken()


def send_action_email(user, verify=False):
    route = "verify" if verify else "password-reset"
    generator = verify_token if verify else default_token_generator
    origin = os.getenv("CAREBRIDGE_PUBLIC_ORIGIN", "http://127.0.0.1:8000").rstrip("/")
    query = urlencode({"uid": urlsafe_base64_encode(force_bytes(user.pk)),
                       "token": generator.make_token(user)})
    purpose = "Verify your email" if verify else "Reset your password"
    link = f"{origin}/#/{route}?{query}"
    try:
        send_mail(f"CareBridge — {purpose}", f"{purpose} using this link:\n\n{link}\n\n"
                  "If you did not request this message, you can ignore it.",
                  settings.DEFAULT_FROM_EMAIL, [user.email])
    except (OSError, smtplib.SMTPException):
        logging.getLogger(__name__).error("CareBridge account email delivery failed.")


def registration_verification(user):
    if email_required(user):
        send_action_email(user, verify=True)
        return True
    return False


@transaction.atomic
def complete_login(request, user, otp=None):
    if email_required(user) and not VerifiedAddress.objects.filter(user=user, email__iexact=user.email).exists():
        return Response({"code":"verification_required", "detail":"Verify your email before signing in."}, status=403)
    factor = None
    if privileged(user):
        factor = Authenticator.objects.select_for_update().filter(user=user).first()
        if not factor:
            return Response({"code":"factor_enrollment_required",
                             "detail":"Ask the system administrator to enroll your authenticator before signing in."},status=403)
        if not otp:
            return Response({"code":"factor_required", "detail":"Enter your six-digit authenticator code."},status=403)
        secret = encryption_key().decrypt(bytes(factor.encrypted_secret)).decode()
        counter = matched_counter(secret, otp)
        if counter is None or counter <= factor.last_counter:
            audit(user, "identity.factor.rejected")
            return Response({"code":"factor_rejected", "detail":"Use a fresh code from your authenticator."}, status=403)
        factor.last_counter = counter
        factor.save(update_fields=["last_counter"])
    login(request, user)
    if factor:
        request.session["mfa_revision"] = str(factor.revision)
        audit(user, "identity.factor.verified")
    return None
