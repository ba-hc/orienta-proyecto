import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from orienta.occupation_import import import_mapping_proposals


class Command(BaseCommand):
    help = "Importa propuestas de correspondencia carrera-ocupación como pendientes."

    def add_arguments(self, parser):
        parser.add_argument("json_file")
        parser.add_argument("--created-by", help="Alias del usuario que preparó las propuestas.")

    def handle(self, *args, **options):
        path = Path(options["json_file"])
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise CommandError(f"No se pudo leer el archivo de mappings: {error}") from error
        creator = None
        if options["created_by"]:
            try:
                creator = get_user_model().objects.get(username=options["created_by"])
            except get_user_model().DoesNotExist as error:
                raise CommandError("No existe el usuario indicado en --created-by.") from error
        count = import_mapping_proposals(payload, created_by=creator)
        self.stdout.write(
            self.style.SUCCESS(f"{count} propuestas nuevas creadas; todas quedan pendientes.")
        )
