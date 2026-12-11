"""Start and verify the loopback-only CareBridge development stack."""
import argparse
import json
import platform
from contextlib import contextmanager
from http.client import HTTPConnection, HTTPException
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
import venv
import webbrowser

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
ENV_FILE = ROOT / ".env"
RUNTIME = ROOT / ".carebridge"
PG_DATA = RUNTIME / "postgres-data"
PG_CTL = RUNTIME / "tools/pgsql/bin/pg_ctl.exe"
SERVER_STATE = RUNTIME / "server-token"
STOP_REQUEST = RUNTIME / "server-stop"
HOST = "127.0.0.1"


def execute(args, *, cwd=ROOT, env=None):
    subprocess.run([str(item) for item in args], cwd=cwd, env=env, check=True)


def environment():
    if not ENV_FILE.exists():
        with ENV_FILE.open("x", encoding="utf-8") as output:
            output.write(f"DJANGO_SECRET_KEY={secrets.token_urlsafe(56)}\n")
            output.write(f"POSTGRES_PASSWORD={secrets.token_urlsafe(36)}\n")
            output.write("POSTGRES_DB=hospital_platform\nPOSTGRES_USER=carebridge\n")
            output.write(f"POSTGRES_HOST={HOST}\nPOSTGRES_PORT=55432\n")
        if os.name != "nt":
            ENV_FILE.chmod(0o600)
    values = {}
    for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    values.update(os.environ)
    values.update(DJANGO_DEBUG="1", DJANGO_HTTPS="0", DJANGO_SETTINGS_MODULE="config.local_web")
    if not values.get("DJANGO_SECRET_KEY"):
        raise SystemExit("Set DJANGO_SECRET_KEY in .env before starting CareBridge.")
    return values


def python_setup(env, *, tests=False):
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(VENV)
    requirements = BACKEND / "requirements.txt"
    test_requirements = BACKEND / "requirements-test.txt"
    manifest = requirements.read_bytes()
    if tests:
        requirements = test_requirements
        manifest += test_requirements.read_bytes()
    marker = VENV / f"carebridge-{requirements.name}"
    if not marker.exists() or marker.read_bytes() != manifest:
        execute([PYTHON, "-m", "pip", "install", "--disable-pip-version-check", "-r", requirements], env=env)
        marker.write_bytes(manifest)


def manage(env, *args):
    execute([PYTHON, BACKEND / "manage.py", *args], cwd=BACKEND, env=env)


def flutter_path(env):
    configured = env.get("CAREBRIDGE_FLUTTER")
    if configured:
        if not Path(configured).is_file():
            raise SystemExit("CAREBRIDGE_FLUTTER must give the path to the Flutter executable.")
        return configured
    flutter = shutil.which("flutter", path=env.get("PATH"))
    if not flutter:
        raise SystemExit("Install Flutter 3.38.5 or newer and set CAREBRIDGE_FLUTTER or update PATH.")
    return flutter


def flutter_command(env, *args):
    execute([flutter_path(env), *args], cwd=FRONTEND, env=env)


def web_setup(env, rebuild):
    if rebuild or not (FRONTEND / "build/web/main.dart.js").is_file():
        flutter_command(env, "build", "web", "--release", "--no-web-resources-cdn")


def db_command(args, env=None):
    execute([PG_CTL, "-D", PG_DATA, *args], env=env)


def is_local_database():
    return PG_CTL.is_file() and (PG_DATA / "PG_VERSION").is_file()


def pg_status():
    return subprocess.run(
        [PG_CTL, "-D", PG_DATA, "status"], stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL, check=False,
    ).returncode


def prepare_database(args, env):
    if args.external_db or env.get("DATABASE_URL"):
        return False
    if is_local_database():
        if pg_status() != 0:
            db_command(["-l", RUNTIME / "postgres.log", "-w", "start"], env)
        return True
    if not shutil.which("docker"):
        raise SystemExit("Start Docker Desktop or configure local PostgreSQL and use --external-db.")
    if not env.get("POSTGRES_PASSWORD"):
        raise SystemExit("Set POSTGRES_PASSWORD in .env before starting the PostgreSQL container.")
    execute(["docker", "compose", "up", "-d", "--wait", "db"], env=env)
    return True


def prepare_app(args, env):
    managed_database = prepare_database(args, env)
    python_setup(env, tests=args.setup)
    manage(env, "check")
    manage(env, "migrate", "--noinput")
    manage(env, "createcachetable")
    if managed_database or args.seed_demo:
        manage(env, "seed_demo")


