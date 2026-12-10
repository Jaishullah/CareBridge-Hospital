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
    if snapshot.get("unit"):
        observation["valueString"] += " " + snapshot["unit"]
    return diagnostic, observation
