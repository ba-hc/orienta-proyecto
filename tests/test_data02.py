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
        self.reviewer_a = User.objects.create_user("mapping_reviewer_a", is_staff=True)
        self.reviewer_b = User.objects.create_user("mapping_reviewer_b", is_staff=True)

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
            "occupations": [{**payload["occupations"][0], "title": "Nombre alterado"}],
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
        # ENG-02: el personal con privilegios necesita el segundo factor verificado.
        self.assertEqual(self.client.get("/ocupaciones/revisiones/").status_code, 302)
        session = self.client.session
        session["orienta_mfa_ok"] = True
        session.save()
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


def build_snapshot(occupations, version="fixture-multi", source_bytes=b"onet multi fixture"):
    """Snapshot sintético: occupations = [(código, [familias], [R, I, A, S, E, C])]."""
    family_codes = sorted({family for _, families, _ in occupations for family in families})
    return {
        "schema": 1,
        "release": {
            "provider": "O*NET",
            "version": version,
            "source_url": "https://www.onetcenter.org/db_releases.html",
            "license_name": "Licencia sintética de prueba",
            "license_url": "https://www.onetcenter.org/license.html",
            "retrieved_on": "2026-12-01",
            "sha256": hashlib.sha256(source_bytes).hexdigest(),
        },
        "families": [{"code": code, "title": f"Familia {code}"} for code in family_codes],
        "occupations": [
            {"code": code, "title": f"Ocupación {code}", "description": ""}
            for code, _, _ in occupations
        ],
        "memberships": [
            {"occupation_code": code, "family_code": family}
            for code, families, _ in occupations
            for family in families
        ],
        "profiles": [
            {
                "occupation_code": code,
                "dimension": dimension,
                "value": value,
                "source_url": "https://www.onetcenter.org/data.html",
                "source_reference": f"Fixture {code} {dimension}",
            }
            for code, _, profile in occupations
            for dimension, value in zip("RIASEC", profile)
        ],
    }, source_bytes