@contextmanager
def server_lock():
    RUNTIME.mkdir(exist_ok=True)
    with (RUNTIME / "server.lock").open("a+b") as handle:
        if handle.tell() == 0:
            handle.write(b"\0")
            handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
        else:
            yield True


def requested_stop(token):
    try:
        return STOP_REQUEST.read_text(encoding="ascii") == token
    except FileNotFoundError:
        return False


def stop_server(stop_database):
    deadline = time.monotonic() + 30
    while True:
        with server_lock() as acquired:
            if acquired:
                if stop_database:
                    if not is_local_database():
                        raise SystemExit("For Docker PostgreSQL, run docker compose stop db from this project.")
                    if pg_status() == 0:
                        db_command(["-w", "stop", "-m", "fast"])
                print("CareBridge has stopped.")
                return
        try:
            token = SERVER_STATE.read_text(encoding="ascii")
        except FileNotFoundError:
            token = ""
        if token:
            STOP_REQUEST.write_text(token, encoding="ascii")
        if time.monotonic() >= deadline:
            raise SystemExit("CareBridge is still busy. Press Ctrl+C in the Start task to interrupt setup.")
        time.sleep(0.2)


def check_port(port):
    with socket.socket() as sock:
        if os.name == "nt":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((HOST, port))
        except OSError as exc:
            raise SystemExit(f"Port {port} is unavailable. Set CAREBRIDGE_PORT or pass --port.") from exc


def is_ready(port):
    connection = HTTPConnection(HOST, port, timeout=1)
    try:
        connection.request("GET", "/api/v1/health/")
        response = connection.getresponse()
        healthy = response.status == 200
        response.read()
        if healthy:
            connection.request("HEAD", "/")
            return connection.getresponse().status == 200
        return False
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def serve(port, env, token, open_browser):
    url = f"http://{HOST}:{port}/"
    print(f"Starting CareBridge at {url}", flush=True)
    process = subprocess.Popen(
        [PYTHON, BACKEND / "manage.py", "runserver", "--noreload", f"{HOST}:{port}"],
        cwd=BACKEND, env=env,
    )
    try:
        deadline = time.monotonic() + 30
        ready = False
        while process.poll() is None and not requested_stop(token):
            if not ready and is_ready(port):
                ready = True
                print(f"CareBridge is ready at {url}", flush=True)
                if open_browser and not webbrowser.open(url):
                    print(f"Open {url} in a browser.", flush=True)
            if not ready and time.monotonic() >= deadline:
                raise SystemExit("CareBridge did not become ready in 30 seconds. Check the Django and PostgreSQL logs.")
            time.sleep(0.2)
        if process.returncode is not None:
            raise SystemExit(process.returncode)
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def run_app(args, env):
    port = args.port if args.port is not None else env.get("CAREBRIDGE_PORT", "8000")
    try:
        port = int(port)
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError as exc:
        raise SystemExit("CAREBRIDGE_PORT must be an integer from 1 to 65535.") from exc
    with server_lock() as acquired:
        if not acquired:
            raise SystemExit("CareBridge is already starting or running in this folder.")
        check_port(port)
        token = secrets.token_hex(16)
        STOP_REQUEST.unlink(missing_ok=True)
        SERVER_STATE.write_text(token, encoding="ascii")
        try:
            prepare_app(args, env)
            if not requested_stop(token):
                web_setup(env, args.rebuild)
            if not requested_stop(token):
                serve(port, env, token, args.open)
        finally:
            SERVER_STATE.unlink(missing_ok=True)
            STOP_REQUEST.unlink(missing_ok=True)


