import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from orienta.occupation_import import import_occupation_snapshot


class Command(BaseCommand):
    help = "Importa un snapshot O*NET normalizado y verifica el SHA-256 del archivo fuente."

    def add_arguments(self, parser):
        parser.add_argument("normalized_json")
        parser.add_argument("--source-file", required=True)
        parser.add_argument("--activate", action="store_true")

    def handle(self, *args, **options):
        json_path = Path(options["normalized_json"])
        source_path = Path(options["source_file"])
        try:
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            source_bytes = source_path.read_bytes()
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise CommandError(f"No se pudo leer el snapshot: {error}") from error

        payload["activate"] = bool(options["activate"])
        release = import_occupation_snapshot(payload, source_bytes)
        state = "vigente" if release.is_current else "importada, no activada"
        self.stdout.write(
            self.style.SUCCESS(f"O*NET {release.version}: {state}; SHA-256 {release.sha256}")
        )
