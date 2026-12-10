"""DATA-01: contrato, cobertura con denominador, idempotencia y rollback del enriquecimiento."""

import copy
import json
from pathlib import Path

from django.test import TestCase

from orienta.catalogue import import_catalogue
from orienta.enrichment import (
    EnrichmentError,
    apply_rows,
    coverage,
    load_file,
    revert_batch,
    validate_rows,
)
from orienta.models import DataBatch, Datum, Offer

ROOT = Path(__file__).resolve().parents[1]


class EnrichmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        import_catalogue(json.loads((ROOT / "data/catalogo_udec_2027.json").read_text("utf-8")))

    def setUp(self):
        self.rows, self.digest = load_file()

    def test_versioned_file_respects_contract_and_covers_every_offer_with_tuition(self):
        validate_rows(self.rows)
        tuition = [row for row in self.rows if row["dimension"] == "arancel"]
        self.assertEqual(len({row["code"] for row in tuition}), Offer.objects.count())
        for row in tuition:
            self.assertIn("2026", row["period"])
            self.assertEqual(row["unit"], "CLP/año")

    def test_dry_run_does_not_write(self):
        validate_rows(self.rows)
        self.assertFalse(Datum.objects.filter(value__isnull=False).exists())
        self.assertFalse(DataBatch.objects.exists())

    def test_apply_reports_real_denominator_and_missing_is_not_zero(self):
        apply_rows(self.rows, self.digest)
        report = {entry["campus"]: entry for entry in coverage()}
        total = sum(entry["ofertas"] for entry in report.values())
        self.assertEqual(total, 91)
        self.assertEqual(sum(e["arancel"]["con_dato"] for e in report.values()), 91)
        self.assertEqual(sum(e["duracion"]["con_dato"] for e in report.values()), 89)
        # Sin duración nominal única en la ficha: Traducción (varios totales según el
        # título) e Ingeniería Civil Primer Año Común (sin campo Duración). El faltante
        # queda explícito y nunca se convierte en cero (DATA-01, extracto 2026-12-10).
        for code in ("13058", "13068"):
            offer = Offer.objects.get(code=code)
            self.assertIsNone(Datum.objects.get(offer=offer, dimension="duracion").value)
        # Con etapas intermedias se registra el total hasta el título profesional:
        # Artes Visuales (Productor/a y Gestor/a Cultural, 10) y Astronomía (5 años).
        for code in ("13054", "13055"):
            offer = Offer.objects.get(code=code)
            self.assertEqual(int(Datum.objects.get(offer=offer, dimension="duracion").value), 10)

    def test_apply_is_idempotent(self):
        apply_rows(self.rows, self.digest)
        snapshot = list(Datum.objects.order_by("pk").values("offer_id", "dimension", "value"))
        apply_rows(self.rows, self.digest)
        self.assertEqual(
            snapshot, list(Datum.objects.order_by("pk").values("offer_id", "dimension", "value"))
        )

    def test_invalid_row_rejects_the_whole_batch(self):
        bad = copy.deepcopy(self.rows)
        bad[-1]["value"] = 0  # arancel fuera de rango
        with self.assertRaises(EnrichmentError):
            apply_rows(bad, self.digest)
        self.assertFalse(Datum.objects.filter(value__isnull=False).exists())
        for mutate in (
            lambda r: r.update(url="http://documentos.udec.cl/x.pdf"),
            lambda r: r.update(url="https://example.org/x.pdf"),
            lambda r: r.update(unit="UF"),
            lambda r: r.update(period=""),
            lambda r: r.update(period="x" * 36),  # Datum.period es varchar(35) en PostgreSQL
            lambda r: r.update(sha256="0" * 64),
        ):
            rows = copy.deepcopy(self.rows)
            mutate(rows[-1])
            with self.assertRaises(EnrichmentError):
                validate_rows(rows)

    def test_rollback_restores_previous_values_and_absences(self):
        first = apply_rows(self.rows, self.digest)
        changed = copy.deepcopy(self.rows)
        for row in changed:
            if row["dimension"] == "arancel":
                row["value"] = row["value"] + 1000
        second = apply_rows(changed, "x" * 64)
        offer = Offer.objects.get(code="13073")
        tuition = Datum.objects.get(offer=offer, dimension="arancel")
        self.assertEqual(int(tuition.value), 7422393 + 1000)
        with self.assertRaises(EnrichmentError):
            revert_batch(first.pk)  # hay un lote posterior vigente
        revert_batch(second.pk)
        tuition.refresh_from_db()
        self.assertEqual(int(tuition.value), 7422393)
        revert_batch(first.pk)
        self.assertFalse(Datum.objects.filter(value__isnull=False).exists())
        with self.assertRaises(DataBatch.DoesNotExist):
            revert_batch(first.pk)

    def test_comparison_uses_tuition_with_its_period(self):
        from orienta.domain import compare

        apply_rows(self.rows, self.digest)
        a = Offer.objects.get(code="13073")
        b = Offer.objects.get(code="13086")
        rows = {row["label"]: row for row in compare(a, b, {})}
        self.assertIn("Diferencia factual", rows["Arancel anual"]["reason"])
        self.assertIn("Falta información", rows["Empleabilidad histórica"]["reason"])
