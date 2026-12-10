"""Evalúa umbrales operativos; sale con código 1 si hay alertas (cron o monitor externo)."""

import json
import sys
import urllib.request

from django.conf import settings
from django.core.management.base import BaseCommand

from orienta.operations import readiness


def evaluate() -> list[str]:
    ready, checks = readiness()
    limits = settings.ORIENTA_ALERTS
    alerts = []
    if not ready:
        alerts.append("servicio_no_listo")
    queue = checks.get("queue") or {}
    if queue.get("dead"):
        alerts.append(f"trabajos_en_dlq={queue['dead']}")
    if (
        queue.get("pending")
        and queue.get("oldest_pending_seconds", 0) > limits["job_max_wait_seconds"]
    ):
        alerts.append("cola_atascada")
    silence = queue.get("worker_last_seen_seconds")
    if queue.get("pending") and (silence is None or silence > limits["worker_max_silence_seconds"]):
        alerts.append("worker_sin_latido")
    backup_age = checks.get("backup_age_seconds")
    if settings.IS_DEPLOYED and (
        backup_age is None or backup_age > limits["backup_max_age_seconds"]
    ):
        alerts.append("respaldo_vencido")
    return alerts


class Command(BaseCommand):
    help = "Revisa salud, cola y respaldos; notifica al webhook si está configurado."

    def handle(self, *args, **options):
        alerts = evaluate()
        if not alerts:
            self.stdout.write("Sin alertas.")
            return
        message = {"servicio": "orienta", "entorno": settings.DJANGO_ENV, "alertas": alerts}
        self.stdout.write(json.dumps(message, ensure_ascii=False))
        if settings.ORIENTA_ALERT_WEBHOOK:
            request = urllib.request.Request(
                settings.ORIENTA_ALERT_WEBHOOK,
                data=json.dumps(
                    {"text": f"Orienta {settings.DJANGO_ENV}: {', '.join(alerts)}"}
                ).encode(),
                headers={"Content-Type": "application/json"},
            )
            try:
                urllib.request.urlopen(request, timeout=10)
            except Exception as error:  # la alerta local igual queda en stdout y código 1
                self.stderr.write(f"No se pudo notificar al webhook: {type(error).__name__}")
        sys.exit(1)
