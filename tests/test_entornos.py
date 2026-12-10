"""ENG-01: la configuración por entorno falla cerrada sin secretos ni PostgreSQL."""

import base64
import os
import secrets
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase

ROOT = Path(__file__).resolve().parents[1]


def _run_check(extra_env: dict[str, str], *args: str) -> subprocess.CompletedProcess:
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("DJANGO_", "ORIENTA_PAYLOAD", "DATABASE_URL", "DB_"))
    }
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, "manage.py", "check", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def _prod_env(**overrides: str) -> dict[str, str]:
    env = {
        "DJANGO_ENV": "prod",
        "DJANGO_SECRET_KEY": secrets.token_urlsafe(64),
        "ORIENTA_PAYLOAD_KEY": base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(),
        "DATABASE_URL": "postgres://u:p@db.invalid:5432/orienta",
        "DJANGO_ALLOWED_HOSTS": "orienta.example",
    }
    env.update(overrides)
    return env


class EnvironmentSettingsTests(SimpleTestCase):
    def test_prod_requires_secret_key(self):
        result = _run_check(_prod_env(DJANGO_SECRET_KEY=""))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr)

    def test_prod_rejects_short_secret_key(self):
        result = _run_check(_prod_env(DJANGO_SECRET_KEY="corta"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("50 caracteres", result.stderr)

    def test_prod_requires_payload_key_of_32_bytes(self):
        short = base64.urlsafe_b64encode(secrets.token_bytes(16)).decode()
        result = _run_check(_prod_env(ORIENTA_PAYLOAD_KEY=short))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("32 bytes", result.stderr)

    def test_prod_rejects_sqlite_and_missing_database(self):
        sqlite = _run_check(_prod_env(DATABASE_URL="sqlite:////tmp/orienta.sqlite3"))
        self.assertNotEqual(sqlite.returncode, 0)
        self.assertIn("PostgreSQL", sqlite.stderr)
        missing = _run_check(_prod_env(DATABASE_URL=""))
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("DATABASE_URL", missing.stderr)

    def test_prod_requires_allowed_hosts(self):
        result = _run_check(_prod_env(DJANGO_ALLOWED_HOSTS=""))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_ALLOWED_HOSTS", result.stderr)

    def test_unknown_environment_is_rejected(self):
        result = _run_check({"DJANGO_ENV": "produccion"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_ENV", result.stderr)

    def test_prod_passes_deploy_check_without_warnings(self):
        result = _run_check(_prod_env(), "--deploy", "--fail-level", "WARNING")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_secret_file_variant_is_supported(self):
        import tempfile

        with tempfile.NamedTemporaryFile("w", delete=False) as handle:
            handle.write(secrets.token_urlsafe(64))
        try:
            env = _prod_env(DJANGO_SECRET_KEY="", DJANGO_SECRET_KEY_FILE=handle.name)
            result = _run_check(env)
        finally:
            os.unlink(handle.name)
        self.assertEqual(result.returncode, 0, result.stderr)
