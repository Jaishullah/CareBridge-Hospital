# Pharmacy and medication review

A doctor's chart shows prescriptions they issued at their campus for this patient. A patient sees their own prescription history. The clinical problem list and patient-reported medication statements are distinct from medication orders and quantities dispensed. Stopped or uncertain use may be documented without altering pharmacy balances.

The chart hashes the actual displayed prescription fields plus reported-entry identities in stable order. A review resubmits that digest and the encounter revision. The server independently reconstructs the review scope and rejects mismatches. A successful review stores immutable order facts and references to immutable statements along with the reviewer, time, outcome and explanation. Follow-up discrepancies use the existing authorized pharmacy workflow. The review endpoint does not prescribe, dispense, reverse, administer, or assert an interaction check.
