"""Contratos observables de la PoC. No son una certificación del MVP."""
import json
from pathlib import Path
import secrets
import uuid
from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.test import Client, TestCase
from django.utils import timezone
from .domain import decrypt_payload, encrypt_payload, initial_state
from .models import Offer, Process


class TechnicalContracts(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = secrets.token_urlsafe(24)
        cls.user_a = User.objects.create_user(username="fixture-a", password=cls.password)
        cls.user_b = User.objects.create_user(username="fixture-b", password=cls.password)
        for owner in [cls.user_a, cls.user_b]:
            pid = uuid.uuid4()
            Process.objects.create(id=pid, owner=owner, encrypted_payload=encrypt_payload(pid, initial_state()))
        for row in json.loads((Path(settings.BASE_DIR) / "fixture.json").read_text()):
            Offer.objects.create(**row)

    def setUp(self):
        self.process = Process.objects.get(owner=self.user_a)
        self.url = f"/process/{self.process.id}/"
        self.data = {"q1": "2", "q2": "4", "q3": "5", "priority": "duracion", "offer_a": "DEMO-A", "offer_b": "DEMO-B"}
        self.client.force_login(self.user_a)

    def test_01_save_logout_login_and_recover(self):
        self.assertEqual(self.client.post(self.url, self.data).status_code, 302)
        self.client.post("/logout/")
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.post("/", {"mode": "login", "alias": "fixture-a", "password": self.password}).status_code, 302)
        response = self.client.get(self.url)
        self.assertContains(response, "Diferencia factual: 2 semestres")
        self.process.refresh_from_db()
        state = decrypt_payload(self.process)
        self.assertEqual(state["responses"], {"q1": 2, "q2": 4, "q3": 5})
        self.assertEqual(state["pair"], ["DEMO-A", "DEMO-B"])
        self.assertEqual(state["priority"], "duracion")
        self.assertEqual(state["instrument_version"], "SINTETICO-TECNICO-1")

    def test_02_invalid_or_incomplete_responses_do_not_overwrite(self):
        original = bytes(self.process.encrypted_payload)
        for value in ["", "0", "6", "no-numero"]:
            with self.subTest(q1=value):
                self.assertEqual(self.client.post(self.url, {**self.data, "q1": value}).status_code, 400)
                self.process.refresh_from_db()
                self.assertEqual(bytes(self.process.encrypted_payload), original)

    def test_03_requires_exactly_two_distinct_existing_offers(self):
        for b in ["", "DEMO-A", "NO-EXISTE"]:
            with self.subTest(offer_b=b):
                self.assertEqual(self.client.post(self.url, {**self.data, "offer_b": b}).status_code, 400)
                self.process.refresh_from_db()
                self.assertEqual(decrypt_payload(self.process)["pair"], [])

    def test_04_missing_data_are_explicit_with_source_and_cycle(self):
        self.client.post(self.url, self.data)
        r = self.client.get(self.url)
        for text in ["No disponible", "no se reemplaza por cero", "https://example.invalid/orienta-e2/fixture-a", "2027", "26/10/2026"]:
            self.assertContains(r, text)
        self.assertNotContains(r, "Diferencia factual: 80 %")
        self.assertContains(r, "La elección sigue siendo del estudiante")

    def test_05_incompatible_units_do_not_generate_difference(self):
        offer = Offer.objects.get(pk="DEMO-B")
        offer.attributes["arancel"] = {"value": 3500000, "unit": "USD", "period": "anual"}
        offer.save()
        self.client.post(self.url, self.data)
        r = self.client.get(self.url)
        self.assertContains(r, "Datos no homologables")
        self.assertNotContains(r, "Diferencia factual: 500000 CLP")

    def test_06_anonymous_user_cannot_read_or_write_process(self):
        anon = Client()
        self.assertEqual(anon.get(self.url).status_code, 401)
        self.assertEqual(anon.post(self.url, self.data).status_code, 401)

    def test_07_other_owner_cannot_read_or_modify_process(self):
        self.client.post(self.url, self.data)
        before = bytes(Process.objects.get(pk=self.process.pk).encrypted_payload)
        b = Client()
        b.force_login(self.user_b)
        for method in [b.get, b.post]:
            r = method(self.url, self.data if method == b.post else {})
            self.assertEqual(r.status_code, 404)
            self.assertNotContains(r, "Oferta ficticia", status_code=404)
        self.assertEqual(bytes(Process.objects.get(pk=self.process.pk).encrypted_payload), before)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_08_expired_session_is_rejected(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
        key = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        Session.objects.filter(session_key=key).update(expire_date=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_09_modified_session_cookie_does_not_restore_access(self):
        key = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.client.cookies[settings.SESSION_COOKIE_NAME] = ("a" if key[0] != "a" else "b") + key[1:]
        self.assertEqual(self.client.get(self.url).status_code, 401)

    def test_10_csrf_required_for_authenticated_write(self):
        checked = Client(enforce_csrf_checks=True)
        checked.force_login(self.user_a)
        self.assertEqual(checked.get(self.url).status_code, 200)
        self.assertEqual(checked.post(self.url, self.data).status_code, 403)
        token = checked.cookies[settings.CSRF_COOKIE_NAME].value
        self.assertEqual(checked.post(self.url, self.data, HTTP_X_CSRFTOKEN=token).status_code, 302)

    def test_11_wrong_password_cannot_recover_process(self):
        anon = Client()
        r = anon.post("/", {"mode": "login", "alias": "fixture-a", "password": secrets.token_urlsafe(24)})
        self.assertContains(r, "Credenciales no válidas")
        self.assertEqual(anon.get(self.url).status_code, 401)

    def test_12_modified_ciphertext_fails_closed(self):
        self.client.post(self.url, self.data)
        self.process.refresh_from_db()
        value = bytearray(self.process.encrypted_payload)
        value[-1] ^= 1
        Process.objects.filter(pk=self.process.pk).update(encrypted_payload=bytes(value))
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 503)
        self.assertNotContains(r, "Oferta ficticia", status_code=503)

    def test_13_payload_encrypted_and_bound_to_process(self):
        self.client.post(self.url, self.data)
        self.process.refresh_from_db()
        first = bytes(self.process.encrypted_payload)
        self.assertNotIn(b'SINTETICO-TECNICO-1', first)
        self.assertNotIn(b'DEMO-A', first)
        self.client.post(self.url, self.data)
        self.process.refresh_from_db()
        self.assertNotEqual(first, bytes(self.process.encrypted_payload))
        other = Process.objects.get(owner=self.user_b)
        Process.objects.filter(pk=other.pk).update(encrypted_payload=self.process.encrypted_payload)
        b = Client()
        b.force_login(self.user_b)
        self.assertEqual(b.get(f"/process/{other.pk}/").status_code, 503)

    def test_14_new_synthetic_account_has_an_isolated_process(self):
        anon = Client()
        self.assertEqual(anon.post("/", {"mode": "create", "alias": "fixture-c", "password": secrets.token_urlsafe(24)}).status_code, 302)
        own = Process.objects.get(owner__username="fixture-c")
        self.assertEqual(anon.get(f"/process/{own.pk}/").status_code, 200)
        self.assertEqual(anon.get(self.url).status_code, 404)

    def test_15_escaped_alias_input_does_not_create_an_account(self):
        anon = Client()
        r = anon.post("/", {"mode": "create", "alias": "<script>alert(1)</script>", "password": secrets.token_urlsafe(24)})
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "<script>alert(1)</script>")
        self.assertEqual(User.objects.count(), 2)
