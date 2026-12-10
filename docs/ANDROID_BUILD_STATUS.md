# Android version and signing verification

The frozen Flutter source declares `1.2.0+12000`. Gradle reads the Flutter version directly. Its application ID is `org.carebridge.hospital` and its minimum SDK is 24. The archived 1.0.1 stabilization record identifies the distributed ARM64 APK as version code 2002. The preceding 1.2 checkpoint declared +4, which could produce a lower code in an unsplit build.

| APK configuration | Expected manifest version code |
| --- | ---: |
| Unsplit | 12000 |
| Split ARMv7 | 13000 |
| Split ARM64 | 14000 |
| Split x86_64 | 16000 |

These values are derived from the project's Gradle configuration and Flutter 3.38.5's FlutterPlugin and FlutterPluginConstants. When splitting per ABI, Flutter adds 1000, 2000 or 4000 to the base. All four values exceed 2002. Actual APK manifest inspection remains open. No Laboratory 1.1 APK or version ledger was supplied. Before distributing either branch, record the highest code actually issued for this application ID across all branches and ABIs. Require every new distributable to exceed that number. In particular, moving from a split to an unsplit build may require advancing the base past the previous split code.

## In-place upgrade

Compatibility remains unverified. The app ID matches the earlier release. The project supplies no shared debug signing configuration, and the default debug key can vary between machines. On the eventual build host, use the authorized existing signer. Compare the prior and candidate APKs using `apksigner verify --verbose --print-certs` and inspect each manifest with `apkanalyzer manifest application-id` and `apkanalyzer manifest version-code`. For this debug distribution require matching signer certificate SHA-256 fingerprints, matching app IDs, a larger candidate version code, and an ABI and minimum SDK compatible with the test device. File checksums identify files, not signers.

After those checks, use a disposable synthetic installation to test `adb install -r <candidate.apk>`, first launch and retained settings/session behavior. Preserve the previous installation if a check fails. No handset, upgrade installation or certificate match was verified for this freeze.

Android documentation: https://developer.android.com/studio/publish/versioning and https://developer.android.com/studio/publish/app-signing
