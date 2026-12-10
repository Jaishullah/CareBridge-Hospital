import hashlib
import json
from datetime import timedelta
from uuid import uuid4

from django.http import Http404
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError

from care.models import AuditEvent, Doctor, Notification, PatientProfile, User
from ehr.models import Encounter, NursingAssignment, Entry
from inpatient.models import Stay, Request as AdmissionRequest
from .models import Appointment, Event, IdentityLink, Placement, Receipt, Space, Visit


class Conflict(APIException):
    status_code = 409


ROLES = {
    "review-discharge": {"doctor"},
    "close-followup": {"doctor"},
    "offer-coverage": {"doctor"},
    "accept-coverage": {"doctor"},
    "review-link": {"admissions"},
    "reverse-link": {"ward_manager"},
    "arrive": {"receptionist", "doctor", "nurse"},
    "assign-team": {"ward_manager"},
    "link-identity": {"admissions"},
    "space-workflow": {"housekeeping", "ward_manager"},
    "clean": {"housekeeping"},
    "discharge-summary": {"doctor"},
    "correct-decision": {"doctor"},
    "laboratory-order": {"doctor"},
    "decide": {"doctor"},
    "accept-transfer": {"doctor"},
    "acknowledge": {"nurse", "doctor", "ward_manager"},
    "procedure": {"doctor"},
    "prehospital": {"nurse", "doctor"},
}
CLINICAL = {"doctor", "nurse"}


def grants(actor):
    if (
        not actor.is_authenticated
        or not actor.is_active
        or not actor.location_id
        or actor.effective_role
        not in {
            "receptionist",
            "admissions",
            "ward_manager",
            "doctor",
            "nurse",
            "housekeeping",
        }
    ):
        return Appointment.objects.none()
    return Appointment.objects.filter(
        user=actor,
        unit__department__location_id=actor.location_id,
        expires__gt=timezone.now(),
    )


def receiving_handovers(actor):
    from django.db.models import IntegerField
    from django.db.models.functions import Cast

    if (
        actor.effective_role != "ward_manager"
        or not actor.is_active
        or not actor.location_id
    ):
        return Event.objects.none()
    requests = AdmissionRequest.objects.filter(
        ward__manager=actor,
        ward__department__location_id=actor.location_id,
        status="approved",
    )
    return (
        Event.objects.filter(
            action="ward-handover",
            fields__recipient=actor.pk,
            visit__departed=None,
            visit__unit__department__location_id=actor.location_id,
        )
        .annotate(admission_id=Cast("fields__admission_request", IntegerField()))
        .filter(admission_id__in=requests.values("pk"))
    )


def target_staff(unit, role, pk):
    return get_object_or_404(
        User,
        pk=pk,
        role=role,
        location_id=unit.department.location_id,
        is_superuser=False,
        is_active=True,
        ed_grants__unit=unit,
        ed_grants__expires__gt=timezone.now(),
    )


def team(actor, visit):
    if actor.effective_role == "nurse" and actor.pk == visit.nurse_id:
        if not visit.encounter_id:
            return True
        return NursingAssignment.objects.filter(
            pk=visit.nursing_assignment_id,
            nurse=actor,
            revoked=None,
            expires__gt=timezone.now(),
        ).exists()
    return (
        actor.effective_role == "doctor"
        and visit.encounter_id
        and visit.encounter.doctor.user_id == actor.pk
    )


def assign(visit, actor, data):
    if "doctor" in data:
        user = target_staff(visit.unit, "doctor", data["doctor"])
        doctor = get_object_or_404(
            Doctor, user=user, location_id=visit.unit.department.location_id
        )
        if visit.encounter_id:
            raise Conflict("An EHR clinician already owns this encounter.")
        visit.encounter = Encounter.objects.create(
            patient=visit.patient,
            doctor=doctor,
            campus=doctor.location,
            opened_by=actor,
        )
    if "nurse" in data:
        visit.nurse = target_staff(visit.unit, "nurse", data["nurse"])
    if visit.encounter_id and visit.nurse_id:
        now = timezone.now()
        NursingAssignment.objects.filter(
            pk=visit.nursing_assignment_id, revoked=None
        ).update(revoked=now)
        grant = grants(visit.nurse).get(unit=visit.unit)
        visit.nursing_assignment = NursingAssignment.objects.create(
            encounter=visit.encounter,
            nurse=visit.nurse,
            assigned_by=actor,
            expires=min(grant.expires, now + timedelta(hours=12)),
        )


