# Android version and signing verification

## Integrated 1.6 development checkpoint

The earlier Flutter source declared `1.6.0+50001`. Android Gradle uses application ID `org.carebridge.hospital`, minimum SDK 24 and the Flutter-derived version code. The local Android SDK contains platform 36 and build tools 36.1.0, and Android Studio includes Java 21.0.8. Android platform tools 37.0.0 report an available adb binary, and the emulator lists the MyPhone AVD. The source uses Gradle 8.14, Android Gradle Plugin 8.11.1 and Kotlin 2.2.20. A complete compatible Flutter SDK and an actual APK are required to verify the build, version code, certificate and device behavior. Build 50002 is the successor development source checkpoint.

## Historical EHR feature freeze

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

## Build 50002

Gradle reached app configuration. The licensed Android NDK 28.2.13676358 installation failed after the download connection was aborted. An independent checksum-verified transfer has been attempted. APK generation and device acceptance remain open.

The eight supplied historical ZIP archives contained no APK for a signer comparison or a clinical device upgrade rehearsal. Physical-phone acceptance and production signing require the authorized equipment and signing material.

## Build 50003

The Android debug APK for org.carebridge.hospital built with version 1.6.0, build 50003, minimum API 24, target API 36, and ARM64 and x86-64 native code. APK Signature Scheme v2 verification passed with the Android debug certificate. On an isolated Android 14 emulator it installed, launched, connected to the disposable CareBridge API, and restored its endpoint after restart. Physical-device acceptance and production signing remain open. See [hardware acceptance](HARDWARE_ACCEPTANCE.md).
