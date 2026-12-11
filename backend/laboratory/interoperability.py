"""Local R4 mapping for adapter development. No network or external identifiers."""
def report_resources(report):
    """Map one released snapshot without disclosing later drafts or personal names."""
    if not report.released_at:
        raise ValueError("Release the report before mapping it for exchange.")
    snapshot = report.snapshot
    subject = {"reference": f"Patient/{snapshot['patient']}"}
    code = {"text": snapshot["name"]}
    status = "amended" if report.version > 1 else "final"
    reference = str(report.reference)
    observation = {
        "resourceType": "Observation", "id": reference, "status": status,
        "code": code, "subject": subject, "valueString": snapshot["value"],
    }
    diagnostic = {
        "resourceType": "DiagnosticReport", "id": reference, "status": status,
        "code": code, "subject": subject, "issued": report.released_at.isoformat(),
        "basedOn": [{"reference": f"ServiceRequest/{snapshot['reference']}"}],
        "performer": [{"reference": f"Practitioner/{snapshot['reviewer_id']}"}],
        "result": [{"reference": f"Observation/{reference}"}],
    }
    if snapshot.get("accession"):
        specimen = {"reference": f"Specimen/{snapshot['accession']}"}
        diagnostic["specimen"] = [specimen]
        observation["specimen"] = specimen
    if snapshot.get("flag")=="unavailable":
        observation.pop("valueString")
        observation["dataAbsentReason"] = {"text":snapshot["basis"]}
    elif snapshot.get("unit"):
        observation["valueString"] += " " + snapshot["unit"]
    return diagnostic, observation


def training_collection(report):
    """An in-process collection with local references for synthetic adapter tests."""
    diagnostic, observation = report_resources(report)
    snap = report.snapshot
    order = report.item.order
    campus = str(order.campus_id)
    organization = {"resourceType":"Organization","id":campus,"name":snap["campus"]}
    patient = {"resourceType":"Patient","id":str(snap["patient"])}
    request = {
        "resourceType":"ServiceRequest","id":snap["reference"],"status":"completed"
        if order.status=="completed" else "active","intent":"order",
        "subject":diagnostic["subject"],"requester":{"reference":f"Practitioner/{snap['doctor']}"},
        "performer":[{"reference":f"Organization/{campus}"}],
    }
    staff = [{"resourceType":"Practitioner","id":str(pk)}
             for pk in sorted({snap["doctor"],snap["reviewer_id"]})]
    resources = [organization,patient,*staff,request]
    if snap.get("accession"):
        specimen = {"resourceType":"Specimen","id":snap["accession"],"subject":diagnostic["subject"],
                    "request":[{"reference":f"ServiceRequest/{request['id']}"}]}
        if snap.get("collected_at"):
            specimen["collection"] = {"collectedDateTime":snap["collected_at"]}
        resources.append(specimen)
    resources.extend([observation,diagnostic])
    return {"resourceType":"Bundle","type":"collection","entry":[
        {"fullUrl":f"https://carebridge.invalid/fhir/{r['resourceType']}/{r['id']}","resource":r}
        for r in resources]}
