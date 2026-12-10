"""Aplica la política de retención (ENG-02). Validación en seco salvo --aplicar."""

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from orienta.models import AuditEvent, ThrottleBucket
from orienta.security import record_tombstone


class Command(BaseCommand):
    help = "Suprime cuentas inactivas y registros técnicos vencidos según la retención."

    def add_arguments(self, parser):
        parser.add_argument("--aplicar", action="store_true", help="Ejecuta la supresión.")

    def handle(self, *args, **options):
        now = timezone.now()
        cutoff = now - timedelta(days=settings.ORIENTA_RETENTION_DAYS)
        audit_cutoff = now - timedelta(days=settings.ORIENTA_AUDIT_RETENTION_DAYS)
        throttle_cutoff = now - timedelta(seconds=settings.ORIENTA_THROTTLE["window_seconds"])
        # Solo cuentas de estudiantes: el personal con privilegios se da de baja por runbook.
        inactive = User.objects.filter(is_staff=False, is_superuser=False).filter(
            Q(last_login__lt=cutoff) | Q(last_login__isnull=True, date_joined__lt=cutoff)
        )
        if hasattr(User, "memberships"):
            inactive = inactive.filter(memberships__isnull=True)
        audits = AuditEvent.objects.filter(created_at__lt=audit_cutoff)
        throttles = ThrottleBucket.objects.filter(window_start__lt=throttle_cutoff)
        counts = {
            "cuentas_inactivas": inactive.count(),
            "eventos_vencidos": audits.count(),
            "contadores_vencidos": throttles.count(),
        }
        if not options["aplicar"]:
            self.stdout.write(f"Validación en seco (sin cambios): {counts}")
            return
        with transaction.atomic():
            for user in inactive.select_for_update(of=("self",)):
                record_tombstone(user)
                user.delete()
            audits.delete()
            throttles.delete()
            AuditEvent.objects.create(kind="retention_purge")
        self.stdout.write(f"Retención aplicada: {counts}")
