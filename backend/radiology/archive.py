"""Read access to a campus-specific DICOMweb archive through authenticated RIS endpoints."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import APIException, NotFound, PermissionDenied
from rest_framework.response import Response

from care.services import Conflict, audit
from .views import Private
from .workflow import scoped


DICOM_JSON = "application/dicom+json"
JPEG = "image/jpeg"
PAGE_SIZE = 200
MAX_OFFSET = 10_000
MAX_FRAMES = 500
MAX_BYTES = 8 * 1024 * 1024

STUDY_UID = "0020000D"
SERIES_UID = "0020000E"
INSTANCE_UID = "00080018"
NUMBER_OF_FRAMES = "00280008"


class Unavailable(APIException):
    status_code = 503
    default_detail = "Archive unavailable or returned an unsupported response."


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def uid(value):
    if not isinstance(value, str) or len(value) > 64 or not re.fullmatch(
        r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*))+", value
    ):
        raise Conflict("Invalid DICOM identifier.")
    return value


def value(record, key):
    element = record.get(key)
    values = element.get("Value") if isinstance(element, dict) else None
    if not isinstance(values, list) or len(values) != 1:
        raise Conflict("Incomplete archive metadata.")
    return values[0]


def tag(record, key):
    result = value(record, key)
    if not isinstance(result, str):
        raise Conflict("Incomplete archive identity.")
    return result


def instance_row(record):
    row = {"series": uid(tag(record, SERIES_UID)), "instance": uid(tag(record, INSTANCE_UID))}
    if NUMBER_OF_FRAMES not in record:
        return row
    count = value(record, NUMBER_OF_FRAMES)
    if type(count) not in (int, str) or not re.fullmatch(r"[0-9]{1,12}", str(count).strip()) or int(count) < 1:
        raise Conflict("Invalid archive frame count.")
    count = int(count)
    if count > 1:
        row.update(frame_count=count, preview_frames=min(count, MAX_FRAMES))
    return row


class InventoryQuery(serializers.Serializer):
    view = serializers.ChoiceField(choices=("instances", "series"), default="instances")
    offset = serializers.IntegerField(min_value=0, max_value=MAX_OFFSET, default=0)
    series = serializers.CharField(max_length=64, required=False)

    def validate(self, data):
        if "series" in data and data["view"] == "series":
            raise serializers.ValidationError({"series": "Select an instance inventory to filter by series."})
        return data


class PreviewQuery(serializers.Serializer):
    frame = serializers.IntegerField(min_value=1, max_value=MAX_FRAMES, default=1)


class Archive:
    def __init__(self, order):
        config = settings.RIS_ARCHIVES.get(str(order.procedure.campus_id))
        if not config:
            raise Unavailable("Campus archive is unconfigured.")
        self.base = config["url"].rstrip("/")
        parsed = urlsplit(self.base)
        is_loopback = parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "localhost", "::1")
        if parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname or (
            parsed.scheme != "https" and not is_loopback
        ):
            raise Unavailable("Invalid campus archive configuration.")
        self.headers = {}
        if config.get("authorization"):
            self.headers["Authorization"] = config["authorization"]
        self.order = order
        self.study = uid(order.study_uid or "")

    def fetch(self, path, mime):
        req = Request(self.base + "/" + path, headers={**self.headers, "Accept": mime})
        try:
            opener = build_opener(ProxyHandler({}), NoRedirect())
            with opener.open(req, timeout=5) as response:
                if mime == DICOM_JSON and response.status == 204:
                    return []
                if response.headers.get_content_type() != mime:
                    raise Unavailable()
                data = response.read(MAX_BYTES + 1)
                if len(data) > MAX_BYTES:
                    raise Unavailable()
        except HTTPError as exc:
            if exc.code == 404:
                raise NotFound("Study or image missing.") from None
            raise Unavailable() from None
        except (URLError, TimeoutError, OSError) as exc:
            raise Unavailable() from exc
        if mime == JPEG:
            if not data.startswith(b"\xff\xd8"):
                raise Unavailable()
            return data
        try:
            records = json.loads(data)
        except ValueError:
            raise Unavailable() from None
        if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
            raise Unavailable()
        return records

    def query(self, path, **params):
        return self.fetch(path + "?" + urlencode(params), DICOM_JSON)

    def reconcile(self):
        rows = self.query("studies", StudyInstanceUID=self.study, limit=2)
        if not rows:
            raise NotFound("Study missing from this campus archive.")
        identity = (self.study, f"CB-{self.order.encounter.patient_id:08d}", self.order.accession)
        if len(rows) != 1 or tuple(tag(rows[0], key) for key in (STUDY_UID, "00100020", "00080050")) != identity:
            raise Conflict("Archive identity requires review.")

    def inventory(self, view, offset, series=None):
        path = f"studies/{self.study}"
        if series is not None:
            path += f"/series/{uid(series)}"
        params = {"limit": PAGE_SIZE + 1, "offset": offset}
        if view == "instances":
            params["includefield"] = NUMBER_OF_FRAMES
        rows = self.query(f"{path}/{view}", **params)
        if len(rows) > PAGE_SIZE + 1:
            raise Unavailable("Archive did not honor the inventory page limit.")
        items = rows[:PAGE_SIZE]
        if view == "series":
            items = [{"series": uid(tag(row, SERIES_UID))} for row in items]
        else:
            items = [instance_row(row) for row in items]
            if series is not None and any(row["series"] != series for row in items):
                raise Conflict("Archive returned an instance from a different series.")
        next_offset = offset + PAGE_SIZE
        truncated = len(rows) > PAGE_SIZE
        return {
            "study": self.study,
            view: items,
            "truncated": truncated,
            "next_offset": next_offset if truncated and next_offset <= MAX_OFFSET else None,
        }

    def preview(self, series, instance, frame):
        path = f"studies/{self.study}/series/{uid(series)}/instances"
        rows = self.query(path, SOPInstanceUID=uid(instance), includefield=NUMBER_OF_FRAMES, limit=2)
        if not rows:
            raise NotFound()
        if len(rows) != 1:
            raise Conflict("Archive returned more than one matching instance.")
        row = instance_row(rows[0])
        if (row["series"], row["instance"]) != (series, instance):
            raise NotFound()
        if frame > row.get("preview_frames", 1):
            raise NotFound("Frame is outside the available preview range.")
        target = f"{path}/{instance}"
        if "preview_frames" in row:
            target += f"/frames/{frame}"
        return self.fetch(f"{target}/rendered", JPEG)


class Images(Private):
    def archive(self, request, pk):
        user = request.user
        if user.effective_role not in ("radiologist", "rad_tech"):
            raise PermissionDenied()
        order = get_object_or_404(scoped(user), pk=pk, study_uid__isnull=False)
        audit(user, "ris.image.request", order, user.location_id)
        archive = Archive(order)
        archive.reconcile()
        return archive

    @extend_schema(parameters=[InventoryQuery], responses=OpenApiTypes.OBJECT)
    def get(self, request, pk):
        query = InventoryQuery(data=request.query_params)
        query.is_valid(raise_exception=True)
        return Response(self.archive(request, pk).inventory(**query.validated_data))


class Preview(Images):
    @extend_schema(
        operation_id="radiology_instance_preview",
        parameters=[PreviewQuery],
        responses={(200, JPEG): OpenApiTypes.BINARY},
    )
    def get(self, request, pk, series, instance):
        query = PreviewQuery(data=request.query_params)
        query.is_valid(raise_exception=True)
        archive = self.archive(request, pk)
        data = archive.preview(series, instance, query.validated_data["frame"])
        return HttpResponse(data, content_type=JPEG)
