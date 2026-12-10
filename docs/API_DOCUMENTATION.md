# CareBridge REST API

All paths below are relative to `/api/v1/`. The running app serves its machine-readable schema at `schema/` and its interactive reference at `docs/`. See the packaged [OpenAPI schema](openapi.yaml) for serializer fields.

## Sessions, scope and pagination

The browser sends a same-origin Django session cookie. Fetch `GET auth/me/` and use the returned masked CSRF token in the `X-CSRFToken` header for browser mutations. Keep credentials, tokens and prescription directions out of URLs and logs. Page-number endpoints return `count`, `next`, `previous` and `results`; the default page contains 24 rows and `page_size` is capped at 100. Record identifiers in requests are references only. Backend permission and object-scope checks decide visibility.

| Hospital resource | Methods and use |
| --- | --- |
| `doctors/`, `departments/`, `locations/` | Public lists and details. Authorized administrators manage applicable records. Directory lookups support search and pagination. |
| `pages/`, `articles/`, `settings/`, `inquiries/` | Published visitor content, branding, hospital contact details and contact submissions. |
| `slots/` | GET available slots. POST an authorized future slot in the physician's campus. |
| `appointments/`, `appointments/{id}/change/` | Read visible appointments, create a patient booking, or submit a permitted status or slot change. |
| `appointments/lookup/` | POST a staff search term in the body. The response is limited to the caller's visible appointments. |
| `notifications/`, `admin/users/`, `admin/stats/`, `admin/audit/` | Personal notifications, staff directory, scoped counts and operational audit. |
| `auth/register/`, `auth/login/`, `auth/logout/`, `auth/me/`, `auth/profile/`, `auth/password/` | Session, profile and password flows. Privileged login also accepts a time-based authenticator code. |
| `auth/password-reset/`, `auth/password-reset/confirm/`, `auth/verify/resend/`, `auth/verify/` | Email verification and account recovery. |

## Pharmacy resources

All pharmacy paths have a `pharmacy/` prefix. A request key is a client-generated UUID. Retain the same key and body when retrying one logical operation, and use a new key for a new transaction.

| Resource | Request |
| --- | --- |
| `formulary/` | GET searchable medicines, including code, unit, form, strength, barcode and reorder level. |
| `orders/` | GET visible prescriptions. POST `appointment, code, quantity, directions, request_key` as the treating physician. |
| `orders/{id}/history/` | GET paginated lifecycle actions for a visible prescription. |
| `orders/{id}/process/` | POST `decision` equal to Verify, Decline or Dispense. Decline requires `note`. Dispense accepts `quantity, store, lot, barcode, request_key`. Partial issues require a key. |
| `stock/`, `stock/receive/` | GET stock with `search`, `code` or `filter` (usable, expiring, expired, held, recalled). POST a receipt with `code, lot, expiry, quantity, request_key` and optional `store`. |
| `stock/{id}/hold/`, `stock/{id}/recall/` | POST `held, note` for a hold or release. POST `note` to recall the medicine batch at the campus. |
| `stock/{id}/reconcile/` | POST `expected_balance, counted, note, request_key`. Refresh and recount after a stale-balance error. |
| `ledger/`, `ledger/{id}/reverse/` | GET stock movements. POST `note, request_key` to reverse a selected dispensing movement. |
| `stores/`, `suppliers/` | GET available records. A manager can POST a store (`name, kind`, department when applicable) or a supplier (`name`). |
| `purchases/`, `purchases/{id}/approve/`, `purchases/{id}/receive/` | POST `supplier, code, quantity, request_key`, POST approval with an empty body, or POST receipt with `lot, expiry`. GET purchases filtered by `supplier` for supplier history. |
| `transfers/`, `transfers/{id}/accept/`, `transfers/{id}/cancel/` | POST `lot, destination, quantity, request_key`. Destination is a store ID. Acceptance and cancellation use POST with an empty body. |
| `dashboard/`, `reports/{report}/` | GET scoped live aggregates and paginated operational rows. Supported report names appear in [Pharmacy operating reports](PHARMACY_REPORTING.md). |

Validation errors return HTTP 400. A forbidden role receives 403. An inaccessible object looked up within a scoped queryset may return 404. Booking collisions can return 409. Surface actionable API messages to users and refresh the affected record before resubmitting after a conflict.
