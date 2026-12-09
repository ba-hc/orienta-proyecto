"""Enriquecimiento trazable del catálogo UdeC, limitado a Concepción.

La validación en seco es el comportamiento predeterminado. --aplicar publica
el lote dentro de una transacción; cualquier error revierte todas las filas.
"""
import argparse
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orienta.settings")
import django

django.setup()
from django.core.exceptions import ValidationError
from django.db import transaction
from orienta.models import Campus, Datum, Offer, Source

parser = argparse.ArgumentParser()
parser.add_argument("--aplicar", action="store_true", help="Publica el lote validado.")
args = parser.parse_args()
rows = json.loads((ROOT / "data/atributos_verificados.json").read_text(encoding="utf8"))
if not isinstance(rows, list):
    raise SystemExit("El extracto debe ser una lista.")

seen = set()
for row in rows:
    parsed = urlparse(row.get("url", ""))
    try:
        datetime.date.fromisoformat(row["retrieved"])
        value = float(row["value"])
    except (KeyError, TypeError, ValueError) as error:
        raise SystemExit("Atributo sin fecha o valor válido.") from error
    key = (row.get("code"), row.get("dimension"))
    if (
        parsed.scheme != "https"
        or parsed.hostname != "admision.udec.cl"
        or row.get("dimension") != "duracion"
        or not 1 <= value <= 30
        or row.get("unit") != "semestres"
        or not row.get("period")
        or not row.get("title")
        or not row.get("method")
        or not row.get("sha256")
        or key in seen
    ):
        raise SystemExit("Atributo fuera del contrato o duplicado.")
    seen.add(key)
    if not Offer.objects.filter(code=row["code"], cycle=2027, campus__name="Concepción").exists():
        raise SystemExit(f"Oferta no pertenece al campus Concepción: {row['code']}")

offers = Offer.objects.filter(cycle=2027, campus__name="Concepción", active=True)
denominator = offers.count()
duration_count = Datum.objects.filter(offer__in=offers, dimension="duracion", value__isnull=False).count()
tuition_count = Datum.objects.filter(offer__in=offers, dimension="arancel", value__isnull=False).count()
print(f"Campus Concepción · ofertas activas: {denominator}")
print(f"Duración con valor: {duration_count}/{denominator} ({(100*duration_count/denominator if denominator else 0):.1f}%)")
print(f"Arancel con valor: {tuition_count}/{denominator} ({(100*tuition_count/denominator if denominator else 0):.1f}%)")
print(f"Filas de duración verificadas a cargar: {len(rows)}")

if args.aplicar:
    with transaction.atomic():
        for row in rows:
            source, _ = Source.objects.get_or_create(
                url=row["url"],
                sha256=row["sha256"],
                defaults={"title": row["title"], "retrieved": row["retrieved"]},
            )
            offer = Offer.objects.get(code=row["code"], cycle=2027, campus__name="Concepción")
            Datum.objects.update_or_create(
                offer=offer,
                dimension="duracion",
                defaults={
                    "source": source,
                    "value": row["value"],
                    "unit": row["unit"],
                    "period": row["period"],
                },
            )
    print("Lote aplicado atómicamente.")
else:
    print("Validación en seco: no se modificó la base. Usa --aplicar para publicar.")
