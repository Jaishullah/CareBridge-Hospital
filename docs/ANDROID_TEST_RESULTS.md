# Android and web verification

See the [1.0.1 stabilization results and phone checklist](STABILIZATION_AND_PHONE_TEST.md).

See the [current upgrade verification](UPGRADE_VERIFICATION.md) for the latest changes, results and open device checks.

| Surface | Executed check | Result |
| --- | --- | --- |
| Static analysis | flutter analyze --no-pub | No issues |
| Backend | Fresh PostgreSQL test database, including existing MFA, revocation, campus isolation, audit, scheduling, inventory, dispensing, procurement, transfers and reporting tests | 32 passed. One pytest dependency deprecation warning |
| Shared frontend | flutter test --no-pub | 15 passed, including narrow layouts, directory and pharmacy widgets, endpoint policy, session transport and network recovery |
| Web release | Flutter 3.38.5, release build with local web resources | Built. Compiler emitted the existing optional Cupertino font warning |
| Chromium | Loaded the newly compiled Flutter site, observed first frame, exercised same-origin register/logout/login and reloaded to confirm the Django session | Passed. Auth exercised through browser fetch |
| Native transport against Django | Native Dio adapter with synthetic accounts and live PostgreSQL, Django and loopback HTTP. Registered and logged in a patient, recreated client, read appointments, logged out, checked staff login without OTP was rejected, authenticated auditor with OTP, read campus audit, verified denial of user administration, logged out | Passed. Platform storage channel replaced by a test double |
| Offline recovery | Local socket connection refused, followed by healthy response from the same endpoint using the same client | Passed |
| Android device | adb devices returned an empty list. No accelerated Android emulator was available | No handset or emulator result. Keystore at runtime, cold-start persistence, Android back, touch booking and pharmacy operations await device verification |

The native transport test uses the same adapter as Android. The Flutter widget suite runs on the host VM. Neither suite launches an installed APK. The controlled web and mobile integration runs used isolated synthetic fixtures. No traffic was sent to a production hospital.

## Verified debug APK

Flutter 3.38.5 debug build completed successfully. Android build-tools verified the APK signature and inspected its manifest.

~~~text
package: name='org.carebridge.hospital' versionCode='1' versionName='1.0.0' platformBuildVersionName='16' platformBuildVersionCode='36' compileSdkVersion='36' compileSdkVersionCodename='16'
sdkVersion:'24'
targetSdkVersion:'36'
application-label:'CareBridge Hospital'
launchable-activity: name='org.carebridge.hospital.MainActivity'  label='' icon=''
native-code: 'arm64-v8a' 'armeabi-v7a' 'x86_64'
Verifies
Verified using v1 scheme (JAR signing): false
Verified using v2 scheme (APK Signature Scheme v2): true
Verified using v3 scheme (APK Signature Scheme v3): false
147616303 bytes
0f24c392381e61f9944e13414ffa5552cd84c1ee824a96d0f0cc0743969c17de
~~~
