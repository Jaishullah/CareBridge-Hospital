# Boarding and physical inpatient admission

The boarding count is open visits with disposition admission. The boarding interval starts at the decision timestamp and ends at documented physical departure. Use the existing Inpatient request, approval, reservation and admission actions. An admission decision or reservation cannot vacate the ED bay. The receiving inpatient admission command locks the ED visit, checks handover and releases the ED space within the same transaction that creates the stay and inpatient placement. A failed admission rolls back the whole transaction.
