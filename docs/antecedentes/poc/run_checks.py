"""Pruebas de contratos; produce evidencia JSON sin secretos ni respuestas reales."""
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import sys
import time
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orienta_poc.settings")
import django
django.setup()
from django.test.runner import DiscoverRunner

records = []


class EvidenceResult(unittest.TextTestResult):
    def startTest(self, test):
        test._started = time.perf_counter()
        super().startTest(test)

    def addSuccess(self, test):
        records.append({"test": test.id(), "status": "PASS", "seconds": round(time.perf_counter() - test._started, 4)})
        super().addSuccess(test)

    def addFailure(self, test, err):
        records.append({"test": test.id(), "status": "FAIL"})
        super().addFailure(test, err)

    def addError(self, test, err):
        records.append({"test": test.id(), "status": "ERROR"})
        super().addError(test, err)


class Runner(DiscoverRunner):
    def run_suite(self, suite, **kwargs):
        return unittest.TextTestRunner(verbosity=2, resultclass=EvidenceResult).run(suite)


started = time.perf_counter()
failures = Runner(verbosity=1).run_tests(["orienta_poc.tests"])
result = {"executed_at": datetime.now(ZoneInfo("America/Santiago")).isoformat(),
          "environment": {"python": platform.python_version(), "django": django.get_version(),
                          "cryptography": importlib.metadata.version("cryptography"), "os": platform.system(),
                          "database": "SQLite (base de pruebas aislada)", "transport": "Django HTTP test client"},
          "scope": "Contratos técnicos con fixture e instrumento sintéticos; no prueba de carga, validación psicométrica ni MVP completo",
          "tests": records, "passed": sum(r["status"] == "PASS" for r in records),
          "count": len(records), "failures": failures, "elapsed_seconds": round(time.perf_counter() - started, 3)}
dest = Path(os.environ.get("ORIENTA_EVIDENCE_PATH", Path(__file__).parent / "resultados_poc.json"))
dest.write_text(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(bool(failures))
