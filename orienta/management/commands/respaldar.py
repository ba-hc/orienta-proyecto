"""Crea un respaldo cifrado y verificado, y poda los vencidos (ENG-03)."""

from django.core.management.base import BaseCommand, CommandError

from orienta.backups import BackupError, create_backup, prune


class Command(BaseCommand):
    help = "Respaldo cifrado (pg_dump o SQLite) con verificación y retención."

    def add_arguments(self, parser):
        parser.add_argument("--directorio", help="Destino (por defecto ORIENTA_BACKUP_DIR).")

    def handle(self, *args, **options):
        try:
            info = create_backup(options["directorio"])
            removed = prune(options["directorio"])
        except BackupError as error:
            raise CommandError(str(error)) from error
        if not info["verified"]:
            raise CommandError("El respaldo no pudo verificarse; no se considera válido.")
        self.stdout.write(
            f"Respaldo verificado: {info['file']} ({info['bytes']} bytes, "
            f"sha256 {info['sha256'][:12]}…); {removed} archivos vencidos eliminados."
        )
