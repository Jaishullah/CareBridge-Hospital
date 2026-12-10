from django.contrib.auth import logout
from django.utils.cache import add_never_cache_headers
from django.http import HttpResponseRedirect, JsonResponse
from .models import Authenticator
from .services import privileged


class PrivilegedFactorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and privileged(user):
            revision = Authenticator.objects.filter(user=user).values_list("revision", flat=True).first()
            if not revision or request.session.get("mfa_revision") != str(revision):
                logout(request)
                return JsonResponse({"detail":"Sign in with your authenticator."},status=403)
        if request.path.startswith("/admin/") and user.is_authenticated and not user.is_superuser:
            return JsonResponse({"detail": "System administrator access required."}, status=403)
        if request.path.rstrip("/") == "/admin/login":
            if request.user.is_authenticated and request.user.is_staff:
                return HttpResponseRedirect("/admin/")
            return HttpResponseRedirect("/#/login")
        response = self.get_response(request)
        if request.path.startswith("/api/") and (user.is_authenticated or request.path.startswith("/api/v1/auth/")):
            add_never_cache_headers(response)
        return response
