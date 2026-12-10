from getpass import getpass

import pyotp
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from identity.models import Authenticator
from identity.services import matched_counter, privileged, store_factor


class Command(BaseCommand):
    help = "Enroll a privileged account in TOTP on a trusted interactive console."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--replace", action="store_true",
                            help="Replace the existing authenticator and invalidate its sessions.")

    def handle(self, username, **options):
        try:
            user = get_user_model().objects.get(username=username)
        except get_user_model().DoesNotExist as exc:
            raise CommandError("Unknown username.") from exc
        if not user.is_active or not privileged(user):
            raise CommandError("This account must be active and have a privileged role.")
        if Authenticator.objects.filter(user=user).exists() and not options["replace"]:
            raise CommandError("A factor already exists. Use --replace for a verified recovery.")
        secret = pyotp.random_base32()
        self.stdout.write(f"Add an authenticator entry for {username} at CareBridge.\n"
                          f"Time based, 30 seconds, six digits, SHA1. Setup key: {secret}")
        code = getpass("Enter the current code to confirm enrollment: ").strip()
        counter = matched_counter(secret, code)
        if counter is None:
            raise CommandError("The code did not match; enrollment was cancelled.")
        store_factor(user,secret,counter)
        self.stdout.write("Authenticator enrolled. Use the next code when signing in.")