class Data02SuggestionTests(TestCase):
    PROFILE = dict(zip("RIASEC", [1, 2, 3, 4, 5, 6]))

    def setUp(self):
        self.creator = User.objects.create_user("sug_creator")
        self.reviewer_a = User.objects.create_user("sug_reviewer_a", is_staff=True)
        self.reviewer_b = User.objects.create_user("sug_reviewer_b", is_staff=True)

    def load(self, occupations, confidences=None, approve=True):
        payload, source_bytes = build_snapshot(occupations)
        payload["activate"] = True
        import_occupation_snapshot(payload, source_bytes)
        proposals = []
        for code, _, _ in occupations:
            career = Career.objects.create(name=f"Carrera {code}")
            proposals.append(
                {
                    "career": career.name,
                    "occupation_code": code,
                    "rationale": f"Justificación sintética {code}.",
                    "evidence_url": "https://example.org/evidencia",
                    "evidence_title": f"Evidencia {code}",
                    "evidence_reference": "Sección 1",
                    "confidence": (confidences or {}).get(code, "high"),
                }
            )
        import_mapping_proposals({"schema": 1, "mappings": proposals}, created_by=self.creator)
        if approve:
            for mapping in CareerOccupationMapping.objects.all():
                record_mapping_review(mapping.pk, self.reviewer_a, "approve", "Revisión A.")
                record_mapping_review(mapping.pk, self.reviewer_b, "approve", "Revisión B.")

    def test_family_diversity_prefers_distinct_families_before_filling(self):
        self.load(
            [
                ("A", ["F1"], [1, 2, 3, 4, 5, 6]),
                ("B", ["F1"], [2, 3, 4, 5, 6, 8]),
                ("C", ["F2"], [1, 2, 3, 4, 6, 5]),
            ]
        )
        codes = [
            item["occupation"].code
            for item in build_suggestions(self.PROFILE, limit=2)["suggestions"]
        ]
        self.assertEqual(codes, ["A", "C"])
        # Con más cupos, la opción repetida de familia se completa al final.
        codes = [
            item["occupation"].code
            for item in build_suggestions(self.PROFILE, limit=3)["suggestions"]
        ]
        self.assertEqual(codes, ["A", "C", "B"])

    def test_ties_are_reported_and_order_is_deterministic(self):
        self.load(
            [
                ("T2", ["F4"], [2, 4, 6, 8, 10, 12]),
                ("T1", ["F3"], [2, 4, 6, 8, 10, 12]),
                ("L", ["F5"], [1, 2, 3, 4, 6, 5]),
            ]
        )
        first = build_suggestions(self.PROFILE)
        second = build_suggestions(self.PROFILE)
        order = [item["occupation"].code for item in first["suggestions"]]
        self.assertEqual(order, ["T1", "T2", "L"])
        self.assertEqual(order, [item["occupation"].code for item in second["suggestions"]])
        self.assertTrue(first["has_ties"])
        self.assertEqual([item["tied"] for item in first["suggestions"]], [True, True, False])

    def test_no_ties_flag_when_scores_differ(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6]), ("C", ["F2"], [1, 2, 3, 4, 6, 5])])
        self.assertFalse(build_suggestions(self.PROFILE)["has_ties"])

    def test_every_suggestion_is_traceable(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        item = build_suggestions(self.PROFILE)["suggestions"][0]
        mapping = item["mapping"]
        self.assertEqual(mapping.status, "approved")
        self.assertTrue(mapping.evidence_url.startswith("https://"))
        self.assertTrue(mapping.rationale and mapping.evidence_reference)
        self.assertEqual(mapping.reviews.count(), 2)
        self.assertTrue(item["occupation"].release.sha256)

    def test_flat_or_incomplete_profile_gives_reason_not_ranking(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        flat = build_suggestions(dict.fromkeys("RIASEC", 3))
        self.assertEqual(flat["suggestions"], [])
        self.assertIn("plano", flat["reason"])
        partial = build_suggestions({"R": 1, "I": 2})
        self.assertEqual(partial["suggestions"], [])
        self.assertIsNotNone(partial["reason"])

    def test_occupation_without_complete_profile_is_never_suggested(self):
        payload, source_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        payload["profiles"] = payload["profiles"][:5]
        payload["activate"] = True
        import_occupation_snapshot(payload, source_bytes)
        import_mapping_proposals(
            {
                "schema": 1,
                "mappings": [
                    {
                        "career": Career.objects.create(name="Carrera A").name,
                        "occupation_code": "A",
                        "rationale": "Justificación sintética.",
                        "evidence_url": "https://example.org/evidencia",
                        "evidence_title": "Evidencia",
                        "evidence_reference": "Sección 1",
                        "confidence": "high",
                    }
                ],
            },
            created_by=self.creator,
        )
        mapping = CareerOccupationMapping.objects.get()
        record_mapping_review(mapping.pk, self.reviewer_a, "approve", "A.")
        record_mapping_review(mapping.pk, self.reviewer_b, "approve", "B.")
        result = build_suggestions(self.PROFILE)
        self.assertEqual(result["suggestions"], [])
        self.assertIsNotNone(result["reason"])

    def test_limit_is_validated(self):
        for bad in (0, 51, True, "8", 2.5):
            with self.assertRaises(ValueError):
                build_suggestions(self.PROFILE, limit=bad)

    # ----- vista -----
    def params(self, **overrides):
        values = {key: str(value) for key, value in self.PROFILE.items()}
        values.update(overrides)
        values["modo"] = "manual"
        return values

    def test_suggestion_view_requires_login(self):
        response = self.client.get("/ocupaciones/sugerencias/", self.params())
        self.assertEqual(response.status_code, 302)

    def test_suggestion_view_form_without_params_has_no_results(self):
        self.client.force_login(self.reviewer_a)
        response = self.client.get("/ocupaciones/sugerencias/", {"modo": "manual"})
        self.assertContains(response, "Calcular afinidad")
        self.assertContains(response, "Modo de personal")
        self.assertNotContains(response, "Resultados")

    def test_suggestion_view_shows_traceable_results(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        self.client.force_login(self.reviewer_a)
        response = self.client.get("/ocupaciones/sugerencias/", self.params())
        self.assertContains(response, "Carrera A")
        self.assertContains(response, "Evidencia A")
        self.assertContains(response, "Justificación sintética A.")
        self.assertContains(response, "1,00")

    def test_suggestion_view_accepts_comma_decimals(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        self.client.force_login(self.reviewer_a)
        response = self.client.get("/ocupaciones/sugerencias/", self.params(R="1,0"))
        self.assertContains(response, "Carrera A")

    def test_suggestion_view_reports_ties(self):
        self.load([("T1", ["F3"], [2, 4, 6, 8, 10, 12]), ("T2", ["F4"], [2, 4, 6, 8, 10, 12])])
        self.client.force_login(self.reviewer_a)
        response = self.client.get("/ocupaciones/sugerencias/", self.params())
        self.assertContains(response, "misma afinidad")
        self.assertContains(response, "(empate)")

    def test_suggestion_view_flat_profile_offers_manual_navigation(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        self.client.force_login(self.reviewer_a)
        response = self.client.get(
            "/ocupaciones/sugerencias/", self.params(R=3, I=3, A=3, S=3, E=3, C=3)
        )
        self.assertContains(response, "Perfil plano")
        self.assertContains(response, "manualmente")
        self.assertNotContains(response, "Carrera A")

    def test_suggestion_view_rejects_non_numeric_input(self):
        self.client.force_login(self.reviewer_a)
        for bad in ("abc", "", "nan", "inf"):
            response = self.client.get("/ocupaciones/sugerencias/", self.params(R=bad))
            self.assertNotContains(response, "Resultados")
            self.assertTrue(
                "valores numéricos" in response.content.decode()
                or "no finitos" in response.content.decode(),
                bad,
            )

    def test_suggestion_view_hides_pending_and_medium_mappings(self):
        self.load([("A", ["F1"], [1, 2, 3, 4, 5, 6])], approve=False)
        self.client.force_login(self.reviewer_a)
        pending = self.client.get("/ocupaciones/sugerencias/", self.params())
        self.assertNotContains(pending, "Carrera A")
        self.assertContains(pending, "No hay sugerencias")

    def test_suggestions_do_not_read_questionnaire_or_priorities(self):
        import inspect

        from orienta import views

        source = inspect.getsource(views.occupation_suggestions)
        for forbidden in ("InterestResponse", "Priority", "summarize", "decrypt_response"):
            self.assertNotIn(forbidden, source)


class Data02CatalogPaginationTests(TestCase):
    def setUp(self):
        from orienta.models import OccupationDatasetRelease

        self.user = User.objects.create_user("catalog_user")
        self.release = OccupationDatasetRelease.objects.create(
            provider="O*NET",
            version="fixture-large",
            source_url="https://www.onetcenter.org/db_releases.html",
            license_name="Licencia sintética",
            license_url="https://www.onetcenter.org/license.html",
            retrieved_on="2026-12-01",
            sha256="a" * 64,
            normalized_sha256="b" * 64,
            is_current=True,
        )
        Occupation.objects.bulk_create(
            Occupation(release=self.release, code=f"X{i:03d}", title=f"Ocupación {i:03d}")
            for i in range(60)
        )
        self.client.force_login(self.user)

    def test_complete_catalog_is_reachable_through_pages(self):
        first = self.client.get("/ocupaciones/")
        second = self.client.get("/ocupaciones/?page=2")
        self.assertContains(first, "60 ocupaciones encontradas")
        self.assertContains(first, "Ocupación 000")
        self.assertNotContains(first, "Ocupación 059")
        self.assertContains(second, "Ocupación 059")
        self.assertNotContains(second, "Ocupación 000")
        self.assertContains(first, "Siguiente")
        self.assertContains(second, "Anterior")

    def test_invalid_page_numbers_do_not_fail(self):
        self.assertEqual(self.client.get("/ocupaciones/?page=abc").status_code, 200)
        last = self.client.get("/ocupaciones/?page=999")
        self.assertContains(last, "Ocupación 059")

    def test_search_filters_keep_working_with_pagination(self):
        response = self.client.get("/ocupaciones/?q=Ocupación 05")
        self.assertContains(response, "10 ocupaciones encontradas")


class Data02CommandTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user("cmd_creator")

    def write(self, directory, name, content, binary=False):
        import pathlib

        path = pathlib.Path(directory) / name
        if binary:
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return str(path)

    def run_command(self, *args):
        import io

        from django.core.management import call_command

        out = io.StringIO()
        call_command(*args, stdout=out)
        return out.getvalue()

    def test_import_onet_snapshot_command_import_then_activate(self):
        import json
        import tempfile

        from orienta.models import OccupationDatasetRelease

        payload, source_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        with tempfile.TemporaryDirectory() as tmp:
            json_path = self.write(tmp, "snap.json", json.dumps(payload))
            source_path = self.write(tmp, "onet.zip", source_bytes, binary=True)
            message = self.run_command(
                "import_onet_snapshot", json_path, "--source-file", source_path
            )
            self.assertIn("importada, no activada", message)
            self.assertFalse(OccupationDatasetRelease.objects.get().is_current)
            message = self.run_command(
                "import_onet_snapshot", json_path, "--source-file", source_path, "--activate"
            )
            self.assertIn("vigente", message)
            self.assertTrue(OccupationDatasetRelease.objects.get().is_current)

    def test_import_onet_snapshot_command_errors(self):
        import json
        import tempfile

        from django.core.management.base import CommandError

        payload, source_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        with tempfile.TemporaryDirectory() as tmp:
            json_path = self.write(tmp, "snap.json", json.dumps(payload))
            bad_json = self.write(tmp, "bad.json", "{no es json")
            wrong_source = self.write(tmp, "otro.zip", b"contenido distinto", binary=True)
            good_source = self.write(tmp, "onet.zip", source_bytes, binary=True)
            with self.assertRaises(CommandError):
                self.run_command(
                    "import_onet_snapshot", tmp + "/no_existe.json", "--source-file", good_source
                )
            with self.assertRaises(CommandError):
                self.run_command("import_onet_snapshot", bad_json, "--source-file", good_source)
            with self.assertRaises(ValidationError):
                self.run_command("import_onet_snapshot", json_path, "--source-file", wrong_source)

    def test_import_mappings_command_creates_only_pending(self):
        import json
        import tempfile

        payload, source_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])])
        payload["activate"] = True
        import_occupation_snapshot(payload, source_bytes)
        career = Career.objects.create(name="Carrera comando")
        mappings = {
            "schema": 1,
            "mappings": [
                {
                    "career": career.name,
                    "occupation_code": "A",
                    "rationale": "Justificación sintética.",
                    "evidence_url": "https://example.org/evidencia",
                    "evidence_title": "Evidencia",
                    "evidence_reference": "Sección 1",
                    "confidence": "high",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(tmp, "mappings.json", json.dumps(mappings))
            message = self.run_command(
                "import_career_occupation_mappings", path, "--created-by", "cmd_creator"
            )
        self.assertIn("1 propuestas nuevas", message)
        mapping = CareerOccupationMapping.objects.get()
        self.assertEqual(mapping.status, "pending")
        self.assertEqual(mapping.created_by, self.creator)

    def test_import_mappings_command_errors(self):
        import tempfile

        from django.core.management.base import CommandError

        with tempfile.TemporaryDirectory() as tmp:
            bad = self.write(tmp, "bad.json", "{no es json")
            valid = self.write(tmp, "ok.json", "{}")
            with self.assertRaises(CommandError):
                self.run_command("import_career_occupation_mappings", bad)
            with self.assertRaises(CommandError):
                self.run_command(
                    "import_career_occupation_mappings", valid, "--created-by", "nadie"
                )
            with self.assertRaises(ValidationError):
                self.run_command("import_career_occupation_mappings", valid)


class Data02ImportValidationTests(TestCase):
    """Cada entrada inválida debe rechazarse sin dejar datos a medias."""

    def base(self):
        return build_snapshot(
            [("A", ["F1"], [1, 2, 3, 4, 5, 6]), ("B", ["F1", "F2"], [6, 5, 4, 3, 2, 1])]
        )

    def mutate(self, mutator):
        payload, source_bytes = self.base()
        mutator(payload)
        return payload, source_bytes

    def test_invalid_snapshots_are_rejected_and_leave_no_data(self):
        from orienta.models import OccupationDatasetRelease

        def release(key, value):
            return lambda p: p["release"].__setitem__(key, value)

        def drop_release_key(key):
            return lambda p: p["release"].pop(key)

        mutators = {
            "schema": lambda p: p.__setitem__("schema", 2),
            "sin release": lambda p: p.__setitem__("release", None),
            "sin licencia": drop_release_key("license_name"),
            "sin fecha": drop_release_key("retrieved_on"),
            "proveedor": release("provider", "Otro"),
            "version larga": release("version", "v" * 41),
            "fuente no oficial": release("source_url", "https://example.org/onet.zip"),
            "fuente http": release("source_url", "http://www.onetcenter.org/db.zip"),
            "licencia http": release("license_url", "http://www.onetcenter.org/license"),
            "fecha invalida": release("retrieved_on", "ayer"),
            "hash corto": release("sha256", "abc"),
            "hash distinto": release("sha256", "0" * 64),
            "metadato no texto": release("version", 5),
            "sin familias": lambda p: p.__setitem__("families", []),
            "sin ocupaciones": lambda p: p.__setitem__("occupations", []),
            "lista invalida": lambda p: p.__setitem__("memberships", {}),
            "familia duplicada": lambda p: p["families"].append(dict(p["families"][0])),
            "familia sin titulo": lambda p: p["families"][0].__setitem__("title", " "),
            "ocupacion duplicada": lambda p: p["occupations"].append(dict(p["occupations"][0])),
            "ocupacion sin codigo": lambda p: p["occupations"][0].__setitem__("code", ""),
            "membresia inexistente": lambda p: p["memberships"].append(
                {"occupation_code": "Z", "family_code": "F1"}
            ),
            "membresia duplicada": lambda p: p["memberships"].append(dict(p["memberships"][0])),
            "dimension duplicada": lambda p: p["profiles"].append(dict(p["profiles"][0])),
            "dimension invalida": lambda p: p["profiles"][0].__setitem__("dimension", "X"),
            "perfil sin fuente": lambda p: p["profiles"][0].__setitem__("source_url", ""),
            "perfil sin referencia": lambda p: p["profiles"][0].__setitem__(
                "source_reference", " "
            ),
            "valor booleano": lambda p: p["profiles"][0].__setitem__("value", True),
            "valor texto": lambda p: p["profiles"][0].__setitem__("value", "alto"),
            "valor infinito": lambda p: p["profiles"][0].__setitem__("value", float("inf")),
            "activate no booleano": lambda p: p.__setitem__("activate", "si"),
        }
        for name, mutator in mutators.items():
            with self.subTest(name):
                payload, source_bytes = self.mutate(mutator)
                with self.assertRaises((ValidationError, Occupation.DoesNotExist)):
                    import_occupation_snapshot(payload, source_bytes)
                self.assertEqual(OccupationDatasetRelease.objects.count(), 0)

    def test_source_bytes_must_be_non_empty_binary(self):
        payload, _ = self.base()
        for bad in (b"", "texto", None):
            with self.assertRaises(ValidationError):
                import_occupation_snapshot(payload, bad)

    def test_new_release_can_replace_current_one(self):
        from orienta.models import OccupationDatasetRelease

        first, first_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])], "v1", b"uno")
        second, second_bytes = build_snapshot([("A", ["F1"], [1, 2, 3, 4, 5, 6])], "v2", b"dos")
        first["activate"] = second["activate"] = True
        import_occupation_snapshot(first, first_bytes)
        import_occupation_snapshot(second, second_bytes)
        self.assertEqual(OccupationDatasetRelease.objects.get(is_current=True).version, "v2")
        self.assertEqual(OccupationDatasetRelease.objects.count(), 2)

    def test_invalid_mapping_proposals_are_rejected(self):
        payload, source_bytes = self.base()
        payload["activate"] = True
        import_occupation_snapshot(payload, source_bytes)
        career = Career.objects.create(name="Carrera válida")
        good = {
            "career": career.name,
            "occupation_code": "A",
            "rationale": "Justificación sintética.",
            "evidence_url": "https://example.org/evidencia",
            "evidence_title": "Evidencia",
            "evidence_reference": "Sección 1",
            "confidence": "high",
        }

        def with_(**changes):
            return {"schema": 1, "mappings": [{**good, **changes}]}

        bad_payloads = {
            "schema": {"schema": 9, "mappings": [good]},
            "sin filas": {"schema": 1, "mappings": []},
            "no es dict": [],
            "carrera inexistente": with_(career="No existe"),
            "ocupacion inexistente": with_(occupation_code="ZZZ"),
            "confianza invalida": with_(confidence="muy alta"),
            "evidencia http": with_(evidence_url="http://example.org/e"),
            "sin justificacion": with_(rationale=" "),
            "sin referencia": with_(evidence_reference=""),
            "oferta inexistente": with_(offer_codes=[{"code": "00000", "cycle": 2027}]),
        }
        for name, bad in bad_payloads.items():
            with self.subTest(name):
                with self.assertRaises(ValidationError):
                    import_mapping_proposals(bad)
                self.assertEqual(CareerOccupationMapping.objects.count(), 0)

    def test_mapping_import_requires_active_release(self):
        with self.assertRaises(ValidationError):
            import_mapping_proposals({"schema": 1, "mappings": [{}]})

    def test_mapping_import_is_idempotent(self):
        payload, source_bytes = self.base()
        payload["activate"] = True
        import_occupation_snapshot(payload, source_bytes)
        career = Career.objects.create(name="Carrera idempotente")
        proposals = {
            "schema": 1,
            "mappings": [
                {
                    "career": career.name,
                    "occupation_code": "A",
                    "rationale": "Justificación sintética.",
                    "evidence_url": "https://example.org/evidencia",
                    "evidence_title": "Evidencia",
                    "evidence_reference": "Sección 1",
                    "confidence": "low",
                }
            ],
        }
        self.assertEqual(import_mapping_proposals(proposals), 1)
        self.assertEqual(import_mapping_proposals(proposals), 0)
        self.assertEqual(CareerOccupationMapping.objects.count(), 1)
