"""Baja de un establecimiento (runbook §12). En seco salvo --aplicar."""

from django.core.management.base import BaseCommand

from orienta.institutions import offboard
from orienta.models import Organization


class Command(BaseCommand):
    help = "Desvincula personal, cursos e invitaciones; suprime estudiantes salvo --conservar-estudiantes."

    def add_arguments(self, parser):
        parser.add_argument("slug")
        parser.add_argument("--aplicar", action="store_true")
        parser.add_argument("--conservar-estudiantes", action="store_true")

    def handle(self, *args, **options):
        organization = Organization.objects.get(slug=options["slug"])
        summary = offboard(
            organization,
            keep_students=options["conservar_estudiantes"],
            apply=options["aplicar"],
        )
        mode = "Baja aplicada" if options["aplicar"] else "Validación en seco (sin cambios)"
        self.stdout.write(f"{mode}: {summary}")
