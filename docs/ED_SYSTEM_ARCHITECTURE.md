# Emergency department system architecture

The emergency Django app owns the ED visit, location history, duty appointment and event stream. Care supplies identity and campus. EHR owns the clinical encounter and signed clinical content. A provisional arrival can precede clinician assignment. A physician-owned EHR encounter is created when the team selects a physician. Refer to ED_DATABASE_DESIGN.md and ED_INTEGRATION_MATRIX.md.
