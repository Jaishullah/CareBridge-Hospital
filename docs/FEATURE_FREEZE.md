# CareBridge Hospital 1.2 — feature freeze verification

**Disposition, 4 December 2026.** Ready for further integration and local acceptance testing with synthetic data. Production hospital use and clinical validation remain outside this release. The software changes since the saved 1.2 build 4 are limited to Flutter version metadata, release documentation, verification evidence and rebuilt Web output.

## Verified results

| Check | Observed result |
| --- | --- |
| Recovery checkpoint | CareBridge-1.2-EHR-Project.zip passed ZIP integrity checks. All its archived files matched the existing development workspace. Its SHA-256 is 0db35c1020a952809b31c86ca72fadae40a0416a401b1d1b1ed1b24f00598d84. The freeze was made in a separate extraction. |
| Backend | 65 Django tests passed on PostgreSQL 16.2. Django system checks passed. Migration generation dry run detected zero model changes and migrate --check passed. |
| Populated upgrade | Started with 1.0.1 migrations and synthetic fixtures. Compared sorted full-row fingerprints for 32 care, identity and pharmacy tables (5,256 rows) before and after backup restoration, direct upgrade and staged upgrade through EHR build 3. All matched. A signed encounter retained its revision, note content and patient, doctor and campus links. |
| Populated 1.2 restoration | Restored a separate synthetic 1.2 database into a fresh database. Django reported zero migrations to apply. All 43 application table fingerprints matched across 5,311 rows, including encounter, note, document, medication review and export decision records. Empty tables were included in the comparison. |
| Migration heads | care 0008_alter_user_role, ehr 0006_entry_withdrawal, identity 0001_initial and pharmacy_ops 0001_initial. Existing migration files matched the checkpoint byte for byte. |
| Flutter | 25 tests passed. Flutter analysis found no issues. |
| Release Web | Flutter 3.38.5 built the release with local Web resources. The generated version.json identifies version 1.2.0 and build 12000. The compiler reported the existing optional Cupertino font warning. The ZIP includes the output in frontend/build/web. This run verified compilation and packaging. |
| Android | The ARM64 split debug build stopped with “No Android SDK found.” Source version is 1.2.0+12000, corresponding to 14000 for an ARM64 split. Signing continuity, APK contents and installation remain unverified. |
| Laboratory 1.1 | Pending receipt of the actual Laboratory source, migrations, API contract and distributed Android version codes. No Laboratory workspace was modified, no external results were generated and no combined release was tested. |

## Recovery and open acceptance checks

To recover the preceding application source, extract the checkpoint named above into an empty directory and verify its SHA-256. Neither project ZIP contains an installation's database. The database restoration exercise used disposable synthetic data. For a combined migration, preserve a matched application checkpoint, PostgreSQL backup and applicable deployment secrets separately, and rehearse restoration before applying the combined migration graph.

The [Android report](ANDROID_BUILD_STATUS.md) records expected codes for each APK type, the external version-code comparison and the signer checks required for an upgrade. A signed 1.2 APK and a device acceptance run remain open. The [Laboratory merge plan](EHR_LABORATORY_1_1_INTEGRATION.md) applies once the real source arrives. Existing workflow and clinical limitations remain listed in [known limitations](KNOWN_LIMITATIONS.md). No new EHR modules were introduced.

The archive includes [PostgreSQL output](verification/freeze-postgresql.txt) and [Flutter and Android output](verification/freeze-flutter.txt).
