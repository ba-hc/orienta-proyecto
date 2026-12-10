"""Restaura un respaldo cifrado y reaplica supresiones posteriores (ENG-03)."""

from io import StringIO

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from orienta.backups import (
    BackupError,
    merge_tombstones_from,
    register_existing_backups,
    restore,
)


class Command(BaseCommand):
    help = "Reemplaza la base con un respaldo. Destructivo: exige --aplicar."

    def add_arguments(self, parser):
        parser.add_argument("archivo")
        parser.add_argument("--aplicar", action="store_true")
        parser.add_argument("--directorio", help="Donde buscar copias de lápidas.")

    def handle(self, *args, **options):
        if not options["aplicar"]:
            raise CommandError("La restauración reemplaza la base actual. Usa --aplicar.")
        try:
            engine = restore(options["archivo"])
        except BackupError as error:
            raise CommandError(str(error)) from error
        merged = merge_tombstones_from(options["directorio"])
        out = StringIO()
        call_command("migrate", "--noinput", verbosity=0)
        call_command("reaplicar_supresiones", "--aplicar", stdout=out)
        registered = register_existing_backups(options["directorio"])
        self.stdout.write(
            f"Restaurado ({'PostgreSQL' if engine == 'p' else 'SQLite'}); "
            f"{merged} lápidas incorporadas; {registered} respaldos re-registrados. "
            f"{out.getvalue().strip()}"
        )
