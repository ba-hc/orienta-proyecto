"""Configuración EXCLUSIVA para una PoC en loopback con datos sintéticos."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RUNTIME = Path(os.environ.get("ORIENTA_RUNTIME_DIR", BASE_DIR / ".runtime")).resolve()
# init_demo.py crea claves privadas distintas en cada instalación, fuera del código.
SECRET_KEY = (RUNTIME / "django.key").read_text().strip()
PAYLOAD_KEY = (RUNTIME / "payload.key").read_bytes()
DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "testserver"]
ROOT_URLCONF = "orienta_poc.urls"
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "orienta_poc"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": RUNTIME / "poc.sqlite3"}}
MIGRATION_MODULES = {"orienta_poc": None}
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"],
              "APP_DIRS": True, "OPTIONS": {"context_processors": ["django.template.context_processors.csrf"]}}]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "America/Santiago"
LANGUAGE_CODE = "es-cl"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
CSRF_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_AGE = 1800
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
# HTTP solo local; no es una configuración lista para internet.
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
