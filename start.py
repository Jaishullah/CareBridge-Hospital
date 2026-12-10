"""Local VS Code launcher: keep development secrets and databases outside source control."""
import argparse
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / 'backend'
FRONTEND = ROOT / 'frontend'
VENV = ROOT / '.venv'
PYTHON = VENV / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
ENV_FILE = ROOT / '.env'


def execute(args, *, cwd=ROOT, env=None):
    subprocess.run([str(x) for x in args], cwd=cwd, env=env, check=True)


def environment():
    if not ENV_FILE.exists():
        with ENV_FILE.open('x', encoding='utf8') as output:
            output.write('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(56) + '\n')
            output.write('POSTGRES_PASSWORD=' + secrets.token_urlsafe(36) + '\n')
            output.write('POSTGRES_DB=hospital_platform\nPOSTGRES_USER=carebridge\nPOSTGRES_PORT=55432\n')
        if os.name != 'nt':
            ENV_FILE.chmod(0o600)
    values = {}
    for line in ENV_FILE.read_text(encoding='utf-8-sig').splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            values[key.strip()] = value.strip()
    values.update(os.environ)
    values.update(DJANGO_DEBUG='1', DJANGO_HTTPS='0', DJANGO_SETTINGS_MODULE='config.local_web')
    return values


def python_setup(env):
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(VENV)
    requirements = BACKEND / 'requirements.txt'
    marker = VENV / 'carebridge-dependencies.txt'
    if not marker.exists() or marker.read_bytes() != requirements.read_bytes():
        execute([PYTHON, '-m', 'pip', 'install', '-r', requirements], env=env)
        marker.write_bytes(requirements.read_bytes())


def web_setup(env, rebuild):
    if not rebuild and (FRONTEND / 'build/web/main.dart.js').is_file():
        return
    flutter = shutil.which('flutter')
    if not flutter:
        raise SystemExit('Install a compatible Flutter SDK or start via python start.py --compose. Then reopen VS Code.')
    execute([flutter, 'pub', 'get'], cwd=FRONTEND, env=env)
    execute([flutter, 'build', 'web', '--release', '--no-web-resources-cdn'], cwd=FRONTEND, env=env)


def main():
    parser = argparse.ArgumentParser(description='CareBridge local development')
    parser.add_argument('--rebuild', action='store_true', help='Rebuild Flutter after Dart edits')
    parser.add_argument('--enroll-mfa', metavar='USERNAME', help='Enroll a privileged account using an authenticator app')
    parser.add_argument('--check', action='store_true', help='Verify local Django setup and compiled frontend')
    parser.add_argument('--create-admin', action='store_true', help='Create a Django administrator')
    parser.add_argument('--external-db', action='store_true', help='Use PostgreSQL settings in .env; skip Docker')
    parser.add_argument('--compose', action='store_true', help='Run the whole local stack in Docker')
    args = parser.parse_args()
    env = environment()
    external = args.external_db or bool(env.get('DATABASE_URL'))
    if args.compose or not external:
        if not shutil.which('docker'):
            raise SystemExit('Start Docker Desktop, or configure an existing PostgreSQL database and use --external-db.')
        if args.compose:
            execute(['docker', 'compose', 'up', '--build', '-d'], env=env)
            print('CareBridge: http://localhost:8080/')
            return
        execute(['docker','compose','up','-d','--wait','db'], env=env)
    if sys.version_info < (3, 10):
        raise SystemExit('Python 3.10 or newer is required.')
    python_setup(env)
    manage = [PYTHON, BACKEND / 'manage.py']
    for action in [['migrate', '--noinput'], ['createcachetable'], ['seed_demo']]:
        execute(manage + action, cwd=BACKEND, env=env)
    if args.enroll_mfa:
        execute(manage + ['enroll_mfa', args.enroll_mfa], cwd=BACKEND, env=env)
        return
    if args.create_admin:
        execute(manage + ['createsuperuser'], cwd=BACKEND, env=env)
        return
    web_setup(env, args.rebuild)
    if args.check:
        execute(manage + ['check'], cwd=BACKEND, env=env)
        return
    print('Open http://127.0.0.1:8000/ · Ctrl+C stops the development server.', flush=True)
    execute(manage + ['runserver', '127.0.0.1:8000'], cwd=BACKEND, env=env)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
