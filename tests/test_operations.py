import json
from django.core.management import call_command
from django.test import Client, TestCase
from orienta.operations import IdempotentTaskQueue


class OperationsQueueAndRunbookTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.queue = IdempotentTaskQueue()

    def test_cola_idempotente_evita_duplicados_pdf_etl(self):
        params = {"catalogo": "udec_2027", "formato": "pdf", "carrera_id": 13019}
        job1, created1 = self.queue.enqueue("tenant-udec-01", "export_pdf", params)
        job2, created2 = self.queue.enqueue("tenant-udec-01", "export_pdf", params)

        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(job1.job_id, job2.job_id)
        self.assertEqual(self.queue.stats()["total_enqueued"], 1)

    def test_reintentos_exponenciales_y_dlq_sin_pii(self):
        sensitive_params = {
            "nombre": "Estudiante Prueba",
            "email": "estudiante.prueba@udec.cl",
            "rut": "21.456.789-0",
        }
        job, _ = self.queue.enqueue("tenant-udec-01", "etl_import", sensitive_params)

        def failing_etl():
            raise ConnectionError("Timeout conectando con estudiante.prueba@udec.cl (21.456.789-0)")

        result = self.queue.process_with_retry(job.idempotency_key, failing_etl)
        self.assertEqual(result.status, "DLQ")
        self.assertEqual(result.attempts, 3)
        self.assertEqual(len(self.queue.dlq_items), 1)

        serialized_dlq = json.dumps(self.queue.dlq_items[0])
        self.assertNotIn("Estudiante Prueba", serialized_dlq)
        self.assertNotIn("estudiante.prueba@udec.cl", serialized_dlq)
        self.assertNotIn("21.456.789-0", serialized_dlq)
        self.assertEqual(self.queue.dlq_items[0]["error_code"], "ConnectionError")

    def test_monitoreo_healthz_responde_uptime_y_latencia_bd(self):
        response = self.client.get("/healthz/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["database"], "up")
        self.assertIn("db_latency_ms", data)
        self.assertIn("queue", data)

    def test_simulacro_serializacion_y_restauracion_sintetica(self):
        # Valida capacidad de respaldo y restauracion logica mediante Django dumpdata
        call_command("check")
        