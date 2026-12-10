"""R4 collection export for a single signed encounter. No network transmission."""
from uuid import UUID, uuid5
from .inputs import VITALS

NAMESPACE = UUID("6699277d-a299-4305-ac24-ae677fe266ed")


def collection(visit):
    items = []

    def add(kind, key, **fields):
        uid = str(uuid5(NAMESPACE, f"{kind}/{key}"))
        ref = "urn:uuid:" + uid
        items.append({"fullUrl": ref, "resource": {"resourceType": kind, "id": uid, **fields}})
        return {"reference": ref}

    patient = visit.patient
    subject = add("Patient", patient.pk, name=[{"text": patient.get_full_name() or patient.username}])
    doctor = add("Practitioner", visit.doctor.user_id or visit.doctor_id, name=[{"text": visit.doctor.name}])
    ed = getattr(visit, "visit", None)
    start = ed.arrived if ed else visit.started
    end = ed.departed if ed else visit.signed
    encounter = add("Encounter", visit.pk, status="finished" if end else "in-progress", subject=subject,
                    **{"class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "EMER" if ed else "AMB"}},
                    period={"start": start.isoformat(), **({"end":end.isoformat()} if end else {})},
                    participant=[{"individual": doctor}])
    for entry in visit.entries.filter(correction__isnull=True, withdrawal__isnull=True).order_by("pk"):
        f = entry.fields
        if entry.kind == "vital":
            code, unit = VITALS[f["measurement"]]
            add("Observation", entry.pk, status="final", subject=subject, encounter=encounter,
                effectiveDateTime=f.get("observed_at",entry.created.isoformat()), code={"coding": [{"system": "http://loinc.org", "code": code}]},
                valueQuantity={"value": float(f["value"]), "code": unit, "unit": unit, "system": "http://unitsofmeasure.org"})
        elif entry.kind == "blood_pressure":
            components = [{"code":{"coding":[{"system":"http://loinc.org","code":code}]},
                           "valueQuantity":{"value":float(f[field]), "unit":"mmHg","system":"http://unitsofmeasure.org","code":"mm[Hg]"}}
                          for field,code in (("systolic","8480-6"),("diastolic","8462-4"))]
            add("Observation", entry.pk, status="final", subject=subject, encounter=encounter,
                effectiveDateTime=f.get("observed_at",entry.created.isoformat()),code={"coding":[{"system":"http://loinc.org","code":"85354-9"}]},
                component=components)
        elif entry.kind == "diagnosis":
            add("Condition", entry.pk, subject=subject, encounter=encounter, code={"text": f["condition"]},
                clinicalStatus={"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                                            "code": "resolved" if f["status"] == "resolved" else "active"}]},
                verificationStatus={"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                                                "code": "provisional" if f["status"] == "provisional" else "confirmed"}]})
        elif entry.kind == "allergy":
            add("AllergyIntolerance", entry.pk, patient=subject, encounter=encounter, code={"text": f["substance"]},
                verificationStatus={"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification",
                                                "code": "refuted" if f["status"] == "refuted" else ("confirmed" if f.get("verification") == "confirmed" else "unconfirmed")}]},
                clinicalStatus={"coding": [{"system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                                            "code": "active" if f["status"] == "active" else "inactive"}]},
                reaction=[{"manifestation": [{"text": f["reaction"]}]}])
    return {"resourceType": "Bundle", "type": "collection", "entry": items}
