"""Configuración de Orienta por entorno (ENG-01).

Entornos (`DJANGO_ENV`): ``dev`` (por defecto), ``ci``, ``staging`` y ``prod``.

- ``dev``/``ci``: si no hay variables de entorno, las claves se leen del runtime privado
  creado por ``herramientas/inicializar.py`` (fuera de Git) y la base es SQLite, salvo que
  se defina ``DATABASE_URL``.
- ``staging``/``prod``: exigen ``DJANGO_SECRET_KEY``, ``ORIENTA_PAYLOAD_KEY`` y una
  ``DATABASE_URL`` de PostgreSQL. Cada secreto acepta la variante ``*_FILE`` para secretos
  montados como archivo (Docker/Kubernetes). Sin ellos el proceso no arranca.

No admitir datos personales reales mientras los gates de privacidad y legales sigan abiertos
(ver ``docs/release/gates.md``).
"""

import base64
import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
DJANGO_ENV = os.environ.get("DJANGO_ENV", "dev").strip().lower()
if DJANGO_ENV not in {"dev", "ci", "staging", "prod"}:
    raise ImproperlyConfigured("DJANGO_ENV debe ser dev, ci, staging o prod.")
IS_DEPLOYED = DJANGO_ENV in {"staging", "prod"}
RUNTIME = Path(os.environ.get("ORIENTA_RUNTIME_DIR", BASE_DIR / ".runtime")).resolve()


def _secret(name: str) -> str | None:
    """Lee NAME o el archivo indicado en NAME_FILE, sin registrar su valor."""
    value = os.environ.get(name)
    if value:
        return value.strip()
    path = os.environ.get(f"{name}_FILE")
    if path:
        return Path(path).read_text(encoding="utf-8").strip()
    return None


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "si", "sí", "on"}


def _env_list(name: str, default: str) -> list[str]:
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


def _load_secret_key() -> str:
    value = _secret("DJANGO_SECRET_KEY")
    if value:
        if IS_DEPLOYED and len(value) < 50:
            raise ImproperlyConfigured("DJANGO_SECRET_KEY debe tener al menos 50 caracteres.")
        return value
    if IS_DEPLOYED:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY es obligatoria en staging y prod.")
    return (RUNTIME / "django.key").read_text().strip()


def _load_payload_key() -> bytes:
    value = _secret("ORIENTA_PAYLOAD_KEY")
    if value:
        padded = value + "=" * (-len(value) % 4)
        key = base64.urlsafe_b64decode(padded)
        if len(key) != 32:
            raise ImproperlyConfigured("ORIENTA_PAYLOAD_KEY debe codificar 32 bytes (base64url).")
        return key
    if IS_DEPLOYED:
        raise ImproperlyConfigured("ORIENTA_PAYLOAD_KEY es obligatoria en staging y prod.")
    return (RUNTIME / "payload.key").read_bytes()


def _load_previous_payload_keys() -> list[bytes]:
    """Claves anteriores (separadas por coma) aceptadas solo para descifrar durante una rotación."""
    raw = _secret("ORIENTA_PAYLOAD_KEYS_PREVIOUS") or ""
    keys = []
    for item in (part.strip() for part in raw.split(",")):
        if item:
            key = base64.urlsafe_b64decode(item + "=" * (-len(item) % 4))
            if len(key) != 32:
                raise ImproperlyConfigured("Cada clave anterior debe codificar 32 bytes.")
            keys.append(key)
    return keys


SECRET_KEY = _load_secret_key()
PAYLOAD_KEY = _load_payload_key()
PAYLOAD_KEYS_PREVIOUS = _load_previous_payload_keys()
DEBUG = _env_bool("DJANGO_DEBUG", False) and not IS_DEPLOYED
ALLOWED_HOSTS = _env_list(
    "DJANGO_ALLOWED_HOSTS", "" if IS_DEPLOYED else "127.0.0.1,localhost,testserver"
)
if IS_DEPLOYED and not ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS es obligatoria en staging y prod.")
CSRF_TRUSTED_ORIGINS = _env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")
ROOT_URLCONF = "orienta.urls"
WSGI_APPLICATION = "orienta.wsgi.application"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "orienta",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    *(["whitenoise.middleware.WhiteNoiseMiddleware"] if IS_DEPLOYED else []),
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "orienta.middleware.ResponsePolicy",
]

DATABASE_URL = _secret("DATABASE_URL")
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=int(os.environ.get("DB_CONN_MAX_AGE", "60")),
            conn_health_checks=True,
            ssl_require=_env_bool("DB_SSL_REQUIRE", IS_DEPLOYED),
        )
    }
    if IS_DEPLOYED and DATABASES["default"]["ENGINE"] != "django.db.backends.postgresql":
        raise ImproperlyConfigured("staging y prod solo admiten PostgreSQL.")
