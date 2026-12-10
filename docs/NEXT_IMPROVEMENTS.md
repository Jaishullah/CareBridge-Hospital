# Priorities after the Android milestone

See the [1.0.1 stabilization results and phone checklist](STABILIZATION_AND_PHONE_TEST.md).

See the [current upgrade verification](UPGRADE_VERIFICATION.md) for the latest changes, results and open device checks.

1. Validate Keystore persistence, logout, factor revocation, Android back navigation and interrupted writes on two Android API levels. Exercise recovery after secure-storage corruption or device lock changes. Gate pilot use on a full device run.
2. Exercise procurement, transfers, reversals and dispensing from a phone under network loss. PostgreSQL tests cover transactional concurrency. UI retry and duplicate submission after a lost response deserve separate end-to-end coverage and pharmacist review.
3. Test the shared responsive dashboard with TalkBack, large text and the keyboard. Existing layout tests cover narrow viewports. Check horizontally dense report rows and long translated labels with actual assistive technology.
4. Extend the current single-slot scheduling workflow with audited recurring sessions, exceptions and waiting lists. Exercise overlapping requests and local date transitions.
5. Add privacy-preserving operational alerts for failed requests and slow endpoints. The existing seed has 624 fictional physicians. Previous single-process directory measurements do not establish concurrent mobile capacity.
6. Schedule restore drills with measured recovery objectives. The previous PostgreSQL restore verified row counts. Test recovery of the encrypted backup with a separately held key in staging.
7. Define encounter identity, authorisation, result release and clinical sign-off before integrating EHR or laboratory data. Keep clinical decision rules under independent review.
