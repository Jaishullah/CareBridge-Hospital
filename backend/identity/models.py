import uuid
from django.conf import settings
from django.db import models


class Authenticator(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    encrypted_secret = models.BinaryField(editable=False)
    last_counter = models.BigIntegerField(default=-1)
    revision = models.UUIDField(default=uuid.uuid4, editable=False)


class VerifiedAddress(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    email = models.EmailField()
    verified_at = models.DateTimeField(auto_now=True)
