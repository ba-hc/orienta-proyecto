"""Enriquecimiento trazable del catálogo UdeC (DATA-01): duración y arancel.

La validación en seco es el comportamiento predeterminado y reporta cobertura con
denominador. --aplicar publica el lote en una transacción y registra el estado previo;
--revertir ID restaura exactamente ese estado (rollback). Los faltantes nunca son cero.
"""

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orienta.settings")
import django

django.setup()
from orienta.enrichment import (  # noqa: E402
    EnrichmentError,
    apply_rows,
    coverage,
    load_file,
    revert_batch,
    validate_rows,
)

parser = argparse.ArgumentParser()
parser.add_argument("--aplicar", action="store_true", help="Publica el lote validado.")
parser.add_argument("--revertir", type=int, help="Revierte el lote indicado (rollback).")
parser.add_argument("--json", action="store_true", help="Imprime la cobertura en JSON.")
args = parser.parse_args()

try:
    if args.revertir:
        batch = revert_batch(args.revertir)
        print(f"Lote {batch.pk} revertido: {batch.rows} atributos restaurados.")
    else:
        rows, digest = load_file()
        validate_rows(rows)
        if args.aplicar:
            batch = apply_rows(rows, digest)
            print(f"Lote {batch.pk} aplicado atómicamente ({batch.rows} filas).")
        else:
            print(f"Validación en seco: {len(rows)} filas válidas; no se modificó la base.")
except EnrichmentError as error:
    raise SystemExit(f"Rechazado sin cambios: {error}") from error

report = coverage()
if args.json:
    print(json.dumps(report, ensure_ascii=False, indent=2))
else:
    for entry in report:
        print(f"{entry['campus']} · ofertas activas: {entry['ofertas']}")
        for dimension in ("duracion", "arancel"):
            data = entry[dimension]
            print(f"  {dimension}: {data['con_dato']}/{entry['ofertas']} ({data['porcentaje']}%)")
