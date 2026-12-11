"""ENG-02: pruebas negativas de privacidad, acceso, segundo factor, retención y supresión."""

import json
import logging
from io import StringIO
import tempfile
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.core import signing
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from orienta.domain import decrypt_riasec_response, encrypt_riasec_response
from orienta.models import (
    AuditEvent,
    ConsentRecord,
    DeletionTombstone,
    InterestResponse,
    Process,
    ThrottleBucket,
    TOTPDevice,
)
from orienta.security import (
    MFA_SESSION_KEY,
    PIISanitizingFilter,
    decrypt_secret,
    mfa_locked,
    pseudonym,
    register_mfa_failure,
    read_link,
    sign_link,
    totp_at,
    verify_totp,
)

PASSWORD = "Clave-privacidad-segura-88!"


def _create_payload(alias, **extra):
    data = {
        "alias": alias,
        "password": PASSWORD,
        "mode": "create",
        "age_band": "18+",
        "accept_privacy": "on",
    }
    data.update(extra)
    return data


class ConsentAndAgeTests(TestCase):
    def test_signup_requires_age_band_and_privacy_acceptance(self):
        for missing in ("age_band", "accept_privacy"):
            with self.subTest(missing=missing):
                data = _create_payload(f"sin_{missing[:6]}")
                data.pop(missing)
                response = self.client.post(reverse("account"), data)
                self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.exists())

    def test_under_14_cannot_self_register(self):
        response = self.client.post(reverse("account"), _create_payload("nino_123", age_band="<14"))
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "autorización de tu apoderado", status_code=400)
        self.assertFalse(User.objects.filter(username="nino_123").exists())

    def test_consent_is_versioned_with_age_band_only(self):
        self.client.post(reverse("account"), _create_payload("adolescente", age_band="14-17"))
        consent = ConsentRecord.objects.get(user__username="adolescente")
        self.assertEqual(consent.age_band, "14-17")
        self.assertEqual(consent.notice_version, "AVISO-2026-12-v1")
        self.assertEqual(consent.basis, "titular")

    def test_login_does_not_require_consent_fields(self):
        user = User.objects.create_user("retoma_1", password=PASSWORD)
        Process.objects.create(owner=user)
        response = self.client.post(
            reverse("account"), {"alias": "retoma_1", "password": PASSWORD, "mode": "login"}
        )
        self.assertEqual(response.status_code, 302)

    def test_public_privacy_and_terms_pages(self):
        privacy = self.client.get(reverse("privacy"))
        self.assertContains(privacy, "AVISO-2026-12-v1")
        self.assertContains(privacy, "borrador")
        self.assertContains(self.client.get(reverse("terms")), "No es un test psicológico validado")


