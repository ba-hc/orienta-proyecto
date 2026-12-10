"""Cola durable en la base (ENG-03): idempotente, con reintentos exponenciales y DLQ.

PostgreSQL reparte trabajos con ``SELECT … FOR UPDATE SKIP LOCKED``; en SQLite (solo dev)
las escrituras se serializan con transacciones ``IMMEDIATE``. Los handlers reciben un
payload con identificadores o rutas permitidas, nunca datos personales.
"""

from __future__ import annotations

import hashlib
import json
import logging
import socket
import os
from datetime import timedelta
from pathlib import Path
from typing import Callable

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Job, WorkerHeartbeat

logger = logging.getLogger("orienta")
BACKOFF_SECONDS = (10, 60, 300, 900)
HANDLERS: dict[str, Callable[[dict], dict]] = {}
FORBIDDEN_PAYLOAD_KEYS = {"alias", "password", "email", "correo", "rut", "nombre", "respuestas"}


class PermanentJobError(Exception):
    """Error que no mejora con reintentos: el trabajo pasa directo a la DLQ."""


def handler(kind: str):
    def register(function):
        HANDLERS[kind] = function
        return function

    return register


def idempotency_key(kind: str, payload: dict) -> str:
    canonical = json.dumps({"kind": kind, "payload": payload}, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(canonical.encode()).hexdigest()


def enqueue(kind: str, payload: dict | None = None, key: str | None = None) -> tuple[Job, bool]:
    """Encola una sola vez por clave. Devuelve (trabajo, creado)."""
    payload = payload or {}
    if kind not in HANDLERS:
        raise ValueError(f"Tipo de trabajo desconocido: {kind}")
    leaked = FORBIDDEN_PAYLOAD_KEYS & {str(k).lower() for k in payload}
    if leaked:
        raise ValueError("El payload de un trabajo no puede contener datos personales.")
    return Job.objects.get_or_create(
        idempotency_key=key or idempotency_key(kind, payload),
        defaults={"kind": kind, "payload": payload, "run_after": timezone.now()},
    )


def submit(kind: str, payload: dict | None = None, key: str | None = None) -> Job:
    """Encola y, si ORIENTA_JOBS_EAGER está activo (dev sin worker), procesa en el acto."""
    job, created = enqueue(kind, payload, key)
    if created and getattr(settings, "ORIENTA_JOBS_EAGER", False):
        work(max_jobs=1)
        job.refresh_from_db()
    return job


def worker_name() -> str:
    return f"{socket.gethostname()}:{os.getpid()}"[:64]


def claim_next(worker: str) -> Job | None:
    now = timezone.now()
    stale = now - timedelta(seconds=getattr(settings, "ORIENTA_JOB_LOCK_SECONDS", 600))
    with transaction.atomic():
        job = (
            Job.objects.select_for_update(skip_locked=True)
            .filter(status="pending", run_after__lte=now)
            .order_by("run_after", "pk")
            .first()
        )
        if job is None:
            # Recupera trabajos de un worker que murió a mitad de ejecución.
            job = (
                Job.objects.select_for_update(skip_locked=True)
                .filter(status="running", locked_at__lt=stale)
                .order_by("locked_at", "pk")
                .first()
            )
        if job is None:
            return None
        job.status, job.locked_by, job.locked_at = "running", worker, now
        job.attempts += 1
        job.save(update_fields=["status", "locked_by", "locked_at", "attempts"])
        return job


def run_job(job: Job) -> Job:
    function = HANDLERS.get(job.kind)
    try:
        if function is None:
            raise PermanentJobError("handler ausente")
        result = function(dict(job.payload))
    except Exception as error:  # se registra solo la clase, nunca el mensaje
        job.last_error = type(error).__name__[:80]
        permanent = isinstance(error, PermanentJobError) or job.attempts >= job.max_attempts
        if permanent:
            job.status, job.finished_at = "dead", timezone.now()
            logger.error("job_dead kind=%s id=%s error=%s", job.kind, job.pk, job.last_error)
        else:
            delay = BACKOFF_SECONDS[min(job.attempts - 1, len(BACKOFF_SECONDS) - 1)]
            job.status, job.run_after = "pending", timezone.now() + timedelta(seconds=delay)
            logger.warning(
                "job_retry kind=%s id=%s attempt=%s error=%s",
                job.kind,
                job.pk,
                job.attempts,
                job.last_error,
            )
    else:
        job.status, job.finished_at, job.result = "done", timezone.now(), result or {}
        job.last_error = ""
    job.locked_by, job.locked_at = "", None
    job.save()
    return job


def beat(worker: str, processed: int) -> None:
    WorkerHeartbeat.objects.update_or_create(
        worker=worker, defaults={"seen_at": timezone.now(), "processed": processed}
    )


def work(max_jobs: int | None = None, worker: str | None = None) -> int:
    """Procesa trabajos disponibles hasta vaciar la cola o llegar a max_jobs."""
    worker = worker or worker_name()
    processed = 0
    while max_jobs is None or processed < max_jobs:
        job = claim_next(worker)
        if job is None:
            break
        run_job(job)
        processed += 1
        beat(worker, processed)
    beat(worker, processed)
    return processed


def retry_dead(job_id: int) -> Job:
    """Reencola manualmente un trabajo de la DLQ (runbook)."""
    job = Job.objects.get(pk=job_id, status="dead")
    job.status, job.attempts, job.run_after = "pending", 0, timezone.now()
    job.finished_at, job.last_error = None, ""
    job.save()
    return job


def queue_stats() -> dict:
    now = timezone.now()
    pending = Job.objects.filter(status="pending")
    oldest = pending.order_by("created_at").values_list("created_at", flat=True).first()
    last_beat = WorkerHeartbeat.objects.order_by("-seen_at").values_list("seen_at", flat=True)
    last_beat = last_beat.first()
    return {
        "pending": pending.count(),
        "running": Job.objects.filter(status="running").count(),
        "dead": Job.objects.filter(status="dead").count(),
        "oldest_pending_seconds": int((now - oldest).total_seconds()) if oldest else 0,
        "worker_last_seen_seconds": int((now - last_beat).total_seconds()) if last_beat else None,
    }


# ------------------------------------------------------------------------ handlers
ALLOWED_DATA_DIR = Path(settings.BASE_DIR) / "data"


def _allowed_file(name: str) -> Path:
    path = (ALLOWED_DATA_DIR / name).resolve()
    if path.parent != ALLOWED_DATA_DIR.resolve() or not path.is_file():
        raise PermanentJobError("archivo fuera del directorio permitido")
    return path


@handler("catalog_import")
def _catalog_import(payload: dict) -> dict:
    from .catalogue import import_catalogue

    path = _allowed_file(payload["file"])
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if payload.get("sha256") and payload["sha256"] != digest:
        raise PermanentJobError("el archivo cambió después de encolarlo")
    count = import_catalogue(json.loads(raw.decode("utf-8")))
    return {"offers": count, "sha256": digest}


@handler("retention_purge")
def _retention_purge(payload: dict) -> dict:
    from io import StringIO

    from django.core.management import call_command

    out = StringIO()
    call_command("purgar_datos", "--aplicar", stdout=out)
    return {"summary": out.getvalue().strip()[:300]}


@handler("catalog_enrich")
def _catalog_enrich(payload: dict) -> dict:
    from .enrichment import EnrichmentError, apply_rows, load_file

    rows, digest = load_file()
    if payload.get("sha256") and payload["sha256"] != digest:
        raise PermanentJobError("el archivo cambió después de encolarlo")
    try:
        batch = apply_rows(rows, digest)
    except EnrichmentError as error:
        raise PermanentJobError("lote fuera de contrato") from error
    return {"batch": batch.pk, "rows": batch.rows}


@handler("institution_report")
def _institution_report(payload: dict) -> dict:
    from .institutions import cohort_report
    from .models import Cohort

    cohort = Cohort.objects.filter(
        pk=payload["cohort_id"], organization_id=payload["organization_id"]
    ).first()
    if cohort is None:
        raise PermanentJobError("curso inexistente para el establecimiento")
    report = cohort_report(cohort)
    report["generated"] = timezone.now().isoformat()
    return report
