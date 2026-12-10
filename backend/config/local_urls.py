from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from django.urls import re_path
from django.views.decorators.http import require_safe
from .urls import urlpatterns as api_routes

ROOT = (Path(__file__).resolve().parents[2] / "frontend/build/web").resolve()


@require_safe
def flutter(request, resource=""):
    if not settings.DEBUG:
        raise Http404
    target = (ROOT / resource).resolve()
    if not target.is_relative_to(ROOT):
        raise Http404
    if not resource or (not target.is_file() and "." not in resource.rsplit("/", 1)[-1]):
        target = ROOT / "index.html"
    if not target.is_file():
        raise Http404
    response = FileResponse(target.open("rb"))
    if target.suffix == ".wasm":
        response["Content-Type"] = "application/wasm"
    return response


urlpatterns = [*api_routes, re_path(r"^(?!api/|admin/|static/)(?P<resource>.*)$", flutter)]
