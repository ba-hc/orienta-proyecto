"""Pruebas DATA-02 con fixtures sintéticas; no contienen mappings reales."""

import hashlib

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from orienta.models import (
    Campus,
    Career,
    CareerOccupationMapping,
    MappingOffer,
    Occupation,
    Offer,
    Source,
)
from orienta.occupation_import import import_mapping_proposals, import_occupation_snapshot
from orienta.occupations import (
    build_suggestions,
    pearson_affinity,
    record_mapping_review,
    regional_mapping_coverage,
)


class Data02Tests(TestCase):
    def setUp(self):
        self.source = Source.objects.create(
            url="https://admision.udec.cl/data02-fixture/",
            title="Fixture catálogo",
            retrieved="2026-12-01",
            sha256="1" * 64,
        )
        self.career = Career.objects.create(name="Carrera sintética")
        self.campus = Campus.objects.create(name="Campus sintético", region="Región de prueba")
        self.offer = Offer.objects.create(
            code="13999",
            career=self.career,
            campus=self.campus,
            cycle=2027,
            source=self.source,
            source_page=1,
        )
        self.creator = User.objects.create_user("mapping_creator")
        self.reviewer_a = User.objects.create_user(
            "mapping_reviewer_a", is_staff=True
        )
        self.reviewer_b = User.objects.create_user(
            "mapping_reviewer_b", is_staff=True
        )

    def snapshot(self, activate=True):
        source_bytes = b"onet archive fixture"
        profile = [1, 2, 3, 4, 5, 6]
        return {
            "schema": 1,
            "activate": activate,
            "release": {
                "provider": "O*NET",
                "version": "fixture-1",
                "source_url": "https://www.onetcenter.org/db_releases.html",
                "license_name": "Licencia sintética de prueba",
                "license_url": "https://www.onetcenter.org/license.html",
                "retrieved_on": "2026-12-01",
                "sha256": hashlib.sha256(source_bytes).hexdigest(),
            },
            "families": [{"code": "F1", "title": "Familia sintética"}],
            "occupations": [
                {
                    "code": "O1",
                    "title": "Ocupación sintética",
                    "description": "Descripción de fixture.",
                }
            ],
            "memberships": [{"occupation_code": "O1", "family_code": "F1"}],
            "profiles": [
                {
                    "occupation_code": "O1",
                    "dimension": dimension,
                    "value": value,
                    "source_url": "https://www.onetcenter.org/data.html",
                    "source_reference": f"Fixture {dimension}",
                }
                for dimension, value in zip("RIASEC", profile)
            ],
        }, source_bytes

    def create_mapping(self, confidence="high"):
        payload = {
            "schema": 1,
            "mappings": [
                {
                    "career": self.career.name,
                    "occupation_code": "O1",
                    "rationale": "Relación ilustrativa para probar la trazabilidad.",
                    "evidence_url": "https://example.org/evidence",
                    "evidence_title": "Evidencia sintética",
                    "evidence_reference": "Sección 1",
                    "confidence": confidence,
                    "offer_codes": [{"code": self.offer.code, "cycle": self.offer.cycle}],
                }
            ],
        }
        return import_mapping_proposals(payload, created_by=self.creator)

    def test_pearson_complete_profiles(self):
        profile = dict(zip("RIASEC", [1, 2, 3, 4, 5, 6]))
        score, reason = pearson_affinity(profile, profile)
        self.assertIsNone(reason)
        self.assertAlmostEqual(score, 1.0)

        reverse = dict(zip("RIASEC", [6, 5, 4, 3, 2, 1]))
        score, reason = pearson_affinity(profile, reverse)
        self.assertIsNone(reason)
        self.assertAlmostEqual(score, -1.0)

    def test_pearson_missing_flat_and_nonfinite_profiles_are_rejected(self):
        flat = dict.fromkeys("RIASEC", 2)
        incomplete = {"R": 1}
        nonfinite = dict(zip("RIASEC", [1, 2, 3, 4, 5, float("nan")]))
        boolean = dict(zip("RIASEC", [True, 2, 3, 4, 5, 6]))
        self.assertIsNotNone(pearson_affinity(flat, flat)[1])
        self.assertIsNotNone(pearson_affinity(incomplete, incomplete)[1])
        self.assertIsNotNone(pearson_affinity(nonfinite, nonfinite)[1])
        self.assertIsNotNone(pearson_affinity(boolean, boolean)[1])

    def test_snapshot_import_hash_and_idempotence(self):
        payload, source_bytes = self.snapshot()
        release = import_occupation_snapshot(payload, source_bytes)
        self.assertTrue(release.is_current)
        self.assertEqual(release.occupations.count(), 1)
        self.assertEqual(release.families.count(), 1)
        self.assertEqual(release.occupations.first().families.count(), 1)

        same_release = import_occupation_snapshot(payload, source_bytes)
        self.assertEqual(release.pk, same_release.pk)
        self.assertEqual(Occupation.objects.count(), 1)

        with self.assertRaises(ValidationError):
            import_occupation_snapshot(payload, b"tampered source")

    def test_normalized_snapshot_cannot_change_under_same_source_hash(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        changed = {
            **payload,
            "occupations": [
                {**payload["occupations"][0], "title": "Nombre alterado"}
            ],
        }
        with self.assertRaises(ValidationError):
            import_occupation_snapshot(changed, source_bytes)
        self.assertEqual(Occupation.objects.get(code="O1").title, "Ocupación sintética")

    def test_snapshot_is_not_activated_unless_explicit(self):
        payload, source_bytes = self.snapshot(activate=False)
        release = import_occupation_snapshot(payload, source_bytes)
        self.assertFalse(release.is_current)

    def test_manual_occupation_catalog_is_available_without_mappings(self):
        payload, source_bytes = self.snapshot()
        release = import_occupation_snapshot(payload, source_bytes)
        self.client.force_login(self.creator)

        catalog = self.client.get("/ocupaciones/")
        self.assertEqual(catalog.status_code, 200)
        self.assertContains(catalog, "Ocupación sintética")
        occupation = release.occupations.get(code="O1")
        detail = self.client.get(f"/ocupaciones/{occupation.pk}/")
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "No hay correspondencias aprobadas")

    def test_two_independent_approvals_publish_mapping(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.assertEqual(self.create_mapping(), 1)
        mapping = CareerOccupationMapping.objects.get()
        self.assertEqual(mapping.status, "pending")
        self.assertEqual(mapping.offer_links.count(), 1)

        with self.assertRaises(ValueError):
            record_mapping_review(mapping.pk, self.creator, "approve", "Autor no revisa.")

        record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Primera revisión.")
        mapping.refresh_from_db()
        self.assertEqual(mapping.status, "pending")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Segunda revisión.")
        mapping.refresh_from_db()
        self.assertEqual(mapping.status, "approved")
        self.assertEqual(mapping.reviews.count(), 2)

    def test_author_cannot_review_own_mapping_even_when_staff(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping()
        mapping = CareerOccupationMapping.objects.get()
        mapping.created_by = self.reviewer_a
        mapping.save(update_fields=["created_by"])
        with self.assertRaises(ValueError):
            record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Autorrevisión.")

    def test_rejection_prevents_publication(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping()
        mapping = CareerOccupationMapping.objects.get()
        record_mapping_review(mapping.pk, self.reviewer_a, "reject", "Evidencia insuficiente.")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Segunda revisión.")
        mapping.refresh_from_db()
        self.assertEqual(mapping.status, "rejected")

    def test_suggestions_require_approved_high_confidence_and_complete_profile(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping(confidence="medium")
        mapping = CareerOccupationMapping.objects.get()
        record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Revisión A.")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Revisión B.")
        profile = dict(zip("RIASEC", [1, 2, 3, 4, 5, 6]))
        result = build_suggestions(profile)
        self.assertEqual(result["suggestions"], [])
        self.assertIsNotNone(result["reason"])

    def test_high_confidence_approved_mapping_can_be_suggested(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping(confidence="high")
        mapping = CareerOccupationMapping.objects.get()
        record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Revisión A.")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Revisión B.")
        profile = dict(zip("RIASEC", [1, 2, 3, 4, 5, 6]))
        result = build_suggestions(profile)
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual(result["suggestions"][0]["career"], self.career)
        self.assertAlmostEqual(result["suggestions"][0]["score"], 1.0)

    def test_review_queue_is_staff_only_and_accepts_independent_reviewers(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping()
        mapping = CareerOccupationMapping.objects.get()

        self.client.force_login(self.creator)
        self.assertEqual(self.client.get("/ocupaciones/revisiones/").status_code, 403)
        self.assertEqual(
            self.client.post(
                f"/ocupaciones/revisiones/{mapping.pk}/",
                {"decision": "approve", "comment": "No autorizado."},
            ).status_code,
            403,
        )

        self.client.force_login(self.reviewer_a)
        self.assertEqual(self.client.get("/ocupaciones/revisiones/").status_code, 200)
        self.assertEqual(
            self.client.post(
                f"/ocupaciones/revisiones/{mapping.pk}/",
                {"decision": "approve", "comment": "Revisión independiente A."},
            ).status_code,
            302,
        )

    def test_regional_coverage_uses_offer_links_and_explicit_region(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping()
        mapping = CareerOccupationMapping.objects.get()
        record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Revisión A.")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Revisión B.")
        rows = regional_mapping_coverage()
        self.assertEqual(rows[0]["region"], "Región de prueba")
        self.assertEqual(rows[0]["total_offers"], 1)
        self.assertEqual(rows[0]["mapped_offers"], 1)
        self.assertEqual(rows[0]["coverage_percent"], 100.0)

    def test_unverified_campus_region_is_reported_as_unknown(self):
        self.campus.region = ""
        self.campus.save(update_fields=["region"])
        rows = regional_mapping_coverage()
        self.assertEqual(rows[0]["region"], "Sin región")
        self.assertEqual(rows[0]["total_offers"], 1)
        self.assertEqual(rows[0]["mapped_offers"], 0)

    def test_mapping_offer_cannot_link_another_career(self):
        payload, source_bytes = self.snapshot()
        import_occupation_snapshot(payload, source_bytes)
        self.create_mapping()
        other_career = Career.objects.create(name="Otra carrera")
        other_offer = Offer.objects.create(
            code="13998",
            career=other_career,
            campus=self.campus,
            cycle=2027,
            source=self.source,
            source_page=1,
        )
        mapping = CareerOccupationMapping.objects.get()
        with self.assertRaises(ValidationError):
            MappingOffer.objects.create(mapping=mapping, offer=other_offer)
