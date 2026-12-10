# Pharmacy architecture

CareBridge records a fictional medicine's path from acquisition through the prescribing clinician, pharmacist review, issue and subsequent correction. Django authorizes every operation against the current user. PostgreSQL stores both the current state and the supporting records.

## Who can act

| Role | Pharmacy responsibility |
| --- | --- |
| Patient | Read prescriptions linked to their own appointments and the corresponding history. |
| Physician | Create an order for an eligible visit assigned to that physician. Read the orders they prescribed. |
| Receptionist | Manage scoped appointments and patient contact lookup. Clinical review stays with pharmacists. |
| Pharmacy technician | Receive inventory, request and receive purchases, and read operational stock information at the assigned campus. Prescription-level records require a clinical role. |
| Pharmacist | Review, decline, verify and dispense campus prescriptions. Receive inventory, place or release a batch hold, and participate in procurement. |
| Pharmacy manager | Manage store and supplier records, purchase approvals, transfer acceptance, recalls, stock counts and dispensing corrections at the assigned campus. A manager account cannot clinically verify or dispense. |
| Hospital administrator | Review scoped operational records at the assigned campus. |
| System administrator | Review all campuses and administer identities and the formulary. Clinical decisions still require the appropriate professional role. |

Staff enrollment uses the identity app's authenticator workflow. Use independent accounts to exercise manager approval and pharmacist review.

## Prescription lifecycle

1. The treating physician creates a prescription linked to a confirmed or completed appointment. The issuing campus is captured on the record. An item code, quantity, directions and request key identify the order.
2. A pharmacist at that campus verifies the order or declines it with a reason. Review records the actor and time. The patient can inspect the status through their own portal.
3. Dispensing compares the requested quantity with the remaining balance. A submitted barcode must match the catalogued medicine. A selected batch narrows the issue to that batch. Otherwise eligible batches in the selected store are consumed in earliest expiry order, with record ID breaking ties. Central pharmacy is the default store.
4. Each contributing batch produces a signed stock movement. A partial issue leaves an outstanding quantity. An insufficient total aborts the entire issue. An explicit request key protects partial issues and allows retry with the same inputs.
5. A manager corrects an erroneous issue by reversing the specific dispensing movement with a reason. The correction restores that quantity to the original batch, places the lot on hold and reopens the corresponding prescription quantity. A split-batch issue has one movement per batch. Inspect each movement before reversing it.

## Inventory and distribution

Central stock retains its original campus-scoped identity. Outpatient, inpatient and department stores carry their own balances. A store's campus governs access. A department store references a department from that campus. A local hold restricts one store's batch. A campus recall covers the same medicine and batch across the campus and prevents additional receipts of that recalled batch there.

A stock count submits the previously observed balance, physical count, reason and request key. The server rejects stale counts so the manager can refresh and repeat the count. A successful reconciliation records the signed difference in the ledger. The ledger also records zero-quantity control events, including holds.

A purchase begins as a request to a named supplier. A second account with the campus manager role approves it. Staff receive the full ordered quantity into one batch in central inventory. The record preserves requester, approver, receiver, batch and timestamps. Purchase splitting, supplier price lists, invoice matching and payables remain separate work.

A source manager requests a transfer to another store within the hospital. A pending request does not reserve stock. The receiving campus manager accepts it. The transaction locks stock, rechecks usable quantity and restrictions, and books matching negative and positive movements. The source manager can cancel a pending request. Physical shipment, courier handoff and in-transit custody require additional controls.

## Boundaries and evidence

The formulary is synthetic. The barcode field accepts item identifiers from manual entry or keyboard-emulating scanners; physical devices, GTIN parsing, serial numbers and patient wristband validation require separate tests. No interaction, dose or allergy engine authorizes a prescription. Validate physical issue, returns, recall response and controlled-drug procedures with accountable pharmacy staff before clinical use.

See [API documentation](API_DOCUMENTATION.md), [report definitions](PHARMACY_REPORTING.md) and [verification results](TEST_RESULTS.md).
