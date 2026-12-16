"""Optional structural checks against the published HL7 R4 JSON schema archive."""
import json
import os
from functools import lru_cache
from zipfile import ZipFile


@lru_cache
def load_schema(archive):
    with ZipFile(archive) as package:
        return json.loads(package.read("fhir.schema.json"))


def assert_r4_schema(resource):
    archive = os.environ.get("CB_FHIR_SCHEMA")
    if archive:
        from jsonschema import Draft6Validator

        schema = load_schema(archive)
        concrete_schema = {key: value for key, value in schema.items() if key != "oneOf"}
        concrete_schema["$ref"] = "#/definitions/" + resource["resourceType"]
        Draft6Validator(concrete_schema).validate(resource)
