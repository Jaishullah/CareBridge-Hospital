# Access and operational audit

Commands use the existing DRF session and CSRF protections. Current duty is rechecked, recipient acknowledgements are identity-bound, and domain checks run inside database transactions. Authenticated 403 and 404 outcomes write minimal audit events. Visit-detail reads record an audit entry. Direct database changes and off-system communications are outside the audit boundary. Clinical exports, identity reconciliation, staff provisioning and cross-role access require independent review.
