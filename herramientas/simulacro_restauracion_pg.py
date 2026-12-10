"""Simulacro de respaldo y restauración en PostgreSQL con datos sintéticos (ENG-03, RNF-D02).

Crea una base desechable, carga el catálogo y 360 procesos sintéticos completos, respalda,
registra supresiones y altas posteriores al respaldo, destruye la base, restaura y mide.

Uso:
  ORIENTA_SIMULACRO_ADMIN_URL=postgres://usuario:clave@127.0.0.1:5432/postgres \\
    .venv/bin/python herramientas/simulacro_restauracion_pg.py [--procesos 360]

El usuario debe poder crear bases. No toca ninguna base existente.
"""

import argparse
import json
import os
import platform
import secrets
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse, urlunparse

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--procesos", type=int, default=360)
args = parser.parse_args()
admin_url = os.environ.get("ORIENTA_SIMULACRO_ADMIN_URL")
if not admin_url:
    raise SystemExit("Define ORIENTA_SIMULACRO_ADMIN_URL (usuario con permiso CREATEDB).")

import psycopg  # noqa: E402

scratch = f"orienta_simulacro_{secrets.token_hex(4)}"
parts = urlparse(admin_url)
scratch_url = urlunparse(parts._replace(path=f"/{scratch}"))
work = Path(tempfile.mkdtemp(prefix="orienta-simulacro-"))


def admin(sql: str) -> None:
    with psycopg.connect(admin_url, autocommit=True) as conn:
        conn.execute(sql)


admin(f'CREATE DATABASE "{scratch}"')
os.environ.update(
    {
        "DJANGO_ENV": "ci",
        "DATABASE_URL": scratch_url,
        "DB_SSL_REQUIRE": "false",
        "ORIENTA_RUNTIME_DIR": str(work / "runtime"),
        "ORIENTA_BACKUP_DIR": str(work / "respaldos"),
        "ORIENTA_TOMBSTONE_LOG": str(work / "estado" / "supresiones.jsonl"),
        "DJANGO_SETTINGS_MODULE": "orienta.settings",
    }
)
subprocess.run([sys.executable, str(ROOT / "herramientas/inicializar.py")], check=True)
sys.path.insert(0, str(ROOT))
import django  # noqa: E402

django.setup()
from django.contrib.auth.models import User  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connection, connections  # noqa: E402

from orienta.catalogue import import_catalogue  # noqa: E402
from orienta.domain import decrypt_riasec_response, finalize_riasec_attempt  # noqa: E402
from orienta.domain import save_riasec_progress  # noqa: E402
from orienta.models import (  # noqa: E402
    Comparison,
    InterestResponse,
    Offer,
    Priority,
    Process,
    RiasecResult,
    SavedOffer,
)
from orienta.security import record_tombstone  # noqa: E402

report: dict = {"inicio": datetime.now(timezone.utc).isoformat()}
try:
    call_command("migrate", "--noinput", verbosity=0)
    import_catalogue(json.loads((ROOT / "data/catalogo_udec_2027.json").read_text("utf-8")))
    offers = list(Offer.objects.order_by("code")[:2])
    started = time.perf_counter()
    for index in range(args.procesos):
        user = User.objects.create_user(f"sim_{index:04d}", password=None)
        process = Process.objects.create(owner=user)
        save_riasec_progress(process, {item: (item + index) % 5 for item in range(1, 31)})
        finalize_riasec_attempt(process)
        Priority.objects.create(process=process, dimension="duracion", level=1 + index % 3)
        SavedOffer.objects.create(process=process, offer=offers[0])
        SavedOffer.objects.create(process=process, offer=offers[1])
        Comparison.objects.create(process=process, offer_a=offers[0], offer_b=offers[1])
    report["carga_sintetica_segundos"] = round(time.perf_counter() - started, 3)

    def counts() -> dict:
        return {
            "cuentas": User.objects.count(),
            "procesos": Process.objects.count(),
            "respuestas_cifradas": InterestResponse.objects.count(),
            "perfiles_riasec": RiasecResult.objects.count(),
            "comparaciones": Comparison.objects.count(),
            "ofertas_activas": Offer.objects.filter(active=True).count(),
        }

    before = counts()
    report["antes_del_respaldo"] = before

    started = time.perf_counter()
    call_command("respaldar", stdout=open(os.devnull, "w"))
    report["respaldo_segundos"] = round(time.perf_counter() - started, 3)
    backup = sorted((work / "respaldos").glob("orienta-*.orbk"))[-1]
    report["respaldo_bytes"] = backup.stat().st_size
    backup_done = time.time()

    # Cambios posteriores al respaldo: 3 supresiones (deben reaplicarse) y 2 altas
    # (se pierden: es la ventana RPO).
    for user in User.objects.order_by("pk")[:3]:
        record_tombstone(user)
        user.delete()
    for index in range(2):
        User.objects.create_user(f"sim_post_{index}", password=None)

    # Desastre: la base se pierde por completo.
    connections.close_all()
    admin(f'DROP DATABASE "{scratch}" WITH (FORCE)')
    admin(f'CREATE DATABASE "{scratch}"')
    failure_at = time.time()

    started = time.perf_counter()
    call_command("restaurar", str(backup), "--aplicar", stdout=open(os.devnull, "w"))
    rto = time.perf_counter() - started
    after = counts()
    sample = InterestResponse.objects.select_related("process").order_by("?")[:50]
    decrypted = sum(
        1 for r in sample if 0 <= decrypt_riasec_response(r, r.process.instrument_version) <= 4
    )
    with connection.cursor() as cursor:
        cursor.execute("SHOW server_version")
        server_version = cursor.fetchone()[0]
    expected = dict(before)
    for key in ("cuentas", "procesos", "perfiles_riasec", "comparaciones"):
        expected[key] -= 3
    expected["respuestas_cifradas"] -= 3 * 30
    report.update(
        {
            "despues_de_restaurar": after,
            "esperado_despues": expected,
            "coincide": after == expected,
            "muestras_descifradas_ok": f"{decrypted}/{len(sample)}",
            "rto_segundos": round(rto, 3),
            "rto_objetivo_segundos": 14400,
            "antiguedad_respaldo_al_fallo_segundos": round(failure_at - backup_done, 3),
            "rpo_objetivo_segundos": 86400,
            "supresiones_reaplicadas": 3,
            "altas_perdidas_en_ventana_rpo": 2,
            "postgresql_servidor": server_version,
            "pg_dump": subprocess.run(
                ["pg_dump", "--version"], capture_output=True, text=True
            ).stdout.strip(),
            "python": platform.python_version(),
            "commit": subprocess.run(
                ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
            ).stdout.strip(),
            "limites": (
                "Simulacro local con datos sintéticos y un único equipo. El RTO mide la "
                "restauración de la base, no el aprovisionamiento de infraestructura ni la "
                "decisión humana de restaurar. El RPO de 24 h depende de programar `respaldar` "
                "al menos una vez al día; aquí se observa solo la ventana de este ejercicio."
            ),
        }
    )
    if not report["coincide"]:
        raise SystemExit(f"La restauración no coincide: {after} != {expected}")
finally:
    connections.close_all()
    admin(f'DROP DATABASE IF EXISTS "{scratch}" WITH (FORCE)')
    report["fin"] = datetime.now(timezone.utc).isoformat()
    out = ROOT / "evidencia/restauracion_postgresql.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in ("coincide", "rto_segundos")}, ensure_ascii=False))
