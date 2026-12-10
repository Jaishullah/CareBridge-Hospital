"""Schema for the four action routes sharing the revision-locked write handler."""
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers
from .inputs import ExportConsentInput, Documentation, Revision


class Started(serializers.Serializer):
    id = serializers.UUIDField()


class ActionSchema(AutoSchema):
    def get_request_serializer(self):
        action = self.path.rstrip("/").rsplit("/", 1)[-1]
        return {"entries": Documentation, "sign": Revision, "consent": ExportConsentInput, "export": None}[action]

    def get_response_serializers(self):
        if self.path.endswith("/export/"):
            return {(200, "application/fhir+json"): OpenApiTypes.OBJECT}
        return Revision
