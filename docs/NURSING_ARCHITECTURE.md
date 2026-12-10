# Nursing architecture

The authenticated Flutter dashboard discovers commands from Django. Commands validate inputs, take the shared PostgreSQL ADT transaction lock, reload the actor and check care relationships. Nursing links a published shift to the inpatient placement and its time-limited EHR assignment. EHR owns chart entries. Nursing owns medication occurrences and actual outcomes. Broad write serialization limits throughput.
