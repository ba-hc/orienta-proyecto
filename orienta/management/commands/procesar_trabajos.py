"""Worker de la cola durable (ENG-03). Termina limpio con SIGTERM/SIGINT."""

import signal
import time

from django.core.management.base import BaseCommand

from orienta.jobs import beat, work, worker_name


class Command(BaseCommand):
    help = "Procesa trabajos pendientes con reintentos y DLQ."

    def add_arguments(self, parser):
        parser.add_argument("--una-vez", action="store_true", help="Vacía la cola y termina.")
        parser.add_argument("--intervalo", type=float, default=5.0, help="Segundos entre sondeos.")

    def handle(self, *args, **options):
        name = worker_name()
        stop = {"value": False}

        def _stop(*_):
            stop["value"] = True

        signal.signal(signal.SIGTERM, _stop)
        signal.signal(signal.SIGINT, _stop)
        total = 0
        while True:
            total += work(max_jobs=50, worker=name)
            if options["una_vez"] or stop["value"]:
                break
            beat(name, total)
            time.sleep(options["intervalo"])
        self.stdout.write(f"Worker {name}: {total} trabajos procesados.")
