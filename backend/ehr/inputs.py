from rest_framework import serializers as s


class ClinicalText(s.Serializer):
    subject = s.CharField(max_length=160)
    detail = s.CharField(max_length=4000)


class Note(ClinicalText):
    note_type = s.ChoiceField(
        choices=["consultation", "progress", "follow-up", "procedure", "discharge"], required=False
    )


class Problem(s.Serializer):
    condition = s.CharField(max_length=160)
    status = s.ChoiceField(choices=["active", "resolved", "historical", "entered in error"])
    onset = s.CharField(max_length=80, required=False)


class AllergyReview(s.Serializer):
    assessment = s.ChoiceField(
        choices=["allergies reported", "none reported during review", "unknown", "incomplete"]
    )
    source = s.ChoiceField(choices=["patient", "caregiver", "clinical record"])
    comment = s.CharField(max_length=500)


class History(ClinicalText):
    source = s.ChoiceField(choices=["patient", "caregiver", "clinical record"], required=False)
    verification = s.ChoiceField(choices=["reported", "verified", "entered in error"], required=False)
    category = s.ChoiceField(
        choices=[
            "medical",
            "surgical",
            "family",
            "social",
            "hospitalization",
            "immunization",
            "risk factor",
        ]
    )


class Allergy(s.Serializer):
    severity = s.ChoiceField(choices=["mild", "moderate", "severe", "unknown"], required=False)
    verification = s.ChoiceField(choices=["reported", "confirmed"], required=False)
    substance = s.CharField(max_length=160)
    reaction = s.CharField(max_length=500)
    status = s.ChoiceField(choices=["active", "inactive", "refuted"])


class Diagnosis(s.Serializer):
    condition = s.CharField(max_length=160)
    status = s.ChoiceField(choices=["provisional", "confirmed", "resolved"])


class Plan(s.Serializer):
    status = s.ChoiceField(choices=["planned", "active", "completed", "cancelled"], required=False)
    goal = s.CharField(max_length=500)
    action = s.CharField(max_length=2000)
    follow_up = s.CharField(max_length=500)


class Medication(s.Serializer):
    medicine = s.CharField(max_length=160)
    source = s.ChoiceField(choices=["patient", "caregiver", "external record"])
    status = s.ChoiceField(choices=["taking", "stopped", "unknown"])


# Store a fixed unit per observation. These identifiers describe observations,
# never clinical interpretation, alerts, or dosing guidance.
VITALS = {
    "respiratory_rate": ("9279-1", "/min"),
    "heart_rate": ("8867-4", "/min"),
    "temperature": ("8310-5", "Cel"),
    "weight": ("29463-7", "kg"),
    "height": ("8302-2", "cm"),
    "oxygen_saturation": ("2708-6", "%"),
}


class ObservationTime(s.Serializer):
    observed_at = s.DateTimeField(required=False)

    def validate_observed_at(self, value):
        from django.utils import timezone

        if value > timezone.now():
            raise s.ValidationError("Observation time cannot be in the future.")
        return value.isoformat()


class BloodPressure(ObservationTime):
    systolic = s.DecimalField(max_digits=6, decimal_places=1, min_value=0)
    diastolic = s.DecimalField(max_digits=6, decimal_places=1, min_value=0)

    def validate(self, attrs):
        return {**attrs, "systolic": str(attrs["systolic"]), "diastolic": str(attrs["diastolic"])}


class Vital(ObservationTime):
    measurement = s.ChoiceField(choices=list(VITALS))
    value = s.DecimalField(max_digits=8, decimal_places=2, min_value=0)

    def validate(self, attrs):
        if attrs["measurement"] == "oxygen_saturation" and attrs["value"] > 100:
            raise s.ValidationError("Percentage must be at most 100.")
        attrs["value"] = str(attrs["value"])
        return attrs


KINDS = {
    "history": History,
    "allergy": Allergy,
    "diagnosis": Diagnosis,
    "vital": Vital,
    "blood_pressure": BloodPressure,
    "allergy_review": AllergyReview,
    "problem": Problem,
    "note": Note,
    "plan": Plan,
    "medication_history": Medication,
    "addendum": ClinicalText,
}


DOCUMENTATION_KINDS = tuple(KINDS)


class Revision(s.Serializer):
    revision = s.IntegerField(min_value=0)


class Documentation(Revision):
    kind = s.ChoiceField(choices=list(KINDS))
    fields = s.DictField()
    corrects = s.IntegerField(required=False, min_value=1)
    reason = s.CharField(required=False, max_length=300)

    def validate(self, attrs):
        record = KINDS[attrs["kind"]](data=attrs["fields"])
        if set(attrs["fields"]) - set(record.fields):
            raise s.ValidationError("Unexpected clinical field.")
        record.is_valid(raise_exception=True)
        attrs["fields"] = record.validated_data
        if bool(attrs.get("corrects")) != bool(attrs.get("reason")):
            raise s.ValidationError("A correction requires an entry and a reason.")
        return attrs


class ExportConsentInput(Revision):
    granted = s.BooleanField()
