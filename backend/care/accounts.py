from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from .models import PatientProfile, User
from .serializers import UserSerializer
from .services import audit


class LoginThrottle(AnonRateThrottle):
    rate = "20/minute"


class AccountThrottle(UserRateThrottle):
    rate = "30/minute"


def session(request):
    return {"user": UserSerializer(request.user).data if request.user.is_authenticated else None,
            "csrfToken": get_token(request)}


class SessionResponse(serializers.Serializer):
    user = UserSerializer(allow_null=True)
    csrfToken = serializers.CharField()


class RegisteredResponse(SessionResponse):
    verification_required = serializers.BooleanField()


class LoginInput(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    otp = serializers.CharField(required=False, write_only=True)


class ProfileInput(serializers.Serializer):
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)


class PasswordInput(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)


class Me(APIView):
    serializer_class = SessionResponse
    permission_classes = [AllowAny]
    def get(self, request):
        return Response(session(request))


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    class Meta:
        model = User
        fields = ["username", "password", "first_name", "last_name", "email"]


def password_policy(value, user):
    try:
        validate_password(value, user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"password": exc.messages})


@method_decorator(csrf_protect, name="dispatch")
class PublicAccount(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle, AccountThrottle]


class Register(PublicAccount):
    @extend_schema(request=RegisterSerializer, responses={201: RegisteredResponse})
    def post(self, request):
        if request.user.is_authenticated:
            raise serializers.ValidationError("Sign out before creating an account.")
        form = RegisterSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        data = dict(form.validated_data)
        password = data.pop("password")
        user = User(**data)
        password_policy(password, user)
        user.set_password(password)
        try:
            with transaction.atomic():
                user.save()
                PatientProfile.objects.create(user=user)
                audit(user, "account.registered", user)
        except IntegrityError:
            raise serializers.ValidationError("The username is unavailable.")
        from identity.services import registration_verification
        pending = registration_verification(user)
        if not pending:
            login(request, user)
        return Response({**session(request), "verification_required": pending}, status=201)


class Login(PublicAccount):
    @extend_schema(request=LoginInput, responses={200: SessionResponse})
    def post(self, request):
        user = authenticate(request, username=request.data.get("username"), password=request.data.get("password"))
        if not user:
            return Response({"detail": "Invalid sign-in details."}, status=400)
        from identity.services import complete_login
        response = complete_login(request, user, request.data.get("otp"))
        if response is not None:
            return response
        audit(user, "account.login", user, user.location_id)
        return Response(session(request))


class Logout(APIView):
    @extend_schema(request=None, responses={200: SessionResponse})
    def post(self, request):
        logout(request)
        return Response(session(request))


class Profile(APIView):
    @extend_schema(request=ProfileInput, responses={200: SessionResponse})
    def patch(self, request):
        user = request.user
        if "email" in request.data and str(request.data["email"]).lower() != user.email.lower():
            raise serializers.ValidationError({"email": "Contact an administrator to change your verified address."})
        for k in ("first_name", "last_name"):
            if k in request.data:
                setattr(user,k,serializers.CharField(max_length=150).run_validation(request.data[k]))
        user.save(update_fields=["first_name", "last_name"])
        audit(user, "account.profile", user, user.location_id)
        return Response(session(request))


class Password(APIView):
    throttle_classes = [AccountThrottle]
    @extend_schema(request=PasswordInput, responses={200: SessionResponse})
    def post(self, request):
        if not request.user.check_password(request.data.get("old_password", "")):
            raise serializers.ValidationError("Current password is incorrect.")
        value = serializers.CharField(max_length=128, trim_whitespace=False).run_validation(request.data.get("password"))
        password_policy(value, request.user)
        request.user.set_password(value)
        request.user.save(update_fields=["password"])
        update_session_auth_hash(request, request.user)
        audit(request.user, "account.password", request.user, request.user.location_id)
        return Response(session(request))