class ThrottleTests(TestCase):
    def setUp(self):
        user = User.objects.create_user("victima_1", password=PASSWORD)
        Process.objects.create(owner=user)

    @override_settings(ORIENTA_THROTTLE={"window_seconds": 900, "per_alias": 3, "per_ip": 100})
    def test_alias_lockout_survives_new_sessions(self):
        for _ in range(3):
            self.client.cookies.clear()  # una sesión nueva por intento
            self.client.post(
                reverse("account"),
                {"alias": "victima_1", "password": "Incorrecta-123456!", "mode": "login"},
            )
        self.client.cookies.clear()
        blocked = self.client.post(
            reverse("account"), {"alias": "victima_1", "password": PASSWORD, "mode": "login"}
        )
        self.assertEqual(blocked.status_code, 429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_throttle_keys_are_pseudonymous(self):
        self.client.post(
            reverse("account"),
            {"alias": "victima_1", "password": "Incorrecta-123456!", "mode": "login"},
        )
        keys = list(ThrottleBucket.objects.values_list("key", flat=True))
        self.assertTrue(keys)
        for key in keys:
            self.assertNotIn("victima", key)
            self.assertNotIn("127.0.0.1", key)
            self.assertEqual(len(key), 64)

    @override_settings(ORIENTA_THROTTLE={"window_seconds": 900, "per_alias": 3, "per_ip": 100})
    def test_successful_login_clears_alias_counter(self):
        self.client.post(
            reverse("account"),
            {"alias": "victima_1", "password": "Incorrecta-123456!", "mode": "login"},
        )
        self.client.post(
            reverse("account"), {"alias": "victima_1", "password": PASSWORD, "mode": "login"}
        )
        alias_key = pseudonym("throttle-alias", "victima_1")
        self.assertFalse(ThrottleBucket.objects.filter(key=alias_key).exists())


class AccessAndExportTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("duena_1", password=PASSWORD)
        self.process = Process.objects.create(owner=self.owner)
        self.other = User.objects.create_user("ajeno_1", password=PASSWORD)
        self.other_process = Process.objects.create(owner=self.other)

    def test_anonymous_is_redirected_from_every_private_route(self):
        routes = [
            reverse("dashboard"),
            reverse("export_my_data"),
            reverse("saved"),
            reverse("comparison"),
            reverse("mfa_verify"),
            reverse("snapshot", args=[self.process.pk]),
            reverse("report_pdf", args=[self.process.pk]),
        ]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 302)
                self.assertIn("/acceso/", response["Location"])

    def test_cross_account_routes_return_404(self):
        self.client.force_login(self.owner)
        for name in ("snapshot", "report_pdf", "delete"):
            with self.subTest(route=name):
                response = self.client.get(reverse(name, args=[self.other_process.pk]))
                self.assertEqual(response.status_code, 404)

    def test_export_contains_only_own_decrypted_data(self):
        InterestResponse.objects.create(
            process=self.process,
            item=1,
            encrypted_value=encrypt_riasec_response(self.process.pk, 1, 3, "ONET-MINI-IP-ES-V1"),
        )
        self.process.instrument_version = "ONET-MINI-IP-ES-V1"
        self.process.save()
        ConsentRecord.objects.create(user=self.owner, notice_version="V", age_band="18+")
        self.client.force_login(self.owner)
        response = self.client.get(reverse("export_my_data"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response["Content-Disposition"])
        data = json.loads(response.content)
        self.assertEqual(data["cuenta"]["alias"], "duena_1")
        self.assertEqual(data["proceso"]["respuestas"], [{"item": 1, "valor": 3}])
        self.assertEqual(data["consentimientos"][0]["tramo_edad"], "18+")
        self.assertNotIn("ajeno_1", response.content.decode())
        self.assertNotIn(str(self.other_process.pk), response.content.decode())

    def test_security_headers_on_every_response(self):
        response = self.client.get(reverse("account"))
        self.assertIn("default-src 'none'", response["Content-Security-Policy"])
        self.assertIn("camera=()", response["Permissions-Policy"])
        self.assertEqual(response["Cross-Origin-Opener-Policy"], "same-origin")
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["Cache-Control"], "no-store")


