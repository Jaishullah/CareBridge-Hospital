from rest_framework import serializers as s

from nursing.views import ExplicitTime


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


EXCEPTIONAL_DEPARTURE_KINDS = ["before-evaluation", "patient-directed"]


class ExceptionalDeparture(Narrative):
    kind = s.ChoiceField(choices=EXCEPTIONAL_DEPARTURE_KINDS)
    departed_at = s.DateTimeField()

    def validate_departed_at(self, value):
        return value.isoformat()


class DepartureCorrection(ExceptionalDeparture):
    kind = s.ChoiceField(choices=EXCEPTIONAL_DEPARTURE_KINDS, required=False)
    original_event = s.IntegerField(min_value=1)
    previous_event = s.IntegerField(min_value=1, required=False)


class EDHandover(Narrative):
    recipient = s.IntegerField(min_value=1)


class ConsultationDeadline(Narrative):
    consultation = s.UUIDField()
    response_due_at = s.DateTimeField()

    def validate_consultation(self, value):
        return str(value)

    def validate_response_due_at(self, value):
        return value.isoformat()


class ConsultationEscalation(EDHandover):
    consultation = s.UUIDField()

    def validate_consultation(self, value):
        return str(value)


class ObservationPlan(EDHandover):
    review_at = s.DateTimeField()

    def validate_review_at(self, value):
        return value.isoformat()


class CampusTransferOffer(Narrative):
    receiving_duty = s.IntegerField(min_value=1)


class CampusTransferAction(Command):
    transfer = s.IntegerField(min_value=1)


class CampusTransferClosure(CampusTransferAction):
    reason = s.CharField(max_length=500)


class ReceiveCampusTransfer(CampusTransferAction):
    patient_reference = s.CharField(max_length=32)
    patient_name = s.CharField(max_length=200)
    source_departed_at = ExplicitTime()


class SafeguardingNote(Narrative):
    category = s.ChoiceField(choices=["safeguarding", "special-population"])
    original_record = s.IntegerField(min_value=1, required=False)


class ResuscitationTime(Narrative):
    observed_at = ExplicitTime()

    def validate_observed_at(self, value):
        return value.isoformat()


class ResuscitationEvent(ResuscitationTime):
    kind = s.ChoiceField(choices=["observation", "intervention", "team-update"])


class ResuscitationAddendum(Narrative):
    original_event = s.IntegerField(min_value=1)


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


class OperationalReason(Command):
    reason = s.CharField(max_length=500)


class OperationalWindow(OperationalReason):
    expires = s.DateTimeField()

    def validate_expires(self, value):
        return value.isoformat()


class DeclareCapacity(OperationalWindow):
    staffed_bays = s.IntegerField(min_value=0, max_value=32767)
    area = s.CharField(max_length=80, required=False)
    temporary_bays = s.CharField(max_length=2000, required=False)

    def validate_temporary_bays(self, value):
        labels = [line.strip() for line in value.splitlines() if line.strip()]
        if len(labels) > 40 or any(len(label) > 80 for label in labels) or len(set(labels)) != len(labels):
            raise s.ValidationError("Enter up to 40 unique bay labels, each at most 80 characters, one per line.")
        return labels


class FinishCapacity(OperationalReason):
    declaration = s.IntegerField(min_value=1)


class GrantSurgeDuty(OperationalWindow):
    staff = s.IntegerField(min_value=1)


class FinishSurgeDuty(OperationalReason):
    duty = s.IntegerField(min_value=1)


class CloseFollowup(Command):
    review = s.IntegerField(min_value=1)
    detail = s.CharField(max_length=1000)


SCHEMAS = {
    "declare-capacity": DeclareCapacity,
    "finish-capacity": FinishCapacity,
    "grant-surge-duty": GrantSurgeDuty,
    "finish-surge-duty": FinishSurgeDuty,
    "review-discharge": EDHandover,
    "close-followup": CloseFollowup,
    "offer-result-follow-up": EDHandover,
    "accept-result-follow-up": Ack,
    "close-result-follow-up": Narrative,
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
    "record-exceptional-departure": ExceptionalDeparture,
    "correct-departure": DepartureCorrection,
    "handover": EDHandover,
    "acknowledge": Ack,
    "prehospital": Prehospital,
    "offer-campus-transfer": CampusTransferOffer,
    "accept-campus-transfer": CampusTransferAction,
    "decline-campus-transfer": CampusTransferClosure,
    "withdraw-campus-transfer": CampusTransferClosure,
    "receive-campus-transfer": ReceiveCampusTransfer,
    "record-safeguarding": SafeguardingNote,
    "resuscitation-start": ResuscitationTime,
    "resuscitation-event": ResuscitationEvent,
    "resuscitation-end": ResuscitationTime,
    "resuscitation-addendum": ResuscitationAddendum,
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
    "observation-plan": ObservationPlan,
    "consultation-deadline": ConsultationDeadline,
    "escalate-consultation": ConsultationEscalation,
    "complete-task": Ack,
}
