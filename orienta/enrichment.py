"""DATA-01: enriquecimiento trazable del catálogo (duración y arancel) con rollback.

Contrato por dimensión: dominio oficial, unidad, rango y período obligatorios. La
publicación es atómica y guarda el estado previo de cada dato en un ``DataBatch`` para que
``revert_batch`` restaure exactamente lo que había (incluido «no había dato»).
"""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import DataBatch, Datum, Offer, Source

CAMPUSES = ("Concepción", "Chillán", "Los Ángeles")
CONTRACT = {
    "duracion": {"hosts": {"admision.udec.cl"}, "unit": "semestres", "range": (1, 30)},
    "arancel": {
        "hosts": {"documentos.udec.cl"},
        "unit": "CLP/año",
        "range": (100_000, 50_000_000),
    },
}


class EnrichmentError(ValueError):
    pass


def _data_dir() -> Path:
    return Path(settings.BASE_DIR) / "data"


def validate_rows(rows) -> list[dict]:
    if not isinstance(rows, list) or not rows:
        raise EnrichmentError("El extracto debe ser una lista no vacía.")
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise EnrichmentError("Cada atributo debe ser un objeto.")
        rule = CONTRACT.get(row.get("dimension"))
        if rule is None:
            raise EnrichmentError("Dimensión fuera del contrato.")
        try:
            datetime.date.fromisoformat(row["retrieved"])
            value = float(row["value"])
        except (KeyError, TypeError, ValueError) as error:
            raise EnrichmentError("Atributo sin fecha o valor válido.") from error
        parsed = urlparse(row.get("url", ""))
        low, high = rule["range"]
        key = (row.get("code"), row["dimension"])
        if (
            parsed.scheme != "https"
            or parsed.hostname not in rule["hosts"]
            or row.get("unit") != rule["unit"]
            or not low <= value <= high
            or not row.get("period")
            or len(row["period"]) > 35
            or not row.get("title")
            or len(row["title"]) > 180
            or not row.get("method")
            or len(row.get("sha256", "")) != 64
            or key in seen
        ):
            raise EnrichmentError(f"Atributo fuera del contrato o duplicado: {key}")
        seen.add(key)
        extract = row.get("extract_file")
        if extract:
            path = (_data_dir() / extract).resolve()
            if path.parent != _data_dir().resolve() or not path.is_file():
                raise EnrichmentError("Extracto referido inexistente.")
            digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            if digest != row["sha256"]:
                raise EnrichmentError("El hash del extracto no coincide con el declarado.")
        if not Offer.objects.filter(
            code=row["code"], cycle=2027, campus__name__in=CAMPUSES
        ).exists():
            raise EnrichmentError(f"Oferta fuera del catálogo UdeC 2027: {row['code']}")
    return rows


def coverage() -> list[dict]:
    report = []
    for campus in CAMPUSES:
        offers = Offer.objects.filter(cycle=2027, campus__name=campus, active=True)
        total = offers.count()
        entry = {"campus": campus, "ofertas": total}
        for dimension in CONTRACT:
            count = Datum.objects.filter(
                offer__in=offers, dimension=dimension, value__isnull=False
            ).count()
            entry[dimension] = {
                "con_dato": count,
                "porcentaje": round(100 * count / total, 1) if total else 0.0,
            }
        report.append(entry)
    return report


def apply_rows(rows: list[dict], input_sha256: str) -> DataBatch:
    validate_rows(rows)
    with transaction.atomic():
        previous = []
        for row in rows:
            offer = Offer.objects.get(code=row["code"], cycle=2027)
            old = Datum.objects.filter(offer=offer, dimension=row["dimension"]).first()
            previous.append(
                {
                    "code": row["code"],
                    "dimension": row["dimension"],
                    "previous": None
                    if old is None
                    else {
                        "value": None if old.value is None else str(old.value),
                        "unit": old.unit,
                        "period": old.period,
                        "source_id": old.source_id,
                    },
                }
            )
            source, _ = Source.objects.get_or_create(
                url=row["url"],
                sha256=row["sha256"],
                defaults={"title": row["title"], "retrieved": row["retrieved"]},
            )
            Datum.objects.update_or_create(
                offer=offer,
                dimension=row["dimension"],
                defaults={
                    "source": source,
                    "value": row["value"],
                    "unit": row["unit"],
                    "period": row["period"],
                },
            )
        return DataBatch.objects.create(
            kind="enriquecimiento", input_sha256=input_sha256, rows=len(rows), previous=previous
        )


def revert_batch(batch_id: int) -> DataBatch:
    """Restaura el estado anterior al lote. Solo el último lote vigente puede revertirse."""
    with transaction.atomic():
        batch = DataBatch.objects.select_for_update().get(pk=batch_id, reverted_at__isnull=True)
        newer = DataBatch.objects.filter(
            applied_at__gt=batch.applied_at, reverted_at__isnull=True
        ).exists()
        if newer:
            raise EnrichmentError("Revierte primero los lotes posteriores.")
        for entry in batch.previous:
            offer = Offer.objects.get(code=entry["code"], cycle=2027)
            if entry["previous"] is None:
                Datum.objects.filter(offer=offer, dimension=entry["dimension"]).delete()
            else:
                Datum.objects.filter(offer=offer, dimension=entry["dimension"]).update(
                    value=entry["previous"]["value"],
                    unit=entry["previous"]["unit"],
                    period=entry["previous"]["period"],
                    source_id=entry["previous"]["source_id"],
                )
        batch.reverted_at = timezone.now()
        batch.save(update_fields=["reverted_at"])
        return batch


def load_file(name: str = "atributos_verificados.json") -> tuple[list[dict], str]:
    raw = (_data_dir() / name).read_bytes()
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()
