"""ENG-03: cola durable idempotente, DLQ sin PII, sondas, métricas, alertas y respaldos."""

import json
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from orienta import jobs
from orienta.backups import (
    BackupError,
    decrypt,
    encrypt,
    merge_tombstones_from,
    prune,
    register_existing_backups,
)
from orienta.models import Job, Offer, WorkerHeartbeat


@jobs.handler("test_fail")
def _always_fails(payload):
    raise ConnectionError("Timeout con estudiante@colegio.cl RUT 12.345.678-9")


@jobs.handler("test_ok")
def _ok(payload):
    return {"echo": payload.get("n")}


@jobs.handler("test_permanent")
def _permanent(payload):
    raise jobs.PermanentJobError("no reintentar")


class QueueTests(TestCase):
    def test_enqueue_is_idempotent(self):
        first, created = jobs.enqueue("test_ok", {"n": 1})
        second, created_again = jobs.enqueue("test_ok", {"n": 1})
        self.assertTrue(created)
        self.assertFalse(created_again)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Job.objects.count(), 1)

    def test_payload_with_personal_data_or_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            jobs.enqueue("test_ok", {"email": "x@y.cl"})
        with self.assertRaises(ValueError):
            jobs.enqueue("no_existe", {})

    def test_success_records_result_and_heartbeat(self):
        jobs.enqueue("test_ok", {"n": 7})
        self.assertEqual(jobs.work(worker="w-test"), 1)
        job = Job.objects.get()
        self.assertEqual((job.status, job.result, job.attempts), ("done", {"echo": 7}, 1))
        self.assertTrue(WorkerHeartbeat.objects.filter(worker="w-test").exists())

    def test_retries_with_backoff_then_dead_letter_without_pii(self):
        job, _ = jobs.enqueue("test_fail", {"n": 2})
        for attempt in range(1, job.max_attempts + 1):
            Job.objects.filter(pk=job.pk).update(run_after=timezone.now())
            jobs.work(worker="w-test")
            job.refresh_from_db()
            self.assertEqual(job.attempts, attempt)
            if attempt < job.max_attempts:
                self.assertEqual(job.status, "pending")
                self.assertGreater(job.run_after, timezone.now())
        self.assertEqual(job.status, "dead")
        serialized = json.dumps(
            {"error": job.last_error, "result": job.result, "payload": job.payload}
        )
        self.assertEqual(job.last_error, "ConnectionError")
        self.assertNotIn("colegio.cl", serialized)
        self.assertNotIn("12.345.678-9", serialized)

    def test_backoff_delays_the_next_attempt(self):
        jobs.enqueue("test_fail", {"n": 3})
        jobs.work(worker="w-test")
        self.assertEqual(jobs.work(worker="w-test"), 0)  # aún no vence run_after

    def test_permanent_error_goes_straight_to_dlq_and_can_be_retried(self):
        job, _ = jobs.enqueue("test_permanent", {"n": 4})
        jobs.work(worker="w-test")
        job.refresh_from_db()
        self.assertEqual((job.status, job.attempts), ("dead", 1))
        jobs.retry_dead(job.pk)
        job.refresh_from_db()
        self.assertEqual((job.status, job.attempts), ("pending", 0))

    def test_job_left_running_by_dead_worker_is_reclaimed(self):
        job, _ = jobs.enqueue("test_ok", {"n": 5})
        Job.objects.filter(pk=job.pk).update(
            status="running", locked_by="muerto", locked_at=timezone.now() - timedelta(hours=1)
        )
        self.assertEqual(jobs.work(worker="w-nuevo"), 1)
        job.refresh_from_db()
        self.assertEqual(job.status, "done")

    def test_catalog_import_handler_and_path_confinement(self):
        jobs.enqueue("catalog_import", {"file": "../manage.py"})
        jobs.enqueue("catalog_import", {"file": "catalogo_udec_2027.json", "sha256": "0" * 64})
        jobs.work(worker="w-test")
        self.assertEqual(Job.objects.filter(status="dead").count(), 2)
        out = StringIO()
        call_command(
            "encolar", "catalog_import", "--archivo", "catalogo_udec_2027.json", stdout=out
        )
        call_command(
            "encolar", "catalog_import", "--archivo", "catalogo_udec_2027.json", stdout=out
        )
        self.assertIn("idempotente", out.getvalue())
        call_command("procesar_trabajos", "--una-vez", stdout=StringIO())
        done = Job.objects.get(status="done")
        self.assertEqual(done.result["offers"], 91)
        self.assertEqual(Offer.objects.count(), 91)


