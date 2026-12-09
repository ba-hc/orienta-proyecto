"""Inicializa SOLO la carpeta runtime propia de esta demostración."""
import json
import os
from pathlib import Path
import secrets

base = Path(__file__).resolve().parent
runtime = Path(os.environ.get("ORIENTA_RUNTIME_DIR", base / ".runtime")).resolve()
runtime.mkdir(parents=True, exist_ok=True, mode=0o700)
for name, value in [("django.key", secrets.token_urlsafe(60).encode()), ("payload.key", secrets.token_bytes(32))]:
    path = runtime / name
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(value)
    except FileExistsError:
        pass
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orienta_poc.settings")
import django
django.setup()
from django.core.management import call_command
from orienta_poc.models import Offer

call_command("migrate", run_syncdb=True, verbosity=0)
fixture = json.loads((base / "fixture.json").read_text())
for row in fixture:
    Offer.objects.update_or_create(code=row["code"], defaults={k: v for k, v in row.items() if k != "code"})
print("PoC inicializada: dos ofertas ficticias, cero datos reales. No publica ningún servicio.")
