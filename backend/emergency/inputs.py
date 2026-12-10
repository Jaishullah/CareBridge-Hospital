from rest_framework import serializers as s


class Command(s.Serializer):
    request_key = s.UUIDField()
    unit = s.IntegerField(min_value=1)


class Arrival(Command):
    mode = s.ChoiceField(choices=["identified", "temporary"])
    patient = s.IntegerField(required=False, min_value=1)
    source = s.ChoiceField(
        choices=["walk-in", "ambulance", "referral", "transfer", "other"]
    )
    complaint = s.CharField(max_length=500, required=False)
    doctor = s.IntegerField(min_value=1, required=False)
    nurse = s.IntegerField(min_value=1, required=False)

    def validate(self, data):
        if (data["mode"] == "identified") != ("patient" in data):
            raise s.ValidationError(
                "Identified arrival requires one patient. Temporary arrival generates an identity."
            )
        return data


class Change(Command):
    visit = s.UUIDField()
    revision = s.IntegerField(min_value=1)


class Triage(Change):
    reassess_at = s.DateTimeField(required=False)

    def validate_reassess_at(self, value):
        from django.utils import timezone

        if value <= timezone.now():
            raise s.ValidationError("Select a future reassessment time.")
        return value.isoformat()

    rank = s.ChoiceField(choices=[1, 2, 3])
    reason = s.CharField(max_length=500)


class Move(Change):
    space = s.IntegerField(min_value=1)


class Narrative(Change):
    detail = s.CharField(max_length=1000)


DISPOSITIONS = ["discharge", "admission", "external-transfer"]


class EDDisposition(Narrative):
    outcome = s.ChoiceField(choices=DISPOSITIONS)


class EDHandover(Narrative):
    recipient = s.IntegerField(min_value=1)


class Ack(Change):
    event = s.IntegerField(min_value=1)


class Staff(Change):
    doctor = s.IntegerField(required=False, min_value=1)
    nurse = s.IntegerField(required=False, min_value=1)


class Clean(Command):
    space = s.IntegerField(min_value=1)


class Link(Narrative):
    patient = s.IntegerField(min_value=1)


class WardHandover(Narrative):
    admission_request = s.IntegerField(min_value=1)


class Prehospital(Narrative):
    source_reference = s.CharField(max_length=120)
    reported_by = s.CharField(max_length=120)
    observed_at = s.DateTimeField()

    def validate_observed_at(self, value):
        from django.utils import timezone

        if value > timezone.now():
            raise s.ValidationError("Reported observations cannot be in the future.")
        return value.isoformat()


class TransferAcceptance(Narrative):
    facility = s.CharField(max_length=160)
    accepting_contact = s.CharField(max_length=160)
    transport_reference = s.CharField(max_length=160)


class EDLaboratoryOrder(Change):
    test = s.IntegerField(min_value=1)
    notes = s.CharField(max_length=1000, required=False, default="")


class DispositionCorrection(EDDisposition):
    original_event = s.IntegerField(min_value=1)


class DischargeSummary(Change):
    instructions = s.CharField(max_length=1000)
    follow_up = s.CharField(max_length=1000)
    outstanding = s.CharField(max_length=500)


class SpaceWorkflow(Clean):
    step = s.ChoiceField(
        choices=[
            "assign-cleaning",
            "start-cleaning",
            "finish-cleaning",
            "inspect",
            "maintenance",
            "restore",
        ]
    )
    reason = s.CharField(max_length=500)
    cleaner = s.IntegerField(required=False, min_value=1)


class CloseFollowup(Command):
    review = s.IntegerField(min_value=1)
    detail = s.CharField(max_length=1000)


SCHEMAS = {
    "review-discharge": EDHandover,
    "close-followup": CloseFollowup,
    "offer-coverage": EDHandover,
    "accept-coverage": Ack,
    "review-link": Narrative,
    "reverse-link": Ack,
    "space-workflow": SpaceWorkflow,
    "arrive": Arrival,
    "assign-team": Staff,
    "triage": Triage,
    "move": Move,
    "decide": EDDisposition,
    "depart": Narrative,
    "handover": EDHandover,
    "acknowledge": Ack,
    "prehospital": Prehospital,
    "observation-start": Narrative,
    "observation-end": Narrative,
    "accept-transfer": TransferAcceptance,
    "procedure": Narrative,
    "escalate": EDHandover,
    "clean": Clean,
    "link-identity": Link,
    "ward-handover": WardHandover,
    "laboratory-order": EDLaboratoryOrder,
    "correct-decision": DispositionCorrection,
    "discharge-summary": DischargeSummary,
    "observation-task": EDHandover,
    "complete-task": Ack,
}
