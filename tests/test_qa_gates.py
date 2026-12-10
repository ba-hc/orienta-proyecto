"""QA-01: regresiones de RF-08, RF-12a/b y RF-13 y fixture exacto del scoring RIASEC.

Reemplaza las pruebas iniciales de 3b7dff1, que calculaban un puntaje ponderado DEMRE
ajeno a Orienta y verificaban tuplas literales sin ejercer la aplicación.
"""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orienta.catalogue import import_catalogue
from orienta.models import Comparison, Offer, Priority, Process, RiasecResult, SavedOffer
from orienta.riasec import ITEM_DIMENSIONS
from tests.test_workflow import sample_catalogue


def _answers(values: dict[int, int], action="complete") -> dict:
    payload = {f"item_{item}": value for item, value in values.items()}
    payload["action"] = action
    return payload


class RegressionGateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        import_catalogue(sample_catalogue())
        cls.user = User.objects.create_user("qa_gates", password="Clave-de-prueba-95!")
        cls.process = Process.objects.create(owner=cls.user)

    def setUp(self):
        self.client.force_login(self.user)
        self.a, self.b = list(Offer.objects.order_by("code"))

    def test_RF08_invalid_submission_preserves_the_valid_pair(self):
        url = reverse("comparison")
        self.assertEqual(
            self.client.post(url, {"offer_a": self.a.pk, "offer_b": self.b.pk}).status_code, 302
        )
        for bad in (
            {"offer_a": self.a.pk, "offer_b": self.a.pk},
            {"offer_a": self.a.pk},
            {},
        ):
            with self.subTest(payload=bad):
                self.assertEqual(self.client.post(url, bad).status_code, 400)
                pair = Comparison.objects.get(process=self.process)
                self.assertEqual((pair.offer_a_id, pair.offer_b_id), (self.a.pk, self.b.pk))
        page = self.client.get(url)
        self.assertContains(page, "Tu comparación guardada")

    def test_RF12a_editing_a_priority_keeps_a_single_updated_level(self):
        url = reverse("priorities")
        self.client.post(url, {"duracion": 1, "arancel": 3})
        self.client.post(url, {"duracion": 2, "arancel": ""})
        levels = dict(
            Priority.objects.filter(process=self.process).values_list("dimension", "level")
        )
        self.assertEqual(levels, {"duracion": 2})
        self.assertEqual(
            Priority.objects.filter(process=self.process, dimension="duracion").count(), 1
        )

    def test_RF12b_comparison_highlight_follows_edited_priority_without_rebuilding_pair(self):
        Comparison.objects.create(process=self.process, offer_a=self.a, offer_b=self.b)
        self.client.post(reverse("priorities"), {"duracion": 3})
        self.assertContains(self.client.get(reverse("comparison")), "Prioridad alta")
        self.client.post(reverse("priorities"), {"duracion": 1})
        page = self.client.get(reverse("comparison"))
        self.assertContains(page, "Prioridad baja")
        self.assertNotContains(page, "Prioridad alta")
        self.assertEqual(Comparison.objects.filter(process=self.process).count(), 1)

    def test_RF13_dashboard_shows_persisted_progress(self):
        self.client.post(reverse("interests"), _answers({i: 2 for i in range(1, 31)}))
        self.client.post(reverse("priorities"), {"duracion": 3, "arancel": 2})
        SavedOffer.objects.create(process=self.process, offer=self.a)
        page = self.client.get(reverse("dashboard"))
        self.assertContains(page, "30 de 30 respuestas guardadas")
        self.assertContains(page, "2 dimensiones definidas")
        self.assertContains(page, "1 ofertas guardadas")

    def test_exact_scoring_fixture_and_recalculation_after_editing_answers(self):
        """Fixture exacto: cada dimensión suma sus 5 ítems (0..4), rango 0..20."""
        first = {
            item: {"R": 4, "I": 3, "A": 2, "S": 1, "E": 0, "C": 4}[dim]
            for item, dim in ITEM_DIMENSIONS.items()
        }
        self.client.post(reverse("interests"), _answers(first))
        result = RiasecResult.objects.get(process=self.process)
        self.assertEqual(result.as_dict(), {"R": 20, "I": 15, "A": 10, "S": 5, "E": 0, "C": 20})
        self.assertEqual(result.ties, [["R", "C"]])
        edited = dict(first)
        edited[next(i for i, d in ITEM_DIMENSIONS.items() if d == "E")] = 4
        self.client.post(reverse("interests"), _answers(edited))
        result = RiasecResult.objects.get(process=self.process)
        self.assertEqual(result.as_dict()["E"], 4)
        self.assertEqual(RiasecResult.objects.filter(process=self.process).count(), 1)

    def test_partial_save_after_completion_also_recalculates(self):
        values = {item: 2 for item in ITEM_DIMENSIONS}
        self.client.post(reverse("interests"), _answers(values))
        r_item = next(i for i, d in ITEM_DIMENSIONS.items() if d == "R")
        values[r_item] = 4
        self.client.post(reverse("interests"), _answers(values, action="save_partial"))
        self.assertEqual(RiasecResult.objects.get(process=self.process).as_dict()["R"], 12)


