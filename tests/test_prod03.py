"""PROD-03: sugerencias de ocupaciones calculadas desde el RiasecResult persistido."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orienta.domain import encrypt_response
from orienta.models import CareerOccupationMapping, Career, InterestResponse, Process, RiasecResult
from orienta.occupation_import import import_mapping_proposals, import_occupation_snapshot
from orienta.occupations import record_mapping_review
from tests.test_data02 import build_snapshot

SUGGESTIONS = "/ocupaciones/sugerencias/"


class StudentSuggestionTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user("estudiante_prod03")
        self.process = Process.objects.create(owner=self.student)
        self.client.force_login(self.student)
        creator = User.objects.create_user("autor_prod03")
        reviewers = [User.objects.create_user(f"rev_prod03_{i}", is_staff=True) for i in (1, 2)]
        # Ocupación A correlaciona +1 con el perfil del estudiante; B correlaciona -1.
        payload, source = build_snapshot(
            [("A", ["F1"], [2, 4, 6, 8, 10, 12]), ("B", ["F2"], [12, 10, 8, 6, 4, 2])]
        )
        payload["activate"] = True
        import_occupation_snapshot(payload, source)
        proposals = []
        for code in ("A", "B"):
            Career.objects.create(name=f"Carrera {code}")
            proposals.append(
                {
                    "career": f"Carrera {code}",
                    "occupation_code": code,
                    "rationale": f"Justificación {code}.",
                    "evidence_url": "https://example.org/evidencia",
                    "evidence_title": f"Evidencia {code}",
                    "evidence_reference": "Sección 1",
                    "confidence": "high",
                }
            )
        import_mapping_proposals({"schema": 1, "mappings": proposals}, created_by=creator)
        for mapping in CareerOccupationMapping.objects.all():
            for reviewer in reviewers:
                record_mapping_review(mapping.pk, reviewer, "approve", "Revisión.")

    def _complete_profile(self, scores=(1, 3, 5, 7, 9, 11)):
        r, i, a, s, e, c = scores
        return RiasecResult.objects.create(
            process=self.process,
            instrument_version="ONET-MINI-IP-ES-V1",
            scoring_version="RIASEC-SUM-V1",
            idempotency_key=f"k-{self.process.pk}",
            score_r=r,
            score_i=i,
            score_a=a,
            score_s=s,
            score_e=e,
            score_c=c,
        )

    def test_incomplete_profile_shows_state_and_link_without_affinity(self):
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "Tu perfil aún no está completo")
        self.assertContains(response, reverse("interests"))
        self.assertNotContains(response, "Correlación de Pearson")

    def test_legacy_explora_profile_is_not_converted(self):
        InterestResponse.objects.create(
            process=self.process, item=1, encrypted_value=encrypt_response(self.process.pk, 1, 3)
        )
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "ORIENTA-EXPLORA-1")
        self.assertContains(response, "no es RIASEC y no se convierte")
        self.assertNotContains(response, "Correlación de Pearson")

    def test_complete_profile_uses_persisted_result_with_versions(self):
        self._complete_profile()
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "ONET-MINI-IP-ES-V1")
        self.assertContains(response, "RIASEC-SUM-V1")
        self.assertContains(response, "11 / 20")
        content = response.content.decode()
        self.assertIn("Carrera A", content)
        # Orden determinista por afinidad; la afinidad negativa se muestra, no se oculta.
        self.assertLess(content.index("Carrera A"), content.index("Carrera B"))
        self.assertContains(response, "1,00")
        self.assertContains(response, "-1,00")

    def test_flat_profile_has_no_affinity_and_offers_manual_navigation(self):
        self._complete_profile(scores=(7, 7, 7, 7, 7, 7))
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "Perfil plano")
        self.assertContains(response, "manualmente")
        self.assertNotContains(response, "Correlación de Pearson")

    def test_other_scoring_version_is_not_compared(self):
        result = self._complete_profile()
        result.scoring_version = "RIASEC-SUM-V0"
        result.save()
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "otra versión")
        self.assertNotContains(response, "Correlación de Pearson")

    def test_students_cannot_inject_a_manual_profile(self):
        self._complete_profile(scores=(7, 7, 7, 7, 7, 7))
        response = self.client.get(
            SUGGESTIONS, {"modo": "manual", "R": 1, "I": 2, "A": 3, "S": 4, "E": 5, "C": 6}
        )
        self.assertNotContains(response, "Modo de personal")
        self.assertContains(response, "Perfil plano")

    def test_profile_of_another_student_is_never_used(self):
        other = User.objects.create_user("otro_prod03")
        other_process = Process.objects.create(owner=other)
        RiasecResult.objects.create(
            process=other_process,
            instrument_version="ONET-MINI-IP-ES-V1",
            scoring_version="RIASEC-SUM-V1",
            idempotency_key="otro",
            score_r=1,
            score_i=3,
            score_a=5,
            score_s=7,
            score_e=9,
            score_c=11,
        )
        response = self.client.get(SUGGESTIONS)
        self.assertContains(response, "Tu perfil aún no está completo")

    def test_access_from_dashboard_and_interests(self):
        self._complete_profile()
        self.assertContains(self.client.get(reverse("dashboard")), SUGGESTIONS)
        self.assertContains(self.client.get(reverse("dashboard")), "informe.pdf")


class InstrumentLicenseAndIntegrityTests(TestCase):
    """SCI-04: hash único del instrumento y atribución CC BY-ND 4.0 visible."""

    def test_instrument_hash_is_unique_and_tolerates_crlf(self):
        import shutil
        import tempfile
        from pathlib import Path

        from orienta.riasec import EXPECTED_SHA256, load_official_items

        root = Path(__file__).resolve().parents[1]
        doc = (root / "docs/science/instrument.md").read_text(encoding="utf-8")
        manual = (root / "docs/science/technical-manual.md").read_text(encoding="utf-8")
        self.assertIn(EXPECTED_SHA256, doc)
        self.assertIn(EXPECTED_SHA256, manual)
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "data").mkdir()
            source = root / "data/instrumento_mini_ip_es_v1.json"
            target = Path(temp) / "data/instrumento_mini_ip_es_v1.json"
            shutil.copy(source, target)
            target.write_bytes(target.read_bytes().replace(b"\n", b"\r\n"))
            self.assertEqual(len(load_official_items(Path(temp))), 30)
            target.write_bytes(target.read_bytes().replace(b"Construir", b"Destruir"))
            with self.assertRaises(RuntimeError):
                load_official_items(Path(temp))

    def test_attribution_in_questionnaire_and_pdf(self):
        user = User.objects.create_user("atribucion_1")
        process = Process.objects.create(owner=user)
        self.client.force_login(user)
        page = self.client.get(reverse("interests"))
        self.assertContains(page, "USDOL/ETA")
        self.assertContains(page, "creativecommons.org/licenses/by-nd/4.0/")
        pdf = self.client.get(reverse("report_pdf", args=[process.pk])).content
        self.assertIn(b"USDOL/ETA", pdf)
        self.assertIn(b"CC BY-ND 4.0", pdf)
        self.assertIn(b"/WinAnsiEncoding", pdf)
