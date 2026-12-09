#!/usr/bin/env python3
"""Verifica el paquete de antecedentes E2 y sus enlaces locales.

No reejecuta la PoC ni los contratos SQLite: comprueba integridad documental.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

RAIZ = Path(__file__).resolve().parent.parent
PAQUETE = RAIZ / "docs" / "antecedentes"
INVENTARIO = PAQUETE / "INVENTARIO.csv"
EXCLUIDOS = {"README.md", "PROCEDENCIA_E2.md", "INVENTARIO.md", "INVENTARIO.csv"}
PATRON_ENLACE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PATRON_BLOQUE = re.compile(r"```.*?```", re.DOTALL)
PATRON_CODIGO = re.compile(r"`[^`]*`")


def sha256(ruta: Path) -> str:
    digest = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            digest.update(bloque)
    return digest.hexdigest()


def leer_inventario() -> list[dict[str, str]]:
    with INVENTARIO.open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def verificar_inventario(filas: list[dict[str, str]]) -> list[str]:
    errores: list[str] = []
    vistas: set[str] = set()
    for fila in filas:
        ruta_rel = fila["ruta"]
        if ruta_rel in vistas:
            errores.append(f"fila duplicada: {ruta_rel}")
            continue
        vistas.add(ruta_rel)
        ruta = PAQUETE / ruta_rel
        if not ruta.is_file():
            errores.append(f"falta: {ruta_rel}")
            continue
        if str(ruta.stat().st_size) != fila["bytes"]:
            errores.append(f"tamaño distinto: {ruta_rel}")
        if sha256(ruta) != fila["sha256"]:
            errores.append(f"sha256 distinto: {ruta_rel}")

    reales = {
        ruta.relative_to(PAQUETE).as_posix()
        for ruta in PAQUETE.rglob("*")
        if ruta.is_file() and ruta.name not in EXCLUIDOS
    }
    for ruta_rel in sorted(reales - vistas):
        errores.append(f"no inventariado: {ruta_rel}")
    return errores


def limpiar_markdown(texto: str) -> str:
    return PATRON_CODIGO.sub("", PATRON_BLOQUE.sub("", texto))


def verificar_enlaces() -> tuple[int, list[str]]:
    revisados = 0
    errores: list[str] = []
    for documento in sorted(PAQUETE.rglob("*.md")):
        texto = limpiar_markdown(documento.read_text(encoding="utf-8"))
        for coincidencia in PATRON_ENLACE.finditer(texto):
            destino = coincidencia.group(1).strip()
            if destino.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            partes = urlsplit(destino)
            if not partes.path:
                continue
            revisados += 1
            ruta = (documento.parent / unquote(partes.path)).resolve()
            if not ruta.exists():
                errores.append(f"{documento.relative_to(RAIZ)} -> {destino}")
    return revisados, errores


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="ruta del reporte JSON")
    opciones = parser.parse_args()

    filas = leer_inventario()
    errores_inventario = verificar_inventario(filas)
    enlaces, errores_enlaces = verificar_enlaces()
    errores = errores_inventario + errores_enlaces
    reporte = {
        "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "paquete": str(PAQUETE.relative_to(RAIZ)),
        "inventario": str(INVENTARIO.relative_to(RAIZ)),
        "archivos_inventariados": len(filas),
        "enlaces_locales_revisados": enlaces,
        "errores": errores,
        "resultado": "ok" if not errores else "falla",
    }

    print(f"Inventario: {len(filas)} archivos")
    print(f"Enlaces locales revisados: {enlaces}")
    print(f"Errores: {len(errores)}")
    for error in errores:
        print(f"  - {error}")

    if opciones.json:
        opciones.json.parent.mkdir(parents=True, exist_ok=True)
        opciones.json.write_text(
            json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Reporte: {opciones.json}")

    return 0 if not errores else 1


if __name__ == "__main__":
    sys.exit(main())
