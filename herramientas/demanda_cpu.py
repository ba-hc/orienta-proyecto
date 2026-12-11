#!/usr/bin/env python3
"""Mide la demanda de CPU por operación durante una prueba de carga (ley de utilización).

Ejecuta herramientas/medir_carga.py como subproceso y muestrea /proc cada segundo para
sumar el tiempo de CPU (utime + stime) de tres grupos de procesos:

- servidor: Gunicorn (maestro y workers de orienta.wsgi);
- base: procesos `postgres` del clúster local;
- cliente: el propio generador de carga (todos sus hilos).

En una ventana estable de la fase de carga calcula la tasa de CPU de cada grupo
(CPU-segundos por segundo) y la divide por el rendimiento X (operaciones por segundo):
D_k = U_k / X. Con esas demandas, el rendimiento máximo que admite la CPU es
X_max = C / D_total, donde C es el número de CPU del equipo.

Uso:
  demanda_cpu.py --postgres postgres://usuario:clave@host/postgres --usuarios 50 --segundos 180 \
      --threads 8 --salida demanda_cpu_50.json
"""

import argparse
import datetime
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLK = os.sysconf("SC_CLK_TCK")

parser = argparse.ArgumentParser()
parser.add_argument("--postgres", required=True)
parser.add_argument("--usuarios", type=int, default=50)
parser.add_argument("--segundos", type=int, default=180)
parser.add_argument("--workers", type=int, default=3)
parser.add_argument("--threads", type=int, default=8)
parser.add_argument(
    "--margen", type=int, default=15, help="Segundos que se descartan en cada borde."
)
parser.add_argument("--salida", required=True)
args = parser.parse_args()


def read_proc():
    """Devuelve {pid: (grupo, segundos_cpu)} de los procesos que interesan."""
    seen = {}
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        pid = int(entry)
        try:
            stat = Path(f"/proc/{pid}/stat").read_text()
            cmdline = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode()
        except OSError:
            continue
        comm = stat[stat.index("(") + 1 : stat.rindex(")")]
        fields = stat[stat.rindex(")") + 2 :].split()
        cpu = (int(fields[11]) + int(fields[12])) / CLK  # utime + stime
        if pid == client.pid:
            seen[pid] = ("cliente", cpu)
        elif "gunicorn" in cmdline and "orienta.wsgi" in cmdline:
            seen[pid] = ("servidor", cpu)
        elif comm == "postgres" or cmdline.startswith("postgres"):
            seen[pid] = ("base", cpu)
    return seen


carga_salida = "carga_" + args.salida
(ROOT / "evidencia" / carga_salida).unlink(missing_ok=True)
client = subprocess.Popen(
    [
        sys.executable,
        str(ROOT / "herramientas/medir_carga.py"),
        "--postgres",
        args.postgres,
        "--usuarios",
        str(args.usuarios),
        "--segundos",
        str(args.segundos),
        "--workers",
        str(args.workers),
        "--threads",
        str(args.threads),
        "--salida",
        carga_salida,
    ],
    cwd=ROOT,
)

samples = []  # (t, {grupo: cpu acumulada})
last = {}
while client.poll() is None:
    now = time.time()
    for pid, (group, cpu) in read_proc().items():
        last[pid] = (group, cpu)
    totals = {"servidor": 0.0, "base": 0.0, "cliente": 0.0}
    for group, cpu in last.values():
        totals[group] += cpu
    samples.append((now, totals))
    time.sleep(1)
if client.returncode != 0:
    raise SystemExit(f"medir_carga terminó con código {client.returncode}")

carga = json.loads((ROOT / "evidencia" / carga_salida).read_text())
wall = carga["wall_seconds"]
# El informe de carga se escribe justo al terminar la fase de carga: su mtime marca el fin.
load_end = (ROOT / "evidencia" / carga_salida).stat().st_mtime
start_load = load_end - wall
window = [s for s in samples if start_load + args.margen <= s[0] <= load_end - args.margen]
if len(window) < 10:
    raise SystemExit("Ventana estable demasiado corta; aumenta --segundos.")
(t0, c0), (t1, c1) = window[0], window[-1]
span = t1 - t0
x = carga["operations"] / wall
rates = {g: (c1[g] - c0[g]) / span for g in c0}
demand_ms = {g: 1000 * rates[g] / x for g in rates}
total_ms = sum(demand_ms.values())
cpus = os.cpu_count()
result = {
    "fecha": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "commit": subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip(),
    "metodo": (
        "Ley de utilización D_k = U_k / X. U_k: CPU-segundos por segundo de cada grupo de procesos "
        "en una ventana estable de la fase de carga (se descartan los bordes); X: operaciones / "
        "duración de la fase de carga. Muestreo de /proc cada 1 s."
    ),
    "cpus": cpus,
    "usuarios_virtuales": args.usuarios,
    "servidor": f"gunicorn {args.workers} workers × {args.threads} threads",
    "ventana_segundos": round(span, 1),
    "rendimiento_ops_s": round(x, 2),
    "latencia": {k: round(carga[k], 1) for k in ("p50_ms", "p95_ms", "p99_ms")},
    "fallas": carga["functional_or_http_failures"],
    "utilizacion_cpu": {g: round(r, 3) for g, r in rates.items()},
    "utilizacion_total_sobre_capacidad": round(sum(rates.values()) / cpus, 3),
    "demanda_ms_por_operacion": {g: round(v, 2) for g, v in demand_ms.items()},
    "demanda_total_ms": round(total_ms, 2),
    "demanda_servicio_ms": round(demand_ms["servidor"] + demand_ms["base"], 2),
    "x_max_predicho_ops_s": round(1000 * cpus / total_ms, 1),
    "evidencia_carga": f"evidencia/{carga_salida}",
    "limites": (
        "Equipo local compartido por servidor, base y cliente; HTTP por loopback, sin TLS "
        "ni red. Supone demanda independiente de la carga y la CPU como único cuello de botella."
    ),
}
(ROOT / "evidencia" / args.salida).write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n"
)
print(json.dumps(result, ensure_ascii=False, indent=2))
