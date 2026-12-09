#!/usr/bin/env python3
"""Verifica la estructura y los enlaces del paquete E4."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

RAIZ = Path(__file__).resolve().parent.parent
E4 = RAIZ / "docs" / "E4"
REQUERIDOS = [
    E4 / "README.md",
    E4 / "Informe_Final.md",
    E4 / "Matriz_R4.md",
    E4 / "Manifiesto_Paquete.md",
    E4 / "Declaracion_IA_E4.md",
    E4 / "gestion" / "README.md",
    E4 / "gestion" / "Plan_Ejecucion.md",
    E4 / "gestion" / "Matriz_Riesgos.md",
    E4 / "gestion" / "Costos.md",
    E4 / "gestion" / "Bitacora_E4.md",
    E4 / "gestion" / "Registro_HH.csv",
    E4 / "gestion" / "Plantilla_Acta.md",
    E4 / "gestion" / "Plantilla_Reflexion_Individual.md",
]
PATRON_ENLACE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PATRON_BLOQUE = re.compile(r"```.*?```", re.DOTALL)
PATRON_CODIGO = re.compile(r"`[^`]*`")


def limpiar(texto: str) -> str:
    return PATRON_CODIGO.sub("", PATRON_BLOQUE.sub("", texto))


def verificar_enlaces() -> tuple[int, list[str]]:
    revisados = 0
    errores: list[str] = []
    for documento in sorted(E4.rglob("*.md")):
        texto = limpiar(documento.read_text(encoding="utf-8"))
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

    errores: list[str] = []
    for ruta in REQUERIDOS:
        if not ruta.is_file():
            errores.append(f"falta: {ruta.relative_to(RAIZ)}")

    matriz = (E4 / "Matriz_R4.md").read_text(encoding="utf-8")
    for numero in range(1, 13):
        if f"C{numero} ·" not in matriz:
            errores.append(f"Matriz_R4 no contiene C{numero}")

    manifiesto = (E4 / "Manifiesto_Paquete.md").read_text(encoding="utf-8")
    for numero in range(1, 8):
        if f"| {numero} |" not in manifiesto:
            errores.append(f"Manifiesto no contiene el artefacto {numero}")

    enlaces, errores_enlaces = verificar_enlaces()
    errores.extend(errores_enlaces)
    reporte = {
        "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "documentos_requeridos": len(REQUERIDOS),
        "enlaces_locales_revisados": enlaces,
        "criterios_r4": 12,
        "artefactos": 7,
        "errores": errores,
        "resultado": "ok" if not errores else "falla",
    }

    print(f"Documentos requeridos: {len(REQUERIDOS)}")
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
