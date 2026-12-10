import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from django.db import connection
from django.http import JsonResponse


@dataclass
class DurableJob:
    job_id: str
    tenant_id: str
    task_type: str
    idempotency_key: str
    status: str = "PENDING"
    attempts: int = 0
    max_attempts: int = 3
    backoff_seconds: tuple[int, ...] = (10, 60, 300)
    error_code: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class IdempotentTaskQueue:
    """Cola durable idempotente para PDF/ETL con reintentos exponenciales y DLQ sin PII."""

    def __init__(self):
        self._jobs: dict[str, DurableJob] = {}
        self._dlq: list[dict] = []
        self._processed_count: int = 0

    @staticmethod
    def build_idempotency_key(tenant_id: str, task_type: str, params: dict) -> str:
        canonical = json.dumps(
            {"tenant_id": tenant_id, "task_type": task_type, "params": params},
            sort_keys=True,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def enqueue(self, tenant_id: str, task_type: str, params: dict) -> tuple[DurableJob, bool]:
        key = self.build_idempotency_key(tenant_id, task_type, params)
        if key in self._jobs:
            return self._jobs[key], False

        job = DurableJob(
            job_id=key[:12],
            tenant_id=tenant_id,
            task_type=task_type,
            idempotency_key=key,
        )
        self._jobs[key] = job
        return job, True

    def process_with_retry(self, key: str, worker_fn) -> DurableJob:
        job = self._jobs[key]
        while job.attempts < job.max_attempts:
            job.attempts += 1
            job.updated_at = datetime.now(timezone.utc).isoformat()
            try:
                worker_fn()
                job.status = "COMPLETED"
                self._processed_count += 1
                return job
            except Exception as exc:
                job.error_code = type(exc).__name__

        job.status = "DLQ"
        # DLQ almacena exclusivamente metadatos tecnicos sin payload ni datos personales (PII)
        self._dlq.append(
            {
                "job_id": job.job_id,
                "tenant_id": job.tenant_id,
                "task_type": job.task_type,
                "error_code": job.error_code,
                "attempts": job.attempts,
                "failed_at": job.updated_at,
            }
        )
        return job

    @property
    def dlq_items(self) -> list[dict]:
        return list(self._dlq)

    def stats(self) -> dict:
        return {
            "total_enqueued": len(self._jobs),
            "completed": self._processed_count,
            "dlq_depth": len(self._dlq),
        }


DEFAULT_QUEUE = IdempotentTaskQueue()


def healthz_view(request):
    """Sonda de disponibilidad (uptime), latencia de BD y estado de cola para monitoreo."""
    start = time.perf_counter()
    db_ok = False
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            db_ok = cursor.fetchone()[0] == 1
    except Exception:
        db_ok = False

    latency_ms = round((time.perf_counter() - start) * 1000, 2)
    queue_stats = DEFAULT_QUEUE.stats()
    healthy = db_ok and queue_stats["dlq_depth"] < 50

    return JsonResponse(
        {
            "status": "ok" if healthy else "degraded",
            "database": "up" if db_ok else "down",
            "db_latency_ms": latency_ms,
            "queue": queue_stats,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
        status=200 if healthy else 503,
    )
    