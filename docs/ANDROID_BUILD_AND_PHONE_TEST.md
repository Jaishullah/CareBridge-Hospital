# Install and connect a debug phone

See the [1.0.1 stabilization results and phone checklist](STABILIZATION_AND_PHONE_TEST.md).

Use an ARM64 Android 7.0 (API 24) or later test phone. A working Django API and PostgreSQL database are required. The APK does not contain a hospital database. Install the provided debug APK through Android’s package installer or use `adb install CareBridge-1.0.1-arm64-debug.apk`. Android requires the same signing key to update an existing install. For a different signing certificate use a separate test device with no conflicting package. Preserve any existing installation and data.

On first launch enter the trusted server in Development server and tap **Test and connect**. Later use the development server option in the compact navigation drawer or the server action in the wide layout. This control is compiled for debug Android only. Changing servers clears the local credentials. The connectivity probe requests health/ before accepting the address.

| Connection | API address |
| --- | --- |
| Hosted backend | The operator’s actual HTTPS origin followed by /api/v1/. Use a trusted certificate. |
| Android Studio emulator | http://10.0.2.2:8000/api/v1/ for a backend on the emulator host. |
| Physical phone on a permitted LAN | Use the host's private IP, for example http://192.168.1.20:8000/api/v1/. Bind Django to that private interface, allow that host in Django, and limit inbound traffic to the test phone. |
| Physical phone over USB | With debugging authorized, run adb reverse tcp:8000 tcp:8000. Use http://127.0.0.1:8000/api/v1/ on the phone. |

Local HTTP is for isolated debug testing with fictional accounts. Configure the backend’s development cookie policy for HTTP only on that private instance. Keep HTTPS and secure cookies on hosted systems. No public tunnel or port forwarding is required.

From frontend, run flutter pub get and flutter build apk --debug --split-per-abi --target-platform android-arm64. To preselect a server, append --dart-define=API_BASE_URL=https://YOUR-HOST/api/v1/. Output is build/app/outputs/flutter-apk/app-arm64-v8a-debug.apk. A release requires HTTPS configuration and a separately managed production signing key.

## Phone acceptance run

Test public search, a doctor profile, department navigation, forms with the keyboard open and Android back. Book with a fictional patient, cancel or reschedule, force-stop, reopen and confirm session restoration. Log out and check that private data disappears. Test wrong MFA, correct MFA, expiry and console revocation. Test another campus’s records and the read-only auditor. Exercise a synthetic prescription and stock receipt, including a disconnected phone during submission. Reconnect and inspect server state before retrying. Record API level, device, campus, role, actual result and any exception without storing credentials.
