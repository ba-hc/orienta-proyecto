"""Sondas y métricas operativas (ENG-03). Sin datos personales: solo conteos y edades."""

from __future__ import annotations

import hmac

from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.http import Http404, HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET

from .jobs import queue_stats
from .models import BackupRecord


def _pending_migrations() -> int:
    executor = MigrationExecutor(connection)
    return len(executor.migration_plan(executor.loader.graph.leaf_nodes()))


def last_backup_age_seconds() -> int | None:
    created = (
        BackupRecord.objects.filter(verified=True)
        .order_by("-created_at")
        .values_list("created_at", flat=True)
        .first()
    )
    return int((timezone.now() - created).total_seconds()) if created else None


def readiness() -> tuple[bool, dict]:
    checks: dict = {"database": "down"}
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        checks["database"] = "up"
        checks["pending_migrations"] = _pending_migrations()
        checks["queue"] = queue_stats()
        checks["backup_age_seconds"] = last_backup_age_seconds()
    except Exception as error:  # se informa la clase, no el mensaje
        checks["error"] = type(error).__name__
        return False, checks
    ready = checks["database"] == "up" and checks["pending_migrations"] == 0
    return ready, checks


@require_GET
def health_ready(request):
    ready, checks = readiness()
    return JsonResponse(
        {"status": "ready" if ready else "not_ready", "env": settings.DJANGO_ENV, **checks},
        status=200 if ready else 503,
    )


@require_GET
def metrics(request):
    """Métricas en formato Prometheus. Requiere ORIENTA_METRICS_TOKEN; sin él no existe."""
    token = getattr(settings, "ORIENTA_METRICS_TOKEN", "")
    supplied = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token or not hmac.compare_digest(token, supplied):
        raise Http404()
    from django.contrib.auth.models import User

    stats = queue_stats()
    backup_age = last_backup_age_seconds()
    lines = [
        "# HELP orienta_jobs Trabajos por estado.",
        "# TYPE orienta_jobs gauge",
        *(f'orienta_jobs{{status="{k}"}} {stats[k]}' for k in ("pending", "running", "dead")),
        "# TYPE orienta_job_oldest_pending_seconds gauge",
        f"orienta_job_oldest_pending_seconds {stats['oldest_pending_seconds']}",
        "# TYPE orienta_worker_last_seen_seconds gauge",
        f"orienta_worker_last_seen_seconds {stats['worker_last_seen_seconds'] or -1}",
        "# TYPE orienta_backup_age_seconds gauge",
        f"orienta_backup_age_seconds {backup_age if backup_age is not None else -1}",
        "# TYPE orienta_accounts gauge",
        f"orienta_accounts {User.objects.count()}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; version=0.0.4")
