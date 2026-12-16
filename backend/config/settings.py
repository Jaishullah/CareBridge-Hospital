import os
from pathlib import Path
from urllib.parse import urlsplit, unquote

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]").split(",")
CSRF_TRUSTED_ORIGINS = [v for v in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if v]
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "django.contrib.admin", "django.contrib.staticfiles",
    "rest_framework", "drf_spectacular", "care", "identity", "pharmacy_ops", "ehr", "inpatient", "nursing", "radiology", "laboratory", "emergency",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "identity.middleware.PrivilegedFactorMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True,
              "OPTIONS": {"context_processors": ["django.template.context_processors.request",
              "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql", "NAME": os.getenv("POSTGRES_DB", "hospital_platform"),
    "USER": os.getenv("POSTGRES_USER", "carebridge"), "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
    "HOST": os.getenv("POSTGRES_HOST", "127.0.0.1"), "PORT": os.getenv("POSTGRES_PORT", "5432"),
}}
if os.getenv("DATABASE_URL"):
    db = urlsplit(os.environ["DATABASE_URL"])
    if db.scheme not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL must refer to a PostgreSQL database")
    DATABASES["default"].update(NAME=unquote(db.path.lstrip("/")), USER=unquote(db.username or ""),
        PASSWORD=unquote(db.password or ""), HOST=db.hostname or "", PORT=db.port or 5432)
    from urllib.parse import parse_qs
    if "sslmode" in parse_qs(db.query):
        DATABASES["default"]["OPTIONS"] = {"sslmode": parse_qs(db.query)["sslmode"][0]}
AUTH_USER_MODEL = "care.User"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation."+v} for v in (
    "UserAttributeSimilarityValidator","MinimumLengthValidator","CommonPasswordValidator","NumericPasswordValidator")]
TIME_ZONE = os.getenv("TIME_ZONE", "Asia/Karachi")
USE_TZ = True
USE_I18N = True
LANGUAGE_CODE = "en"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 3600
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = os.getenv("DJANGO_HTTPS", "1" if not DEBUG else "0") == "1"
SECURE_SSL_REDIRECT = os.getenv("DJANGO_HTTPS_REDIRECT") == "1"
if os.getenv("TRUST_PROXY_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_HSTS_SECONDS","0"))
CACHES = {"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "care_rate_cache"}}
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "care.pagination.Pagination",
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "NUM_PROXIES": 0,
}
SPECTACULAR_SETTINGS = {"TITLE":"CareBridge Hospital API","VERSION":"1.6",
                        "ENUM_NAME_OVERRIDES": {"EmergencyDispositionEnum":"emergency.inputs.DISPOSITIONS", "ExceptionalDepartureKindEnum": "emergency.inputs.EXCEPTIONAL_DEPARTURE_KINDS", "StoreKindEnum": "pharmacy_ops.models.Store.Kind", "ClinicalEntryKindEnum": "ehr.inputs.DOCUMENTATION_KINDS"}}
EMAIL_BACKEND = os.getenv("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend" if DEBUG else "django.core.mail.backends.smtp.EmailBackend")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL","carebridge@example.invalid")

EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "25"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "0") == "1"
NURSING_EMAR_DEMO = os.getenv("NURSING_EMAR_DEMO") == "1"

NURSING_EMAR_SECOND_CHECK = os.getenv("NURSING_EMAR_SECOND_CHECK") == "1"

SPECTACULAR_SETTINGS["POSTPROCESSING_HOOKS"] = [
    "drf_spectacular.hooks.postprocess_schema_enums", "nursing.schema.command_contracts"
]

# Server-controlled campus archive locations and optional authorization headers.
import json
RIS_ARCHIVES = json.loads(os.environ.get("RIS_ARCHIVES_JSON","{}"))
ED_SAFEGUARDING_USERS = json.loads(os.getenv("ED_SAFEGUARDING_USERS_JSON", "{}"))
ED_COMPARISON_CAMPUSES = json.loads(os.getenv("ED_COMPARISON_CAMPUSES_JSON", "{}"))
ED_CAMPUS_TRANSFER_ROUTES = json.loads(os.getenv("ED_CAMPUS_TRANSFER_ROUTES_JSON", "{}"))

SPECTACULAR_SETTINGS["POSTPROCESSING_HOOKS"].append("radiology.schema.command_contracts")

LABORATORY_DEMO_POLICY_WINDOWS = os.getenv("LABORATORY_DEMO_POLICY_WINDOWS") == "1"