class ProbesAndMetricsTests(TestCase):
    def test_liveness_and_readiness(self):
        self.assertEqual(self.client.get(reverse("health")).status_code, 200)
        response = self.client.get(reverse("health_ready"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual((data["status"], data["database"]), ("ready", "up"))
        self.assertEqual(data["pending_migrations"], 0)
        self.assertIn("dead", data["queue"])

    def test_metrics_hidden_without_token(self):
        self.assertEqual(self.client.get(reverse("metrics")).status_code, 404)
        with override_settings(ORIENTA_METRICS_TOKEN="token-de-prueba"):
            self.assertEqual(
                self.client.get(reverse("metrics"), HTTP_AUTHORIZATION="Bearer otro").status_code,
                404,
            )
            ok = self.client.get(reverse("metrics"), HTTP_AUTHORIZATION="Bearer token-de-prueba")
        self.assertEqual(ok.status_code, 200)
        self.assertIn('orienta_jobs{status="dead"} 0', ok.content.decode())


class AlertTests(TestCase):
    def test_no_alerts_when_healthy(self):
        out = StringIO()
        call_command("revisar_alertas", stdout=out)
        self.assertIn("Sin alertas", out.getvalue())

    @override_settings(ORIENTA_ALERT_WEBHOOK="https://alertas.example/hook")
    def test_dead_letter_triggers_alert_and_webhook(self):
        jobs.enqueue("test_permanent", {"n": 9})
        jobs.work(worker="w-test")
        with mock.patch("urllib.request.urlopen") as urlopen:
            with self.assertRaises(SystemExit) as exit_info:
                call_command("revisar_alertas", stdout=StringIO())
        self.assertEqual(exit_info.exception.code, 1)
        sent = json.loads(urlopen.call_args[0][0].data)
        self.assertIn("trabajos_en_dlq=1", sent["text"])

    def test_stalled_queue_without_worker_alerts(self):
        job, _ = jobs.enqueue("test_ok", {"n": 10})
        Job.objects.filter(pk=job.pk).update(created_at=timezone.now() - timedelta(hours=1))
        with self.assertRaises(SystemExit):
            call_command("revisar_alertas", stdout=StringIO())


class BackupFormatTests(TestCase):
    def test_encryption_roundtrip_and_tamper_detection(self):
        blob = encrypt("p", b"datos sinteticos")
        self.assertEqual(decrypt(blob), ("p", b"datos sinteticos"))
        self.assertNotIn(b"datos sinteticos", blob)
        tampered = blob[:-1] + bytes([blob[-1] ^ 1])
        with self.assertRaises(Exception):
            decrypt(tampered)
        with self.assertRaises(BackupError):
            decrypt(b"otro formato")

    def test_prune_and_tombstone_merge(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            old = directory / "orienta-20200101T000000.orbk"
            old.write_bytes(b"x")
            import os

            os.utime(old, (0, 0))
            (directory / "orienta-nuevo.orbk").write_bytes(b"y")
            self.assertEqual(prune(temp, days=30), 1)
            self.assertTrue((directory / "orienta-nuevo.orbk").exists())
            (directory / "supresiones-1.jsonl").write_text('{"subject": "a"}\n')
            log = directory / "vigente.jsonl"
            with override_settings(ORIENTA_TOMBSTONE_LOG=str(log)):
                self.assertEqual(merge_tombstones_from(temp), 1)
                self.assertEqual(merge_tombstones_from(temp), 0)
            self.assertIn('"a"', log.read_text())

    def test_backups_are_re_registered_after_restore(self):
        from orienta.models import BackupRecord
        from orienta.operations import last_backup_age_seconds

        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "orienta-20261210T030000.orbk").write_bytes(encrypt("s", b"x"))
            (Path(temp) / "orienta-roto.orbk").write_bytes(b"no es un respaldo")
            self.assertIsNone(last_backup_age_seconds())
            self.assertEqual(register_existing_backups(temp), 2)
            self.assertEqual(register_existing_backups(temp), 0)
        self.assertEqual(BackupRecord.objects.filter(verified=True).count(), 1)
        self.assertIsNotNone(last_backup_age_seconds())
