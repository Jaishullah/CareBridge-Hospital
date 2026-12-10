from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from care.models import AuditEvent, User
from identity.models import Authenticator


class Command(BaseCommand):
    help = "Revoke an enrolled authenticator and invalidate its privileged sessions."

    def add_arguments(self, parser):
        parser.add_argument("username")

    @transaction.atomic
    def handle(self, username, **options):
        user = User.objects.select_for_update().filter(username=username).first()
        if user is None:
            raise CommandError("Unknown username.")
        deleted, _ = Authenticator.objects.filter(user=user).delete()
        if deleted:
            # The recovery action originates at the console, separate from the target.
            AuditEvent.objects.create(location_id=user.location_id, action="mfa.console_revoke",
                                      object_type="user", object_id=str(user.pk))
        self.stdout.write("Authenticator revoked." if deleted else "No authenticator enrolled.")