class CriticalBranchTests(TestCase):
    """Ramas negativas de módulos críticos (scoring, afinidad, invitaciones, contrato de datos)."""

    @classmethod
    def setUpTestData(cls):
        import_catalogue(sample_catalogue())

    def test_scoring_rejects_bad_versions_items_and_values(self):
        from orienta.riasec import (
            RiasecValidationError,
            pearson_affinity,
            score_mini_ip,
            validate_partial_answers,
        )

        full = {item: 2 for item in ITEM_DIMENSIONS}
        for kwargs in ({"instrument_version": "X"}, {"scoring_version": "Y"}):
            with self.assertRaises(RiasecValidationError):
                score_mini_ip(full, **kwargs)
        for bad in ([("1", 2)], [(31, 2)], [(1, 5)], [(1, True)]):
            with self.assertRaises(RiasecValidationError):
                validate_partial_answers(dict(bad))
        with self.assertRaises(RiasecValidationError):
            validate_partial_answers([1, 2])
        with self.assertRaises(RiasecValidationError):
            score_mini_ip({1: 2})  # incompleto
        profile = dict(zip("RIASEC", [1, 2, 3, 4, 5, 6]))
        self.assertIsNotNone(pearson_affinity(profile, profile)[0])
        for other in (
            None,
            {"R": 1},
            dict(profile, R=True),
            dict(profile, R="x"),
            dict(profile, R=float("inf")),
        ):
            self.assertIsNone(pearson_affinity(profile, other)[0])

    def test_invitation_issuing_validates_role_cohort_and_bounds(self):
        from orienta.institutions import issue_invitations
        from orienta.models import Cohort, Organization

        org = Organization.objects.create(name="Org", slug="org", seats=1)
        other = Organization.objects.create(name="Otra", slug="otra", seats=1)
        foreign = Cohort.objects.create(organization=other, name="X", year=2027)
        own = Cohort.objects.create(organization=org, name="Y", year=2027)
        for kwargs in (
            {"role": "rector"},
            {"role": "estudiante"},
            {"role": "estudiante", "cohort": foreign},
            {"role": "estudiante", "cohort": own, "count": 0},
            {"role": "estudiante", "cohort": own, "days": 90},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    issue_invitations(org, **kwargs)

    def test_inactive_organization_invitations_are_invalid(self):
        from orienta.institutions import (
            InvitationError,
            accept_invitation,
            find_invitation,
            issue_invitations,
        )
        from orienta.models import Organization

        org = Organization.objects.create(name="Org", slug="org2", seats=5)
        token = issue_invitations(org, "orientador")[0]
        org.active = False
        org.save()
        self.assertIsNone(find_invitation(token))
        with self.assertRaises(InvitationError):
            accept_invitation(token, User.objects.create_user("x_inactiva"))

    def test_enrichment_rejects_non_list_unknown_dimension_and_foreign_offer(self):
        from orienta.enrichment import EnrichmentError, validate_rows

        base = {
            "code": "99999",
            "url": "https://documentos.udec.cl/x.pdf",
            "dimension": "arancel",
            "value": 1_000_000,
            "unit": "CLP/año",
            "period": "2026",
            "retrieved": "2026-12-10",
            "title": "t",
            "method": "m",
            "sha256": "a" * 64,
        }
        for rows in (
            {},
            [],
            ["x"],
            [dict(base, dimension="becas")],
            [dict(base, retrieved="ayer")],
        ):
            with self.assertRaises(EnrichmentError):
                validate_rows(rows)
        with self.assertRaises(EnrichmentError):
            validate_rows([base])  # código fuera del catálogo
        with self.assertRaises(EnrichmentError):
            validate_rows([dict(base, extract_file="../manage.py")])

    def test_security_and_crypto_negative_branches(self):
        from types import SimpleNamespace

        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory, override_settings

        from orienta.domain import (
            compare,
            decrypt_response,
            decrypt_riasec_response,
            encrypt_response,
            encrypt_riasec_response,
        )
        from orienta.riasec import RiasecValidationError
        from orienta.security import client_ip, decrypt_secret, encrypt_secret, requires_mfa

        request = RequestFactory().get("/", REMOTE_ADDR="10.0.0.1", HTTP_X_FORWARDED_FOR="1.2.3.4")
        self.assertEqual(client_ip(request), "10.0.0.1")
        with override_settings(ORIENTA_TRUST_X_FORWARDED_FOR=True):
            self.assertEqual(client_ip(request), "1.2.3.4")
        self.assertFalse(requires_mfa(AnonymousUser()))
        self.assertTrue(requires_mfa(User(username="root", is_superuser=True)))
        blob = encrypt_secret(1, "SECRETO")
        with self.assertRaises(Exception):
            decrypt_secret(2, blob)  # AAD de otro usuario
        with self.assertRaises(RiasecValidationError):
            encrypt_riasec_response("p", 1, 7)
        # Valores cifrados válidos pero fuera de escala: falla cerrado.
        legacy = SimpleNamespace(
            process_id="p", item=1, encrypted_value=encrypt_response("p", 1, 9)
        )
        with self.assertRaises(ValueError):
            decrypt_response(legacy)
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from django.conf import settings

        nonce = b"\x00" * 12
        raw = AESGCM(settings.PAYLOAD_KEY).encrypt(nonce, b"9", b"p:1:ONET-MINI-IP-ES-V1")
        bad = SimpleNamespace(process_id="p", item=1, encrypted_value=nonce + raw)
        with self.assertRaises(RiasecValidationError):
            decrypt_riasec_response(bad)
        a, b = Offer.objects.order_by("code")[:2] if Offer.objects.exists() else (None, None)
        if a is not None:
            with self.assertRaises(ValueError):
                compare(a, a, {})
