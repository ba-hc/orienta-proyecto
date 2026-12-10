"""Reaplica supresiones registradas después de restaurar un respaldo (ENG-02/ENG-03)."""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from orienta.security import pseudonym, tombstone_subjects


class Command(BaseCommand):
    help = "Elimina cuentas que reaparecen tras una restauración pero ya habían sido suprimidas."

    def add_arguments(self, parser):
        parser.add_argument("--aplicar", action="store_true", help="Ejecuta la supresión.")

    def handle(self, *args, **options):
        subjects = tombstone_subjects()
        revived = [
            user
            for user in User.objects.only("pk")
            if pseudonym("tombstone", f"user:{user.pk}") in subjects
        ]
        if not options["aplicar"]:
            self.stdout.write(
                f"Validación en seco: {len(revived)} cuentas suprimidas reaparecieron; "
                f"{len(subjects)} supresiones registradas."
            )
            return
        with transaction.atomic():
            for user in revived:
                user.delete()
        self.stdout.write(f"Supresiones reaplicadas: {len(revived)}.")