def campus_patients(actor):
    from care.models import Appointment as Booking

    return User.objects.filter(role="patient", is_active=True).filter(
        Q(location_id=actor.location_id)
        | Q(
            pk__in=Booking.objects.filter(slot__location_id=actor.location_id).values(
                "patient_id"
            )
        )
        | Q(
            pk__in=Encounter.objects.filter(campus_id=actor.location_id).values(
                "patient_id"
            )
        )
    )


def arrival(unit, actor, data):
    temporary = data["mode"] == "temporary"
    if temporary:
        patient = User.objects.create_user(
            username="ed-" + uuid4().hex,
            location_id=actor.location_id,
            role="patient",
            is_active=False,
        )
        PatientProfile.objects.create(user=patient)
    else:
        patient = get_object_or_404(campus_patients(actor), pk=data["patient"])
    visit = Visit.objects.create(
        unit=unit,
        patient=patient,
        source=data["source"],
        temporary=temporary,
        complaint=data.get("complaint", ""),
        arrived=timezone.now(),
    )
    assign(visit, actor, data)
    return visit


def release(visit, now):
    placement = (
        Placement.objects.select_for_update().filter(visit=visit, ended=None).first()
    )
    if placement:
        Space.objects.filter(pk=placement.space_id).update(status="turnover")
        placement.ended = now
        placement.save(update_fields=["ended"])