elif IS_DEPLOYED:
    raise ImproperlyConfigured("DATABASE_URL (PostgreSQL) es obligatoria en staging y prod.")
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": RUNTIME / "orienta.sqlite3",
            "OPTIONS": {"timeout": 20, "transaction_mode": "IMMEDIATE"},
        }
    }

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.csrf",
            ]
        },
    }
]
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(os.environ.get("DJANGO_STATIC_ROOT", RUNTIME / "static"))
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedManifestStaticFilesStorage"
            if IS_DEPLOYED
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        )
    },
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "America/Santiago"
LANGUAGE_CODE = "es-cl"
LOGIN_URL = "/acceso/"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_AGE = 1800
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_SECURE = IS_DEPLOYED
CSRF_COOKIE_SECURE = IS_DEPLOYED
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
if IS_DEPLOYED:
    SECURE_SSL_REDIRECT = _env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    # La sonda interna del contenedor consulta /health/ por HTTP en loopback.
    SECURE_REDIRECT_EXEMPT = [r"^health/$", r"^health/ready/$"]
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = _env_bool("DJANGO_HSTS_INCLUDE_SUBDOMAINS", True)
    SECURE_HSTS_PRELOAD = _env_bool("DJANGO_HSTS_PRELOAD", False)
    SESSION_COOKIE_NAME = "__Host-orienta-sesion"
    CSRF_COOKIE_NAME = "__Host-orienta-csrf"
    if _env_bool("DJANGO_BEHIND_TLS_PROXY", False):
        # Solo si el proxy inverso elimina y reescribe X-Forwarded-Proto.
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    # W021: la inclusión en la lista HSTS preload es una decisión del dueño del dominio
    # (BIZ-01); se activa con DJANGO_HSTS_PRELOAD=true después de registrarlo.
    SILENCED_SYSTEM_CHECKS = [] if SECURE_HSTS_PRELOAD else ["security.W021"]

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]
DATA_UPLOAD_MAX_MEMORY_SIZE = 65536
DATA_UPLOAD_MAX_NUMBER_FIELDS = 60
# ENG-02 · privacidad y seguridad
ORIENTA_PRIVACY_NOTICE_VERSION = "AVISO-2026-12-v1"
ORIENTA_MIN_SELF_SIGNUP_AGE_BAND = "14-17"
# Cuentas sin actividad se suprimen pasado este plazo (purgar_datos). Valor provisional:
# lo fija la revisión legal (BIZ-01) y se informa en el aviso de privacidad.
ORIENTA_RETENTION_DAYS = int(os.environ.get("ORIENTA_RETENTION_DAYS", "365"))
ORIENTA_AUDIT_RETENTION_DAYS = int(os.environ.get("ORIENTA_AUDIT_RETENTION_DAYS", "180"))
ORIENTA_THROTTLE = {
    "window_seconds": int(os.environ.get("ORIENTA_THROTTLE_WINDOW", "900")),
    "per_alias": int(os.environ.get("ORIENTA_THROTTLE_PER_ALIAS", "8")),
    "per_ip": int(os.environ.get("ORIENTA_THROTTLE_PER_IP", "40")),
}
ORIENTA_TRUST_X_FORWARDED_FOR = _env_bool("ORIENTA_TRUST_X_FORWARDED_FOR", False)
ORIENTA_CONTACT_EMAIL = os.environ.get("ORIENTA_CONTACT_EMAIL", "")
# Registro de supresiones fuera de la base, para reaplicarlas tras restaurar un respaldo.
ORIENTA_TOMBSTONE_LOG = os.environ.get("ORIENTA_TOMBSTONE_LOG") or str(
    RUNTIME / "supresiones.jsonl"
)

# ENG-03 · operación
ORIENTA_METRICS_TOKEN = _secret("ORIENTA_METRICS_TOKEN") or ""
ORIENTA_ALERT_WEBHOOK = _secret("ORIENTA_ALERT_WEBHOOK") or ""
ORIENTA_BACKUP_DIR = os.environ.get("ORIENTA_BACKUP_DIR") or str(RUNTIME / "respaldos")
ORIENTA_BACKUP_RETENTION_DAYS = int(os.environ.get("ORIENTA_BACKUP_RETENTION_DAYS", "30"))
ORIENTA_JOB_LOCK_SECONDS = int(os.environ.get("ORIENTA_JOB_LOCK_SECONDS", "600"))
# Sin worker (dev local), los trabajos pedidos desde la web se procesan en la misma petición.
ORIENTA_JOBS_EAGER = _env_bool("ORIENTA_JOBS_EAGER", DJANGO_ENV == "dev")
ORIENTA_ALERTS = {
    "backup_max_age_seconds": 26 * 3600,
    "worker_max_silence_seconds": 300,
    "job_max_wait_seconds": 900,
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {"sin_pii": {"()": "orienta.security.PIISanitizingFilter"}},
    "formatters": {
        "technical": {
            "format": "{asctime} {levelname} {name} env=" + DJANGO_ENV + " {message}",
            "style": "{",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "technical",
            "filters": ["sin_pii"],
        }
    },
    "loggers": {
        "orienta": {"handlers": ["console"], "level": os.environ.get("ORIENTA_LOG_LEVEL", "INFO")},
        # Los errores 4xx/5xx los registra ResponsePolicy sin URL ni query string.
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}
