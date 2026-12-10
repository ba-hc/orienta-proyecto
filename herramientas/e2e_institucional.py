"""E2E del panel institucional (PROD-02) en navegador real.

Recorrido: alta del establecimiento (comando) → la administración acepta la invitación →
configura TOTP → crea un curso → emite un enlace de estudiante → el estudiante se registra y
autoriza compartir → la administración ve el agregado oculto (k < 10) → reporte CSV por la
cola → el enlace firmado no sirve sin firma → baja del establecimiento.
Requiere el servidor en ORIENTA_E2E_BASE y el mismo entorno de base de datos (DJANGO_ENV,
DATABASE_URL u ORIENTA_RUNTIME_DIR) para ejecutar los comandos de gestión.
Uso: e2e_institucional.py [--navegadores chromium,firefox,webkit] [--salida archivo.json]
"""

import argparse
import base64
import datetime
import hashlib
import hmac
import json
import os
import re
import secrets
import struct
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get("ORIENTA_E2E_BASE", "http://127.0.0.1:19039")
parser = argparse.ArgumentParser()
parser.add_argument("--navegadores", default="chromium")
parser.add_argument("--salida", default="e2e_institucional.json")
args = parser.parse_args()


def manage(*argv: str) -> str:
    result = subprocess.run(
        [sys.executable, "manage.py", *argv], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return result.stdout


def totp(secret: str) -> str:
    key = base64.b32decode(secret + "=" * (-len(secret) % 8), casefold=True)
    digest = hmac.new(key, struct.pack(">Q", int(time.time() // 30)), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    return str((struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF) % 10**6).zfill(6)


def create_account(page, alias, password, band="18+", share=False):
    page.get_by_label("Alias", exact=False).fill(alias)
    page.get_by_label("Contraseña", exact=False).fill(password)
    page.get_by_label("Tu edad", exact=False).select_option(band)
    page.get_by_label("Leí el aviso de privacidad", exact=False).check()
    if share:
        page.get_by_label("Autorizo que mi establecimiento", exact=False).check()
    page.get_by_role("button", name="Aceptar invitación").click()


commit = subprocess.run(
    ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
).stdout.strip()
results = []
with sync_playwright() as p:
    for engine in [name.strip() for name in args.navegadores.split(",") if name.strip()]:
        launch = {"headless": True}
        if engine == "chromium" and os.environ.get("ORIENTA_E2E_CHROMIUM"):
            launch["executable_path"] = os.environ["ORIENTA_E2E_CHROMIUM"]
        browser = getattr(p, engine).launch(**launch)
        slug = "e2e-" + secrets.token_hex(4)
        began = time.perf_counter()
        out = manage("crear_institucion", slug, "Colegio E2E", "--cupos", "5", "--url-base", BASE)
        admin_link = re.search(r"(https?://\S+/invitacion/\S+/)", out).group(1)

        admin = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = admin.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(admin_link)
        create_account(page, "adm_" + secrets.token_hex(4), secrets.token_urlsafe(18))
        page.get_by_role("heading", name="Configura tu segundo factor").wait_for()
        secret = page.locator("code.secret").first.inner_text().replace(" ", "")
        page.get_by_label("Código de 6 dígitos", exact=False).fill(totp(secret))
        page.get_by_role("button", name="Confirmar código").click()
        page.get_by_role("heading", name="Colegio E2E").wait_for()
        page.get_by_label("Nombre del curso", exact=False).fill("4°A")
        page.get_by_label("Año", exact=False).fill("2027")
        page.get_by_role("button", name="Crear curso").click()
        page.get_by_role("link", name="4°A").click()
        page.get_by_label("Cantidad de invitaciones", exact=False).fill("1")
        page.get_by_role("button", name="Generar enlaces").click()
        student_link = page.locator("ol.token-list code").first.inner_text().strip()
        cohort_url = page.get_by_role("link", name="Volver").get_attribute("href")

        student = browser.new_context(viewport={"width": 360, "height": 900})
        spage = student.new_page()
        spage.goto(student_link)
        assert "no</strong> verá tus respuestas" in spage.content()
        create_account(
            spage, "est_" + secrets.token_hex(4), secrets.token_urlsafe(18), "14-17", True
        )
        spage.wait_for_url(BASE + "/")
        assert "Colegio E2E" in spage.locator("main").inner_text()
        spage.goto(student_link)
        assert "no está disponible" in spage.locator("main").inner_text()  # un solo uso

        page.goto(BASE + cohort_url)
        main = page.locator("main").inner_text()
        assert "1 estudiantes vinculados · 1 autorizaron" in main
        assert "menos de 10" in main and "est_" not in main
        page.get_by_role("button", name="Generar reporte CSV").click()
        link = page.get_by_role("link", name="Descargar CSV")
        if link.count() == 0:
            manage("procesar_trabajos", "--una-vez")
            page.reload()
        href = page.get_by_role("link", name="Descargar CSV").get_attribute("href")
        csv_response = admin.request.get(BASE + href)
        assert csv_response.status == 200 and b"agregados ocultos" in csv_response.body()
        assert admin.request.get(BASE + href.split("?")[0]).status == 404
        page.screenshot(
            path=str(ROOT / f"evidencia/navegador/{engine}-1440-panel.png"), full_page=True
        )
        assert "Validación en seco" in manage("dar_baja_institucion", slug)
        manage("dar_baja_institucion", slug, "--aplicar")
        assert admin.request.get(BASE + f"/institucion/{slug}/").status == 404
        assert not errors, errors
        results.append(
            {
                "engine": engine,
                "version": browser.version,
                "status": "pass",
                "seconds": round(time.perf_counter() - began, 2),
                "steps": "alta,invitacion_admin,totp,curso,enlace_unico,alta_estudiante_360,"
                "reuso_rechazado,agregado_oculto_k10,reporte_cola,enlace_firmado,baja",
                "commit": commit,
                "fecha": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            }
        )
        print(engine, "PASS", flush=True)
        admin.close()
        student.close()
        browser.close()
(ROOT / "evidencia" / args.salida).write_text(
    json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
