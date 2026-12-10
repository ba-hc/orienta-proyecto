"""Encola un trabajo idempotente: catalog_import <archivo en data/> | retention_purge."""

from django.core.management.base import BaseCommand, CommandError

from orienta.jobs import HANDLERS, enqueue, retry_dead


class Command(BaseCommand):
    help = "Encola un trabajo o reintenta uno de la DLQ (--reintentar ID)."

    def add_arguments(self, parser):
        parser.add_argument("tipo", nargs="?", choices=sorted(HANDLERS))
        parser.add_argument("--archivo", help="Nombre de archivo dentro de data/.")
        parser.add_argument("--reintentar", type=int, help="ID de un trabajo en la DLQ.")

    def handle(self, *args, **options):
        if options["reintentar"]:
            job = retry_dead(options["reintentar"])
            self.stdout.write(f"Trabajo {job.pk} reencolado.")
            return
        if not options["tipo"]:
            raise CommandError("Indica el tipo de trabajo.")
        payload = {}
        if options["archivo"]:
            import hashlib

            from orienta.jobs import ALLOWED_DATA_DIR

            path = (ALLOWED_DATA_DIR / options["archivo"]).resolve()
            if path.parent != ALLOWED_DATA_DIR.resolve() or not path.is_file():
                raise CommandError("El archivo debe existir dentro de data/.")
            # La clave idempotente incluye el hash: el mismo contenido no se importa dos veces.
            payload = {
                "file": options["archivo"],
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        job, created = enqueue(options["tipo"], payload)
        state = "encolado" if created else "ya existía (idempotente)"
        self.stdout.write(f"Trabajo {job.pk} {job.kind}: {state}, estado {job.status}.")
