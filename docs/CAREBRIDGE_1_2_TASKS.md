# Phase status at build 4

| Prompt phases | Implemented and verified | Remaining gate or limitation |
|---|---|---|
| 0–3 source, architecture, data, identity | Separate extraction, source hash, existing identities, relational encounter anchors, migrations and chart identifier | Enterprise master-patient matching and governed identity merge |
| 4–6 history, allergies, encounter | Sourced histories, allergy review, booked and independent outpatient intake, draft/sign and amendments | Site terminology, enrollment policy, advanced inpatient/ED lifecycle |
| 7–10 physician documentation | Dashboard chart, note types, problems and diagnoses, numeric vitals and blood pressure, chronological/searchable records | Specialty-specific templates, validated clinical terminology, graphical trend analysis |
| 11–16 nursing, medication, CPOE, laboratory, plans, referrals | Explicit nursing grants and notes, review snapshots, local orders, safe laboratory adapter fixtures, goals/actions/status, minimum-necessary specialist handoff | Real LIS source, cross-facility routing, eMAR, care-plan task escalation |
| 17–21 documents, consent, security, emergency, audit | Restricted text/version downloads, local-export consent, server-enforced scopes, denial/access audit, immutable corrections | Binary uploads/scanning, legally validated clinical consent, independently governed emergency override |
| 22–27 UI, APIs, portal, interoperability and safety | Shared Flutter, protected portal, generated OpenAPI, limited R4 export, source-informed safeguards | Full accessibility and third-party interoperability assessment |
| 28–34 migrations, suites, workflows, security, performance, platforms | Populated PostgreSQL upgrade/restore, regression suites, race tests, compiled browser journey, local benchmark, Web release | Android SDK/license/device verification; multi-user soak; independent security assessment |
| 35 final Laboratory integration | Contract and staged merge runbook | BLOCKED BY EXTERNAL INPUT: completed Laboratory 1.1 code, schema and role agreements |
| 36–41 documentation and release | Reproducible test/benchmark instructions, audit, risk register, development ZIP, reports | Final integrated and clinical release gates remain open |
