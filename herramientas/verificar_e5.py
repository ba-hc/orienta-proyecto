#!/usr/bin/env python3
"""Verifica la preparación de E5: documentos, voces, tiempos y diapositivas."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

RAIZ = Path(__file__).resolve().parent.parent
E5 = RAIZ / "docs" / "E5"
REQUERIDOS = [
    E5 / "README.md",
    E5 / "Guion_Defensa.md",
    E5 / "Checklist_Ensayo.md",
    E5 / "Banco_Preguntas.md",
    E5 / "Contingencia_Demo.md",
    E5 / "Acta_Ensayo.md",
    E5 / "Defensa_Final.pptx",
    E5 / "Defensa_Final.pdf",
]
VOCES = ["Jorge", "Benjamín", "Mauro", "Diego", "Lucas"]
BLOQUES = 18  # bloques cronometrados del guion
LAMINAS = 29  # 17 de exposición + 12 de respaldo, todas con notas
PATRON_ENLACE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PATRON_BLOQUE = re.compile(r"```.*?```", re.DOTALL)
PATRON_CODIGO = re.compile(r"`[^`]*`")


def limpiar(texto: str) -> str:
    return PATRON_CODIGO.sub("", PATRON_BLOQUE.sub("", texto))


def verificar_enlaces() -> tuple[int, list[str]]:
    revisados = 0
    errores: list[str] = []
    for documento in sorted(E5.glob("*.md")):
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


def verificar_pptx() -> tuple[int, int, list[str]]:
    errores: list[str] = []
    ruta = E5 / "Defensa_Final.pptx"
    if not ruta.is_file():
        return 0, 0, ["falta Defensa_Final.pptx"]
    try:
        with zipfile.ZipFile(ruta) as paquete:
            nombres = paquete.namelist()
            laminas = [n for n in nombres if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
            notas = [n for n in nombres if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)]
    except zipfile.BadZipFile:
        return 0, 0, ["Defensa_Final.pptx no es un OOXML válido"]
    if len(laminas) != LAMINAS:
        errores.append(f"se esperaban {LAMINAS} láminas y hay {len(laminas)}")
    if len(notas) != LAMINAS:
        errores.append(f"se esperaban {LAMINAS} notas de expositor y hay {len(notas)}")
    return len(laminas), len(notas), errores


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="ruta del reporte JSON")
    opciones = parser.parse_args()

    errores: list[str] = []
    for ruta in REQUERIDOS:
        if not ruta.is_file():
            errores.append(f"falta: {ruta.relative_to(RAIZ)}")

    guion = (E5 / "Guion_Defensa.md").read_text(encoding="utf-8")
    for voz in VOCES:
        if voz not in guion:
            errores.append(f"el guion no menciona la voz {voz}")
    for numero in range(1, BLOQUES + 1):
        if f"| {numero} |" not in guion:
            errores.append(f"el guion no contiene el bloque {numero}")
    if "13:55–14:05" not in guion:
        errores.append("el guion no reserva el cierre 13:55–14:05")
    if "15 minutos" not in guion:
        errores.append("el guion no declara el formato de 15 minutos")

    acta = (E5 / "Acta_Ensayo.md").read_text(encoding="utf-8")
    for campo in ["Fecha y hora", "Participantes", "Tiempos observados", "Validación del acta"]:
        if campo not in acta:
            errores.append(f"el acta no contiene el campo «{campo}»")
    if "Completar después del ensayo" not in acta:
        errores.append("el acta no advierte que debe completarse tras un ensayo real")

    laminas, notas, errores_pptx = verificar_pptx()
    errores.extend(errores_pptx)

    enlaces, errores_enlaces = verificar_enlaces()
    errores.extend(errores_enlaces)

    pdf = E5 / "Defensa_Final.pdf"
    pdf_bytes = pdf.stat().st_size if pdf.is_file() else 0
    if pdf_bytes < 20_000:
        errores.append(f"Defensa_Final.pdf parece incompleto ({pdf_bytes} bytes)")

    reporte = {
        "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "documentos": len(REQUERIDOS),
        "voces": len(VOCES),
        "bloques_guion": BLOQUES,
        "laminas": laminas,
        "notas_expositor": notas,
        "pdf_bytes": pdf_bytes,
        "enlaces_locales_revisados": enlaces,
        "errores": errores,
        "resultado": "ok" if not errores else "falla",
    }

    print(f"Documentos: {len(REQUERIDOS)}")
    print(f"Voces: {len(VOCES)} · bloques: {BLOQUES}")
    print(f"Láminas: {laminas} · notas: {notas} · PDF: {pdf_bytes} bytes")
    print(f"Enlaces locales: {enlaces}")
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
