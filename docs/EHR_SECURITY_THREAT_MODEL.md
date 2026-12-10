# EHR threat model

| Threat | Implemented boundary | Residual / validation |
|---|---|---|
| Another person's chart or document | Each controller resolves actor, patient, campus and relationship server-side. Document release checks apply at download. | Review unusual access patterns and deployment-level log retention. |
| Staff account misuse | Existing session/CSRF and privileged MFA, short nursing grants, scoped referral inbox. | Independently assess session theft, trusted devices, shift changes, and identity proofing. |
| Silent chart overwrite or duplicate requests | Revision checks, row locks, immutable entry/document successors, order/intake retry keys. | Database superusers and backup operators require independent controls. |
| Wrong patient/order/result association | Patient identifier in chart and intake; LIS header must match patient, encounter, campus and order. | Independent organizations require verified identity matching and reconciliation. |
| Private file exposure | Private database text, UTF-8/content/type/size checks, attachment response, no public media URL. | Arbitrary PDFs, images, binary scans and external storage need scanning, quarantine, content validation and operational policy. |
| Stale browser data | Shared session-version checks, role-based APIs, no-store headers, providers invalidated on identity change. | Perform structured mobile background/foreground and physical-device testing. |
| Unauthorized export | Server rechecks signed visit and latest patient decision at export time. | Earlier copies cannot be revoked. No IAM integration for outside recipients. |
| Debug/log disclosure | Timeline search sent in request body, audit events avoid clinical bodies, filenames generated. | Reverse proxies, error capture, backups, analytics and monitors need site-specific configuration and review. |

Emergency access remains disabled. A future break-glass operation needs an eligible role, documented reason, short scope/time limit, immediate oversight notification, irrevocable review history and retrospective investigation. No operational emergency policy was supplied.

Reference frameworks for design review include [ONC SAFER](https://healthit.gov/clinical-quality-and-safety/safer-guides), [OWASP ASVS](https://asvs.owasp.org/) and [WCAG 2.2](https://www.w3.org/TR/WCAG22/). This document records engineering controls and remaining work; certification and institutional approval require independent assessment.