def transition(action, actor, grant, visit, data):
    now = timezone.now()
    if visit.departed or visit.revision != data["revision"]:
        raise Conflict("Visit closed or updated. Refresh the board.")
    if action == "triage":
        if not grant.triage or not grant.unit.demonstration_triage:
            raise PermissionDenied(
                "Triage requires an active assessment grant and a configured instrument."
            )
        visit.reassess_at = data.get("reassess_at")
        visit.rank = int(data["rank"])
        return {"instrument": "Synthetic queue demonstration v1"}
    if action == "link-identity":
        if (
            not visit.temporary
            or IdentityLink.objects.filter(visit=visit, revoked_at=None).exists()
        ):
            raise Conflict("Only an unresolved temporary identity may be linked.")
        patient = get_object_or_404(campus_patients(actor), pk=data["patient"])
        IdentityLink.objects.create(
            visit=visit,
            verified_patient=patient,
            verified_by=actor,
            evidence=data["detail"],
        )
    elif action == "review-link":
        link = get_object_or_404(IdentityLink, visit=visit, revoked_at=None)
        return {"link": link.pk}
    elif action == "reverse-link":
        link = get_object_or_404(IdentityLink, visit=visit, revoked_at=None)
        review = get_object_or_404(
            Event,
            visit=visit,
            pk=data["event"],
            action="review-link",
            fields__link=link.pk,
        )
        if review.actor_id == actor.pk:
            raise PermissionDenied("An independent reviewer is required.")
        link.revoked_at = now
        link.save(update_fields=["revoked_at"])
        return {"link": link.pk}
    elif action == "accept-coverage":
        offer = visit.events.filter(action="offer-coverage").order_by("-pk").first()
        if (
            not offer
            or offer.pk != data["event"]
            or offer.fields["recipient"] != actor.pk
        ):
            raise Conflict(
                "Only the recipient of the latest coverage offer may accept."
            )
        encounter = get_object_or_404(
            Encounter.objects.select_for_update(), pk=visit.encounter_id, signed=None
        )
        if (
            encounter.doctor.user_id != offer.actor_id
            or visit.events.filter(action=action, fields__event=offer.pk).exists()
        ):
            raise Conflict("Coverage has already changed.")
        doctor = get_object_or_404(Doctor, user=actor, location_id=actor.location_id)
        encounter.doctor = doctor
        encounter.revision += 1
        encounter.save(update_fields=["doctor", "revision"])
        return {"previous_physician": offer.actor_id, "receiving_physician": actor.pk}
    elif action == "assign-team":
        if not ("nurse" in data or "doctor" in data):
            raise ValidationError("Select a treating clinician.")
        assign(visit, actor, data)
    elif action == "complete-task":
        if not team(actor, visit):
            raise PermissionDenied()
        task = get_object_or_404(
            Event,
            visit=visit,
            pk=data["event"],
            action="observation-task",
            fields__recipient=actor.pk,
        )
        if visit.events.filter(action="complete-task", fields__event=task.pk).exists():
            raise Conflict("Task already completed.")
    elif action == "acknowledge":
        event = get_object_or_404(
            Event,
            visit=visit,
            pk=data["event"],
            action__in=["handover", "escalate", "ward-handover"],
            fields__recipient=actor.pk,
        )
        if event.action == "ward-handover":
            get_object_or_404(receiving_handovers(actor), pk=event.pk)
        if visit.events.filter(action="acknowledge", fields__event=event.pk).exists():
            raise Conflict("Already acknowledged.")
    elif not team(actor, visit):
        raise PermissionDenied("Current ED care assignment required.")
    elif action == "move":
        space = get_object_or_404(
            Space.objects.select_for_update(), pk=data["space"], unit=visit.unit
        )
        if space.status != "available":
            raise Conflict("Treatment space unavailable.")
        release(visit, now)
        Placement.objects.create(visit=visit, space=space)
        space.status = "occupied"
        space.save(update_fields=["status"])
    elif action == "ward-handover":
        from inpatient.models import Request

        pending = get_object_or_404(
            Request,
            pk=data["admission_request"],
            encounter=visit.encounter,
            ward__department__location_id=actor.location_id,
            status="approved",
        )
        if visit.disposition != "admission":
            raise Conflict("An inpatient disposition decision is required.")
        receiver = get_object_or_404(
            User,
            pk=pending.ward.manager_id,
            role="ward_manager",
            is_active=True,
            is_superuser=False,
            location_id=actor.location_id,
        )
        Notification.objects.create(
            user=receiver,
            message="Emergency transfer handover awaiting acknowledgement.",
        )
        return {"recipient": receiver.pk}
    elif action == "observation-task":
        recent = (
            visit.events.filter(action__in=["observation-start", "observation-end"])
            .order_by("-pk")
            .first()
        )
        if not recent or recent.action != "observation-start":
            raise Conflict(
                "Open an observation period before assigning an observation task."
            )
        if data["recipient"] not in (
            visit.nurse_id,
            visit.encounter.doctor.user_id if visit.encounter_id else None,
        ):
            raise PermissionDenied("Select a member of this care team.")
        Notification.objects.create(
            user_id=data["recipient"], message="ED observation task assigned."
        )
    elif action == "offer-coverage":
        receiver = target_staff(grant.unit, "doctor", data["recipient"])
        if receiver.pk == actor.pk or visit.encounter.signed:
            raise Conflict("Choose another physician for an open encounter.")
        get_object_or_404(Doctor, user=receiver, location_id=actor.location_id)
        Notification.objects.create(
            user=receiver, message="ED physician coverage awaiting explicit acceptance."
        )
    elif action in {"handover", "escalate"}:
        recipient = get_object_or_404(
            User,
            pk=data["recipient"],
            role__in=CLINICAL,
            is_active=True,
            is_superuser=False,
            location_id=actor.location_id,
            ed_grants__unit=grant.unit,
            ed_grants__expires__gt=now,
        )
        if recipient == actor:
            raise ValidationError("Select a different receiving clinician.")
        Notification.objects.create(
            user=recipient,
            message="Emergency department communication awaiting acknowledgement.",
        )
    elif action == "prehospital" and visit.source not in {
        "ambulance",
        "transfer",
        "referral",
    }:
        raise Conflict(
            "A prehospital source requires a referral, transfer or ambulance arrival."
        )
    elif action == "laboratory-order":
        from laboratory.services import order_tests

        order, _ = order_tests(
            actor,
            {
                "request_key": data["request_key"],
                "tests": [data["test"]],
                "panels": [],
                "notes": data["notes"],
            },
            ed_visit=visit,
        )
        return {"laboratory_order": order.pk}
    elif action == "procedure":
        encounter = get_object_or_404(
            Encounter.objects.select_for_update(), pk=visit.encounter_id
        )
        if encounter.signed:
            raise Conflict(
                "Use the authorized EHR amendment workflow for signed encounters."
            )
        entry = Entry.objects.create(
            encounter=encounter,
            author=actor,
            kind="note",
            fields={
                "note_type": "procedure",
                "subject": "Emergency procedure documentation",
                "detail": data["detail"],
            },
        )
        encounter.revision += 1
        encounter.save(update_fields=["revision"])
        return {"entry": entry.pk}
    elif action.startswith("observation-"):
        latest = (
            visit.events.filter(action__in=["observation-start", "observation-end"])
            .order_by("-id")
            .first()
        )
        if (action == "observation-end") != bool(
            latest and latest.action == "observation-start"
        ):
            raise Conflict("Invalid observation period transition.")
    elif action == "review-discharge":
        from .models import DischargeReview
        from ehr.models import MedicationReview

        if visit.disposition != "discharge":
            raise Conflict("Record a discharge decision first.")

        summary = (
            visit.encounter.entries.filter(
                kind="note",
                fields__note_type="discharge",
                withdrawal__isnull=True,
                correction__isnull=True,
            )
            .order_by("-pk")
            .first()
        )
        med = (
            MedicationReview.objects.filter(encounter=visit.encounter)
            .order_by("-pk")
            .first()
        )
        if not summary or not med or med.outcome != "reviewed":
            raise Conflict(
                "Complete the discharge summary and EHR medication review first."
            )
        owner = target_staff(visit.unit, "doctor", data["recipient"])
        review = DischargeReview.objects.create(
            visit=visit,
            physician=actor,
            summary=summary,
            medication_review=med,
            owner=owner,
            outstanding=data["detail"],
        )
        Notification.objects.create(
            user=owner, message="ED discharge follow-up assigned."
        )
        return {"review": review.pk}
    elif action == "discharge-summary":
        encounter = get_object_or_404(
            Encounter.objects.select_for_update(), pk=visit.encounter_id
        )
        if encounter.signed:
            raise Conflict("Use the signed EHR addendum workflow.")
        text = (
            "Instructions\n"
            + data["instructions"]
            + "\nFollow-up\n"
            + data["follow_up"]
            + "\nOutstanding items\n"
            + data["outstanding"]
        )
        entry = Entry.objects.create(
            encounter=encounter,
            author=actor,
            kind="note",
            fields={
                "note_type": "discharge",
                "subject": "Emergency discharge summary",
                "detail": text,
            },
        )
        encounter.revision += 1
        encounter.save(update_fields=["revision"])
        return {"entry": entry.pk}
    elif action == "correct-decision":
        original = (
            visit.events.filter(action__in=["decide", "correct-decision"])
            .order_by("-pk")
            .first()
        )
        if not original or original.pk != data["original_event"]:
            raise Conflict("Select the current disposition decision for correction.")
        from inpatient.models import Request

        if (
            visit.encounter_id
            and Request.objects.filter(
                encounter=visit.encounter,
                status__in=["pending", "approved", "admitted"],
            ).exists()
        ):
            raise Conflict(
                "Resolve the active inpatient request before changing disposition."
            )
        if visit.disposition == data["outcome"]:
            raise ValidationError("Select a changed disposition.")
        visit.disposition, visit.decided = data["outcome"], now
    elif action == "decide":
        if visit.disposition:
            raise Conflict("A disposition decision already exists.")
        visit.disposition, visit.decided = data["outcome"], now
    elif action == "accept-transfer" and visit.disposition != "external-transfer":
        raise Conflict("External transfer decision required.")
    elif action == "depart":
        if not visit.disposition:
            raise Conflict("A clinician disposition decision is required.")
        if (
            visit.disposition == "admission"
            and not Stay.objects.filter(
                patient=visit.patient,
                request__encounter=visit.encounter,
                departed=None,
                placements__ended=None,
                placements__isnull=False,
            ).exists()
        ):
            raise Conflict("Awaiting inpatient placement. Patient remains in ED.")
        if (
            visit.disposition == "external-transfer"
            and not visit.events.filter(
                action="accept-transfer", recorded__gte=visit.decided
            ).exists()
        ):
            raise Conflict("Document receiving facility acceptance first.")
        if visit.disposition == "discharge":
            from .models import DischargeReview

            latest = (
                DischargeReview.objects.filter(
                    visit=visit,
                    created__gte=visit.decided,
                    closed=None,
                    summary__withdrawal__isnull=True,
                    summary__correction__isnull=True,
                )
                .order_by("-pk")
                .first()
            )
            if (
                not latest
                or visit.encounter.medication_reviews.order_by("-pk")
                .values_list("pk", flat=True)
                .first()
                != latest.medication_review_id
                or not grants(latest.owner).filter(unit=visit.unit).exists()
            ):
                raise Conflict(
                    "A discharge review and named follow-up owner are required."
                )
        visit.departed = now
        release(visit, now)
        if visit.encounter_id:
            NursingAssignment.objects.filter(
                pk=visit.nursing_assignment_id, revoked=None
            ).update(revoked=now)
    return {}


