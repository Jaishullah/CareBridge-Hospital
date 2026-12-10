# Release decision

**December 2026 feature freeze.** See the [current verification report](FEATURE_FREEZE.md) for release status, Android versioning and outstanding acceptance checks. Earlier build results below retain their original scope.

Suitable for internal synthetic development and evaluation of the documented outpatient workflows. The combined Laboratory/EHR release is blocked by the absent final Laboratory 1.1 source and its migration/API contracts. No production deployment or clinical use was approved.

The evidence covers the packaged source, PostgreSQL migrations, compiled Web release, regression suites, controlled browser exercise and local benchmark. The next release gate requires institutional review of access/release and clinical documentation, integration of the actual laboratory branch, cross-module tests and device verification. Additional accessibility, privacy, incident-response, backup retention and load tests are required before a hospital deployment decision.
