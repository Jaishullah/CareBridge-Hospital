# Pharmacy operating reports

The dashboard and reports read live PostgreSQL records. The service aggregates inventory by **campus and formulary item** across the campus stores. Quantity values retain the medicine's unit. One pack, tablet and bottle therefore appear on separate stocking lines. A medicine enters a campus inventory report after its first lot is recorded. Zero-balance lines then remain visible for replenishment.

## Access

Sign in with an assigned campus as pharmacist, pharmacy technician, pharmacy manager or hospital administrator. A system administrator sees all campuses by default and can filter with `?campus=<id>`. Other reporting roles can only request their assigned campus. Operational reports contain item and batch details, aggregate counts and purchasing information. Patient names, directions, prescriber identifiers and clinical review notes are excluded from the report responses.

## Dashboard

`GET /api/v1/pharmacy/dashboard/` returns the computation time, up to eight recent movements and the following measures.

| Measure | Definition |
| --- | --- |
| Open prescriptions | Pending review plus verified or partially dispensed prescriptions. Each order counts once. |
| Awaiting verification | Orders whose current status is Pending. |
| Dispensing queue | Verified and partially dispensed orders with quantities remaining according to the dispensing state machine. |
| Available lines | Campus–medicine combinations with a positive usable balance. |
| Low-stock lines | Recorded campus–medicine combinations at or below the formulary reorder level. |
| Near expiry | Positive-balance lots expiring today through 90 days ahead inclusive, using the configured local calendar date. |
| Expired, held and recalled | Separate counts of positive-balance lots in each condition. One lot can meet multiple conditions. |
| Pending transfers | Open transfers involving the campus as source or destination. Each transfer counts once in a combined view. |

Usable stock sums unexpired balances on lots with neither a hold nor a recall. This reporting rule follows the dispensing module's expiry-date convention. Clinical and operational owners must validate the convention, item units, reorder thresholds and store assignments before deployment.

## Paginated reports

`GET /api/v1/pharmacy/reports/<report>/` uses DRF page numbers. The default page contains 24 rows and the maximum is 100. Each row carries campus, item, detail, quantity, unit and status. Reports use consistent ordering to break ties. Page counts and results are evaluated when requested and may move as staff post new operations.

| Report | What each row measures |
| --- | --- |
| `inventory` | Usable balance per campus and medicine, with total on-hand units and reorder threshold in the detail. |
| `low-stock` | Inventory lines requiring replenishment under the configured threshold. |
| `expiry` | Positive balances already expired or expiring in the next 90 days, earliest expiry first. |
| `movements` | Stock ledger events, including signed quantity, batch and posting time. |
| `dispensing` | Issue and reversal ledger events, one row per affected lot. Negative units represent issues, positive units represent corrections. A split-lot issue can produce multiple rows. |
| `procurement` | Purchase request or order quantity, supplier and current status. |
| `activity` | Number of ledger events grouped by campus, local calendar day and event type for the last 30 calendar days. |

Dashboard reads use separate aggregate queries. Simultaneous warehouse activity can change a value between queries. These operational views support day-to-day decisions. A period-close reconciliation needs a controlled cutoff and reviewed count history.