@transaction.atomic
def execute(actor, action, data):
    actor = User.objects.select_for_update().get(pk=actor.pk)
    grant = grants(actor).filter(unit_id=data["unit"]).first()
    if grant is None:
        if action != "acknowledge":
            raise Http404()
        addressed = get_object_or_404(
            receiving_handovers(actor),
            pk=data["event"],
            visit_id=data["visit"],
            visit__unit_id=data["unit"],
        )
        unit = addressed.visit.unit
    else:
        unit = grant.unit
    if actor.effective_role not in ROLES.get(action, CLINICAL):
        raise PermissionDenied()
    digest = hashlib.sha256(
        json.dumps([action, data], default=str, sort_keys=True).encode()
    ).hexdigest()
    prior = Receipt.objects.filter(actor=actor, key=data["request_key"]).first()
    if prior:
        if prior.digest != digest:
            raise Conflict("Request key was used for a different command.")
        return prior.response
    if action == "close-followup":
        from .models import DischargeReview

        review = get_object_or_404(
            DischargeReview.objects.select_for_update(),
            pk=data["review"],
            visit__unit=unit,
            owner=actor,
            visit__departed__isnull=False,
        )
        if (
            DischargeReview.objects.filter(
                visit_id=review.visit_id, pk__gt=review.pk
            ).exists()
            or review.visit.disposition != "discharge"
            or review.created < review.visit.decided
        ):
            raise Conflict("This review has been superseded.")
        if review.closed:
            raise Conflict("Follow-up already closed.")
        review.closed = timezone.now()
        review.closure_note = data["detail"]
        review.save(update_fields=["closed", "closure_note"])
        event = Event.objects.create(
            visit=review.visit,
            actor=actor,
            action=action,
            actor_role=actor.effective_role,
            effective_at=review.closed,
            request_key=data["request_key"],
            fields={"review": review.pk},
        )
        result = {"event": event.pk, "visit": str(review.visit_id)}
    elif action in {"clean", "space-workflow"}:
        from .models import SpaceEvent

        space = get_object_or_404(
            Space.objects.select_for_update(), pk=data["space"], unit=unit
        )
        before = space.status
        step = data.get("step", "clean")
        transitions = {
            "assign-cleaning": ("ward_manager", ["turnover"], "assigned"),
            "start-cleaning": ("housekeeping", ["assigned"], "cleaning"),
            "finish-cleaning": ("housekeeping", ["cleaning"], "inspection"),
            "inspect": ("ward_manager", ["inspection"], "available"),
            "maintenance": (
                "ward_manager",
                ["available", "turnover", "inspection"],
                "maintenance",
            ),
            "restore": ("ward_manager", ["maintenance"], "turnover"),
            "clean": ("housekeeping", ["turnover"], "available"),
        }
        role, allowed, after = transitions[step]
        if actor.effective_role != role:
            raise PermissionDenied()
        if before not in allowed:
            raise Conflict("Treatment space changed or is unavailable for this step.")
        if step == "assign-cleaning":
            space.cleaner = target_staff(unit, "housekeeping", data.get("cleaner"))
        elif (
            step in {"start-cleaning", "finish-cleaning"}
            and space.cleaner_id != actor.pk
        ):
            raise PermissionDenied()
        elif after in {"available", "maintenance", "turnover"}:
            space.cleaner = None
        space.status = after
        space.save(update_fields=["status", "cleaner"])
        SpaceEvent.objects.create(
            space=space,
            actor=actor,
            actor_role=role,
            request_key=data["request_key"],
            before=before,
            after=after,
            reason=data.get("reason", "Cleaning confirmed"),
        )
        result = {"space": space.pk, "status": after}
    else:
        extra = {}
        if action == "arrive":
            visit = arrival(unit, actor, data)
        else:
            visit = get_object_or_404(
                Visit.objects.select_for_update(), pk=data["visit"], unit=unit
            )
            extra = transition(action, actor, grant, visit, data)
            visit.revision += 1
        visit.save()
        fields = {
            k: v
            for k, v in data.items()
            if k not in {"visit", "revision", "request_key", "unit"}
        }
        if action in {"procedure", "discharge-summary"}:
            fields = {}
        event = Event.objects.create(
            visit=visit,
            actor=actor,
            actor_role=actor.effective_role,
            effective_at=data.get("observed_at") or timezone.now(),
            request_key=data["request_key"],
            action=action,
            fields={**fields, **extra},
        )
        result = {"visit": str(visit.pk), "revision": visit.revision, "event": event.pk}
    AuditEvent.objects.create(
        actor=actor,
        location_id=actor.location_id,
        action="ed." + action,
        object_type="ed."
        + ("space" if action in {"clean", "space-workflow"} else "visit"),
        object_id=str(result.get("visit", result.get("space"))),
    )
    Receipt.objects.create(
        actor=actor,
        key=data["request_key"],
        digest=digest,
        response=result,
        unit=unit,
    )
    return result


