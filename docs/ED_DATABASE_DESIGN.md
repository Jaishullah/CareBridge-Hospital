# ED database design

Unit points to care.Department. Appointment references an existing user, unit, expiry and triage entitlement. Each Space represents one capacity slot. Visit holds one patient, at most one EHR encounter and the current nursing assignment. Placement has partial unique indexes on both active visit and active space. Event retains action, author, server time and action-specific values. IdentityLink stores one authorized reconciliation per temporary visit. Receipt binds an actor and UUID to a digest and result.

Commands lock the actor before replay lookup and lock the current visit before applying a revision. Bay allocation locks the destination. All mutations, receipt and audit writes commit together. PostgreSQL owns conflict enforcement. Ordinary APIs expose no event update or delete route. Database administrator writes are outside that protection.