def verify(env):
    print(platform.platform(), flush=True)
    print(f"Workspace drive free space: {shutil.disk_usage(ROOT).free / 1024**3:.1f} GiB", flush=True)
    print(f"Python {sys.version.split()[0]} at {sys.executable}", flush=True)
    for tool in ("git", "docker", "java", "adb"):
        print(f"{tool}: {shutil.which(tool) or 'not on PATH'}", flush=True)
    print(f"Bundled Web assets: {(FRONTEND / 'build/web/main.dart.js').is_file()}", flush=True)
    if PYTHON.exists():
        manage(env, "check")
        manage(env, "shell", "-c", "from django.db import connection; connection.ensure_connection(); print('PostgreSQL authenticated.')")
    else:
        raise SystemExit("Run setup-dev.ps1 to install the Python project dependencies.")
    result = subprocess.run(
        [flutter_path(env), "--version", "--machine"], cwd=FRONTEND, env=env,
        check=True, capture_output=True, encoding="utf-8",
    )
    metadata = json.loads(result.stdout)
    version = metadata["frameworkVersion"]
    pubspec = (FRONTEND / "pubspec.yaml").read_text(encoding="utf-8")
    minimum = re.search(r"(?m)^\s+flutter:\s*'>=(\d+\.\d+\.\d+)'$", pubspec)
    print(f"Flutter {version} and Dart {metadata['dartSdkVersion']}", flush=True)
    if minimum:
        installed = tuple(map(int, version.split("-", 1)[0].split(".")))
        required = tuple(map(int, minimum[1].split(".")))
        if installed < required:
            raise SystemExit(f"Flutter {minimum[1]} or newer is required. Set CAREBRIDGE_FLUTTER to a compatible SDK.")


def main():
    parser = argparse.ArgumentParser(description="CareBridge local development")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--enroll-mfa", metavar="USERNAME", help="Enroll a privileged account")
    modes.add_argument("--create-admin", action="store_true", help="Create a Django administrator")
    modes.add_argument("--check", action="store_true", help="Prepare the database and check the app")
    modes.add_argument("--setup", action="store_true", help="Prepare application and test dependencies")
    modes.add_argument("--compose", action="store_true", help="Run the whole local stack in Docker")
    modes.add_argument("--stop", action="store_true", help="Stop this workspace's development server")
    modes.add_argument("--verify", action="store_true", help="Report toolchain and connection availability")
    modes.add_argument("--test", nargs="?", const="all", choices=["all", "backend", "flutter"], help="Run project tests")
    modes.add_argument("--build-web", action="store_true", help="Build the Flutter Web release")
    modes.add_argument("--build-android", action="store_true", help="Build a Flutter Android debug APK")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild Flutter after Dart edits")
    parser.add_argument("--external-db", action="store_true", help="Use an existing PostgreSQL database")
    parser.add_argument("--seed-demo", action="store_true", help="Seed a configured external synthetic database")
    parser.add_argument("--open", action="store_true", help="Open the browser once the server is ready")
    parser.add_argument("--port", type=int, help="Web server port")
    parser.add_argument("--stop-db", action="store_true", help="Stop the private PostgreSQL instance after stopping the app")
    parser.add_argument("--android-target", choices=["android-arm64", "android-x64"], default="android-arm64")
    parser.add_argument("--api-base-url", help="Optional API_BASE_URL for the debug APK")
    args = parser.parse_args()
    if args.stop_db and not args.stop:
        parser.error("--stop-db requires --stop.")
    if args.stop:
        stop_server(args.stop_db)
        return
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    env = environment()
    if args.verify:
        verify(env)
    elif args.compose:
        execute(["docker", "compose", "up", "--build", "-d"], env=env)
        print("CareBridge: http://127.0.0.1:8080/")
    elif args.build_web:
        web_setup(env, rebuild=True)
    elif args.build_android:
        build = ["build", "apk", "--debug", "--target-platform", args.android_target]
        if args.api_base_url:
            origin = r"https?://(?:[a-zA-Z0-9.-]+|\[[0-9a-fA-F:]+\])(?::[0-9]{1,5})?(?:/api/v1)?/?"
            if not re.fullmatch(origin, args.api_base_url):
                parser.error("--api-base-url must be an HTTP or HTTPS origin or an /api/v1/ URL.")
            build.append(f"--dart-define=API_BASE_URL={args.api_base_url}")
        flutter_command(env, *build)
    elif args.test:
        if args.test in ("backend", "all"):
            prepare_database(args, env)
            python_setup(env, tests=True)
            manage(env, "check")
            manage(env, "makemigrations", "--check", "--dry-run")
            execute([PYTHON, "-m", "pytest", "-q"], cwd=BACKEND, env=env)
        if args.test in ("flutter", "all"):
            flutter_command(env, "pub", "get")
            flutter_command(env, "analyze")
            flutter_command(env, "test")
    elif args.check or args.setup or args.create_admin or args.enroll_mfa:
        prepare_app(args, env)
        if args.enroll_mfa:
            manage(env, "enroll_mfa", args.enroll_mfa)
        elif args.create_admin:
            manage(env, "createsuperuser")
        else:
            web_setup(env, args.rebuild)
            print("CareBridge development setup is ready.")
    else:
        run_app(args, env)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode) from exc