def check_inpatient_handoff(admission):
    """Called inside the inpatient physical admission transaction."""
    visit = (
        Visit.objects.select_for_update()
        .filter(encounter_id=admission.encounter_id, departed=None)
        .first()
    )
    if visit is None:
        return None
    if visit.disposition != "admission":
        raise Conflict("Document the ED admission decision first.")
    sent = (
        visit.events.filter(
            action="ward-handover",
            fields__admission_request=admission.pk,
            fields__recipient=admission.ward.manager_id,
        )
        .order_by("-id")
        .first()
    )
    if (
        not sent
        or not visit.events.filter(
            action="acknowledge",
            actor_id=admission.ward.manager_id,
            fields__event=sent.pk,
        ).exists()
    ):
        raise Conflict(
            "Receiving ward acknowledgement required before physical admission."
        )
    return visit


def finish_inpatient_handoff(visit, actor, stay, command_key):
    if visit is None:
        return
    now = stay.started
    release(visit, now)
    NursingAssignment.objects.filter(
        pk=visit.nursing_assignment_id, revoked=None
    ).update(revoked=now)
    visit.departed = now
    visit.revision += 1
    visit.save(update_fields=["departed", "revision"])
    Event.objects.create(
        visit=visit,
        actor=actor,
        actor_role=actor.effective_role,
        effective_at=now,
        request_key=command_key,
        action="depart",
        fields={"inpatient_stay": stay.pk},
    )
    AuditEvent.objects.create(
        actor=actor,
        location_id=visit.unit.department.location_id,
        action="ed.inpatient.depart",
        object_type="ed.visit",
        object_id=str(visit.pk),
    )


def orderable_encounters(actor):
    """Retain prior module scope and require current clinical authority on ED visits."""
    from ehr.access import allowed

    return Encounter.objects.filter(
        Q(visit__isnull=True) | Q(pk__in=allowed(actor).values("pk")),
        campus_id=actor.location_id,
        doctor__user=actor,
        signed=None,
    )
