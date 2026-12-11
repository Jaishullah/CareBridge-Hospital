# CareBridge development on Windows

Open the folder containing start.py in VS Code. Run the **CareBridge: Start** build task with **Ctrl+Shift+B**. It reports the application URL when the Django health endpoint and Flutter Web shell both respond. The default address is http://127.0.0.1:8000/. The server uses the included Web build when it is present.

Use **Tasks: Run Task** to select Setup, Stop, Verify environment, Tests, Build Web or Build Android debug APK. The Windows tasks use the installed Python launcher directly. They work with a PowerShell policy that blocks script files.

| Task | Python command from the project folder |
|---|---|
| Setup and test dependencies | py -3 start.py --setup |
| Start and open a browser | py -3 start.py --open |
| Stop the development server | py -3 start.py --stop |
| Stop the private PostgreSQL instance as well | py -3 start.py --stop --stop-db |
| Verify tools and database access | py -3 start.py --verify |
| Run only Django tests | py -3 start.py --test backend |
| Run Flutter analysis and tests | py -3 start.py --test flutter |
| Rebuild the Flutter Web release | py -3 start.py --build-web |
| Build an ARM64 debug APK | py -3 start.py --build-android |
| Build an x86-64 emulator APK | py -3 start.py --build-android --android-target android-x64 |

The equivalent PowerShell scripts are available for environments that allow local scripts. Start and Stop use a workspace lock and a local stop request. A port conflict or an already-running server produces an error without opening a second browser tab. To select a different local port, use --port or CAREBRIDGE_PORT.

On first setup, start.py creates .env with local secrets and installs dependencies in .venv. If an initialized PostgreSQL installation exists under .carebridge, the launcher can start it. Otherwise it can start the Docker PostgreSQL service. For an existing synthetic database, set DATABASE_URL in .env or pass --external-db and configure the POSTGRES variables. Add --seed-demo when you want CareBridge to populate an external synthetic database.

Set CAREBRIDGE_FLUTTER to a compatible Flutter executable when it is outside PATH. Flutter must meet the minimum version in frontend/pubspec.yaml. Keep the Android SDK and its accepted licenses under your normal Android Studio configuration. Android debug clients accept loopback and private debug HTTP origins. For an emulator configured with the default Android gateway use http://10.0.2.2:8000/. For a connected Windows development device configured with adb reverse use http://127.0.0.1:8000/. Release traffic requires HTTPS.

The private .carebridge, .venv and .env paths contain local runtime state. Use synthetic accounts and databases for development and verification.
