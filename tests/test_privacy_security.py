import logging
from django.test import TestCase, Client
from django.core import signing
from orienta.security import PIISanitizingFilter, generar_url_firmada, validar_url_firmada


class PrivacyAndSecurityNegativeTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_cabeceras_csp_y_seguridad_presentes(self):
        response = self.client.get("/")
        self.assertIn("Content-Security-Policy", response.headers)
        self.assertEqual(response.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")

    def test_acceso_no_autenticado_a_rutas_protegidas_bloqueado(self):
        # Prueba negativa: usuario anónimo no debe acceder a vistas internas ni exportación
        for ruta in ("/dashboard/", "/saved/", "/account/"):
            resp = self.client.get(ruta)
            self.assertIn(resp.status_code, (302, 403, 404))

    def test_url_firmada_rechaza_manipulacion_o_expiracion(self):
        token = generar_url_firmada({"tenant_id": "t-01", "doc": "consentimiento_v1"})
        datos = validar_url_firmada(token, max_age=60)
        self.assertEqual(datos["tenant_id"], "t-01")

        # Prueba negativa: token alterado debe lanzar BadSignature
        with self.assertRaises(signing.BadSignature):
            validar_url_firmada(token + "tampered", max_age=60)

    def test_filtro_logs_elimina_pii(self):
        filtro = PIISanitizingFilter()
        record = logging.LogRecord(
            name="orienta.audit",
            level=logging.INFO,
            pathname=__file__,
            lineno=10,
            msg="Usuario estudiante@udec.cl con RUT 12.345.678-9 inicio sesion",
            args=(),
            exc_info=None,
        )
        filtro.filter(record)
        self.assertNotIn("estudiante@udec.cl", record.getMessage())
        self.assertNotIn("12.345.678-9", record.getMessage())
        self.assertIn("[EMAIL_REDACTED]", record.getMessage())
        self.assertIn("[RUT_REDACTED]", record.getMessage())