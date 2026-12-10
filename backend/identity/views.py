from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.decorators import method_decorator
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView
from .models import VerifiedAddress
from .services import audit, email_required, send_action_email, verify_token


class MailThrottle(SimpleRateThrottle):
    rate = "12/hour"
    scope = "identity_email"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class EmailInput(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class ConfirmInput(serializers.Serializer):
    uid = serializers.CharField(max_length=64)
    token = serializers.CharField(max_length=128)
    password = serializers.CharField(max_length=256, required=False, trim_whitespace=False, write_only=True)


@method_decorator(csrf_protect, name="dispatch")
class EmailAction(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [MailThrottle]
    action = "reset"
    serializer_class = EmailInput

    def post(self, request):
        form = self.serializer_class(data=request.data)
        form.is_valid(raise_exception=True)
        users = get_user_model().objects.filter(email__iexact=form.validated_data["email"], is_active=True)
        for user in users:
            if user.has_usable_password():
                verify = self.action == "resend"
                if verify and (not email_required(user) or VerifiedAddress.objects.filter(user=user,email__iexact=user.email).exists()):
                    continue
                send_action_email(user, verify)
        return Response({"detail":"If the address is eligible, an email will arrive with a link."})


@method_decorator(csrf_protect, name="dispatch")
class ConfirmAction(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [MailThrottle]
    action = "reset"
    serializer_class = ConfirmInput

    @transaction.atomic
    def post(self, request):
        form = self.serializer_class(data=request.data)
        form.is_valid(raise_exception=True)
        fields = form.validated_data
        try:
            uid = int(urlsafe_base64_decode(fields["uid"]))
            if not 0 < uid < 2**63:
                raise ValueError
            user = get_user_model().objects.select_for_update().get(pk=uid, is_active=True)
        except (ValueError, TypeError, OverflowError, get_user_model().DoesNotExist):
            user = None
        verify = self.action == "verify"
        generator = verify_token if verify else default_token_generator
        if not user or not generator.check_token(user, fields["token"]):
            return Response({"detail":"This link is invalid or has expired."}, status=400)
        if verify:
            VerifiedAddress.objects.update_or_create(user=user, defaults={"email":user.email})
            audit(user, "identity.email.verified")
            return Response({"detail":"Email verified. You can sign in."})
        password = fields.get("password")
        if not password:
            return Response({"detail":"Enter a new password."},status=400)
        try:
            validate_password(password,user=user)
        except ValidationError as error:
            return Response({"detail":" ".join(error.messages)},status=400)
        user.set_password(password)
        user.save(update_fields=["password"])
        audit(user, "identity.password.reset")
        return Response({"detail":"Password changed. Sign in with your new password."})