class MFATests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("revisora_1", password=PASSWORD, is_staff=True)
        self.client.force_login(self.staff)

    def _enroll(self):
        self.client.get(reverse("mfa_setup"))
        device = TOTPDevice.objects.get(user=self.staff)
        return device, decrypt_secret(self.staff.pk, device.encrypted_secret)

    def test_rfc6238_reference_vector(self):
        import base64

        secret = base64.b32encode(b"12345678901234567890").decode()
        self.assertEqual(totp_at(secret, 59 // 30), "287082")
        self.assertEqual(totp_at(secret, 1111111109 // 30), "081804")

    def test_staff_views_require_second_factor(self):
        response = self.client.get(reverse("mapping_review_queue"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("mfa_verify"), response["Location"])
        # Sin dispositivo confirmado, verificar redirige a configurar.
        self.assertIn(reverse("mfa_setup"), self.client.get(reverse("mfa_verify"))["Location"])

    def test_secret_is_stored_encrypted(self):
        device, secret = self._enroll()
        self.assertNotIn(secret.encode(), bytes(device.encrypted_secret))

    def test_enrollment_and_verification_unlock_staff_views(self):
        device, secret = self._enroll()
        bad = self.client.post(reverse("mfa_setup"), {"code": "000000"})
        self.assertEqual(bad.status_code, 400)
        counter = int(timezone.now().timestamp() // 30)
        ok = self.client.post(reverse("mfa_setup"), {"code": totp_at(secret, counter)})
        self.assertEqual(ok.status_code, 302)
        self.assertTrue(self.client.session[MFA_SESSION_KEY])
        self.assertEqual(self.client.get(reverse("mapping_review_queue")).status_code, 200)

    def test_codes_cannot_be_replayed(self):
        _device, secret = self._enroll()
        counter = int(timezone.now().timestamp() // 30)
        accepted = verify_totp(secret, totp_at(secret, counter))
        self.assertIsNotNone(accepted)
        self.assertIsNone(verify_totp(secret, totp_at(secret, counter), last_counter=accepted))
        self.assertIsNone(verify_totp(secret, "12345"))
        self.assertIsNone(verify_totp(secret, "abcdef"))

    def _confirm(self):
        device, secret = self._enroll()
        counter = int(timezone.now().timestamp() // 30)
        self.client.post(reverse("mfa_setup"), {"code": totp_at(secret, counter)})
        session = self.client.session
        session.pop(MFA_SESSION_KEY, None)
        session.save()
        return device, secret

    def test_mfa_verification_is_rate_limited(self):
        # 5 códigos erróneos en 15 min bloquean incluso el correcto (P(acierto) = 3/10^6 por intento).
        _device, secret = self._confirm()
        for _ in range(5):
            self.assertEqual(
                self.client.post(reverse("mfa_verify"), {"code": "000000"}).status_code, 400
            )
        counter = int(timezone.now().timestamp() // 30) + 1
        locked = self.client.post(reverse("mfa_verify"), {"code": totp_at(secret, counter)})
        self.assertEqual(locked.status_code, 429)
        self.assertNotIn(MFA_SESSION_KEY, self.client.session)
        self.assertTrue(AuditEvent.objects.filter(kind="mfa_locked").exists())

    def test_mfa_failures_reset_after_success_and_expire(self):
        _device, secret = self._confirm()
        for _ in range(4):
            self.client.post(reverse("mfa_verify"), {"code": "000000"})
        counter = int(timezone.now().timestamp() // 30) + 1
        ok = self.client.post(reverse("mfa_verify"), {"code": totp_at(secret, counter)})
        self.assertEqual(ok.status_code, 302)
        self.assertFalse(mfa_locked(self.staff.pk))
        # La ventana mensual cuenta aparte: 100 fallos en 30 días bloquean.
        for _ in range(100):
            register_mfa_failure(self.staff.pk)
        ThrottleBucket.objects.filter(key=pseudonym("mfa-15m", str(self.staff.pk))).delete()
        self.assertTrue(mfa_locked(self.staff.pk))

    def test_open_redirect_is_rejected_after_mfa(self):
        _device, secret = self._enroll()
        counter = int(timezone.now().timestamp() // 30)
        response = self.client.post(
            reverse("mfa_setup"),
            {"code": totp_at(secret, counter), "next": "https://evil.example/"},
        )
        self.assertEqual(response["Location"], reverse("dashboard"))

    def test_students_do_not_need_mfa(self):
        student = User.objects.create_user("estudiante_mfa", password=PASSWORD)
        Process.objects.create(owner=student)
        self.client.force_login(student)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)


class RetentionAndTombstoneTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / "supresiones.jsonl"
        self.override = override_settings(ORIENTA_TOMBSTONE_LOG=str(self.log))
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.tmp.cleanup()

    def _user(self, alias, days_inactive):
        user = User.objects.create_user(alias, password=PASSWORD)
        Process.objects.create(owner=user)
        User.objects.filter(pk=user.pk).update(
            last_login=timezone.now() - timedelta(days=days_inactive)
        )
        return user

    @override_settings(ORIENTA_RETENTION_DAYS=30)
    def test_purge_is_dry_run_by_default_and_removes_only_inactive(self):
        stale = self._user("inactiva_1", 31)
        self._user("activa_1", 2)
        call_command("purgar_datos", stdout=StringIO())
        self.assertTrue(User.objects.filter(pk=stale.pk).exists())
        call_command("purgar_datos", "--aplicar", stdout=StringIO())
        self.assertFalse(User.objects.filter(username="inactiva_1").exists())
        self.assertTrue(User.objects.filter(username="activa_1").exists())
        self.assertEqual(DeletionTombstone.objects.count(), 1)
        self.assertTrue(AuditEvent.objects.filter(kind="retention_purge").exists())

    def test_deletion_writes_tombstone_without_identity(self):
        user = self._user("borrar_1", 0)
        self.client.force_login(user)
        process = Process.objects.get(owner=user)
        self.client.post(reverse("delete", args=[process.pk]), {"confirm": "ELIMINAR"})
        self.assertFalse(User.objects.filter(username="borrar_1").exists())
        line = json.loads(self.log.read_text().strip())
        self.assertNotIn("borrar_1", self.log.read_text())
        self.assertEqual(line["subject"], pseudonym("tombstone", f"user:{user.pk}"))

    def test_deletions_are_reapplied_after_restoring_an_old_backup(self):
        user = self._user("restaurada_1", 0)
        user_pk = user.pk
        self.client.force_login(user)
        process = Process.objects.get(owner=user)
        self.client.post(reverse("delete", args=[process.pk]), {"confirm": "ELIMINAR"})
        # Simula un respaldo anterior a la supresión: la cuenta y su proceso reaparecen y la
        # lápida de la base se pierde; queda solo el registro externo.
        DeletionTombstone.objects.all().delete()
        revived = User(pk=user_pk, username="restaurada_1")
        revived.set_password(PASSWORD)
        revived.save()
        Process.objects.create(owner_id=user_pk)
        call_command("reaplicar_supresiones", stdout=StringIO())
        self.assertTrue(User.objects.filter(pk=user_pk).exists())
        call_command("reaplicar_supresiones", "--aplicar", stdout=StringIO())
        self.assertFalse(User.objects.filter(pk=user_pk).exists())
        self.assertFalse(Process.objects.filter(owner_id=user_pk).exists())


class KeyRotationTests(TestCase):
    def test_rotation_reencrypts_with_new_key_and_old_key_can_be_retired(self):
        import base64
        import secrets

        from django.conf import settings

        old_key = settings.PAYLOAD_KEY
        user = User.objects.create_user("rotacion_1", password=PASSWORD)
        process = Process.objects.create(owner=user, instrument_version="ONET-MINI-IP-ES-V1")
        response = InterestResponse.objects.create(
            process=process,
            item=4,
            encrypted_value=encrypt_riasec_response(process.pk, 4, 2, "ONET-MINI-IP-ES-V1"),
        )
        new_key = secrets.token_bytes(32)
        self.assertTrue(base64.urlsafe_b64encode(new_key))
        with override_settings(PAYLOAD_KEY=new_key, PAYLOAD_KEYS_PREVIOUS=[old_key]):
            self.assertEqual(decrypt_riasec_response(response, "ONET-MINI-IP-ES-V1"), 2)
            call_command("rotar_clave_respuestas", stdout=StringIO())  # en seco: no cambia nada
            response.refresh_from_db()
            with override_settings(PAYLOAD_KEYS_PREVIOUS=[]):
                with self.assertRaises(Exception):
                    decrypt_riasec_response(response, "ONET-MINI-IP-ES-V1")
            call_command("rotar_clave_respuestas", "--aplicar", stdout=StringIO())
            response.refresh_from_db()
            with override_settings(PAYLOAD_KEYS_PREVIOUS=[]):
                self.assertEqual(decrypt_riasec_response(response, "ONET-MINI-IP-ES-V1"), 2)


class LogAndLinkTests(TestCase):
    def test_log_filter_removes_identifiers(self):
        record = logging.LogRecord(
            "orienta",
            logging.ERROR,
            __file__,
            1,
            "Fallo %s en /proceso/%s/informe.pdf?alias=ana para ana@colegio.cl RUT 12.345.678-9",
            ("x", "3f1c2a9e-1b2c-4d5e-8f90-123456789abc"),
            None,
        )
        record.request = object()
        PIISanitizingFilter().filter(record)
        message = record.getMessage()
        kept = logging.LogRecord(
            "orienta", logging.WARNING, __file__, 1, "http_error correlation=%s", ("a" * 32,), None
        )
        PIISanitizingFilter().filter(kept)
        self.assertIn("a" * 32, kept.getMessage())
        invite = logging.LogRecord(
            "django.request", logging.ERROR, __file__, 1, "Error: /invitacion/AbC_123-x/", (), None
        )
        PIISanitizingFilter().filter(invite)
        self.assertNotIn("AbC_123-x", invite.getMessage())
        for leaked in ("ana@colegio.cl", "12.345.678-9", "3f1c2a9e", "alias=ana"):
            self.assertNotIn(leaked, message)
        self.assertIsNone(record.request)

    def test_signed_links_reject_tampering_and_expiry(self):
        token = sign_link({"reporte": 7})
        self.assertEqual(read_link(token, max_age=60), {"reporte": 7})
        with self.assertRaises(signing.BadSignature):
            read_link(token + "x", max_age=60)
        with self.assertRaises(signing.SignatureExpired):
            read_link(token, max_age=-1)


class InstitutionLandingTests(TestCase):
    """BIZ-02: la página comercial es pública y no promete validaciones inexistentes."""

    def test_public_page_is_honest_about_validation_and_price(self):
        page = self.client.get(reverse("for_institutions"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "en validación")
        self.assertContains(page, "No es una oferta vinculante")
        self.assertContains(page, "Canal de contacto por definir")
        text = page.content.decode().lower()
        for claim in ("validado en chile", "garantiza", "mejor carrera", "recomendamos"):
            self.assertNotIn(claim, text)

    @override_settings(ORIENTA_CONTACT_EMAIL="contacto@orienta.example")
    def test_contact_email_is_configurable(self):
        self.assertContains(
            self.client.get(reverse("for_institutions")), "contacto@orienta.example"
        )
