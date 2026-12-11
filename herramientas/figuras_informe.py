#!/usr/bin/env python3
"""Genera las figuras cuantitativas del informe final E4 desde la evidencia versionada.

Requiere matplotlib y numpy (no forman parte de requirements-lock: son herramientas de
documentación). Lee solo archivos de evidencia/ y docs/antecedentes/ y escribe en
docs/E4/figuras/. También escribe evidencia/sensibilidad_puntajes.json.

Uso: python3 herramientas/figuras_informe.py
"""

import csv
import gzip
import json
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/E4/figuras"
OUT.mkdir(parents=True, exist_ok=True)

NAVY, BLUE, ORANGE, GREY, RED = "#223C6A", "#3E7CB1", "#D9822B", "#8A96A3", "#B23A48"
ALT_COLORS = {"ALT1": NAVY, "ALT2": ORANGE, "ALT3": GREY}
ALT_NAMES = {
    "ALT1": "ALT-1 monolito integrado",
    "ALT2": "ALT-2 cliente/API",
    "ALT3": "ALT-3 integrar proveedor",
}
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#55606B",
        "axes.titleweight": "bold",
        "axes.titlesize": 10.5,
        "figure.dpi": 200,
        "savefig.bbox": "tight",
    }
)

# --- 1. Sensibilidad de la matriz de decisión ------------------------------------------
rows = list(csv.DictReader((ROOT / "docs/antecedentes/Matriz_Decision_E2.csv").open()))
crit = [r["id"] for r in rows]
w0 = np.array([float(r["peso"]) for r in rows]) / 100
S = {a: np.array([float(r[a]) for r in rows]) for a in ALT_NAMES}
evo = crit.index("EVO")


def scores(w):
    w = w / w.sum()
    return {a: float(w @ s) for a, s in S.items()}


ws = np.linspace(0, 0.4, 401)
curves = {a: [] for a in S}
for w in ws:
    v = w0.copy()
    rest = np.delete(v, evo)
    v = np.insert(rest / rest.sum() * (1 - w), evo, w)
    for a, s in scores(v).items():
        curves[a].append(s)
# Empate analítico ALT-1 = ALT-2 al variar solo EVO.
other = [i for i in range(len(crit)) if i != evo]
a1 = (w0[other] @ S["ALT1"][other]) / w0[other].sum()
a2 = (w0[other] @ S["ALT2"][other]) / w0[other].sum()
w_star = (a1 - a2) / ((a1 - a2) + (S["ALT2"][evo] - S["ALT1"][evo]))

rng = random.Random(20261210)
margins = []
for _ in range(10000):
    w = np.array([wi * rng.uniform(0.5, 1.5) for wi in w0])
    t = scores(w)
    margins.append(t["ALT1"] - max(t["ALT2"], t["ALT3"]))
margins = np.array(margins)

# Incertidumbre de puntajes: cada nota cambia en {-1, 0, +1} (acotada a 1..5).
rng2 = random.Random(20261211)
wins = {a: 0 for a in S}
score_margin = []
for _ in range(10000):
    noisy = {
        a: np.clip(s + np.array([rng2.choice((-1, 0, 1)) for _ in s]), 1, 5) for a, s in S.items()
    }
    t = {a: float(w0 @ s) for a, s in noisy.items()}
    best = max(t, key=t.get)
    wins[best] += 1
    score_margin.append(t["ALT1"] - t["ALT2"])
score_margin = np.array(score_margin)
(ROOT / "evidencia/sensibilidad_puntajes.json").write_text(
    json.dumps(
        {
            "fuente": "docs/antecedentes/Matriz_Decision_E2.csv",
            "metodo": "10 000 corridas; cada una de las 21 notas cambia de forma independiente en "
            "-1, 0 o +1 con igual probabilidad (acotada a 1..5); pesos base. Semilla 20261211.",
            "gana": wins,
            "prob_gana_ALT1": round(wins["ALT1"] / 10000, 4),
            "margen_ALT1_menos_ALT2": {
                "media": round(float(score_margin.mean()), 3),
                "p05": round(float(np.percentile(score_margin, 5)), 3),
                "p95": round(float(np.percentile(score_margin, 95)), 3),
            },
            "umbral_analitico_EVO": round(float(w_star), 4),
            "margen_pesos_min": round(float(margins.min()), 3),
        },
        ensure_ascii=False,
        indent=2,
    )
    + "\n"
)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.4), gridspec_kw={"width_ratios": [1.25, 1]})
for a in S:
    ax1.plot(ws * 100, curves[a], color=ALT_COLORS[a], lw=2)
    ax1.annotate(
        ALT_NAMES[a],
        (40, curves[a][-1]),
        xytext=(4, 0),
        textcoords="offset points",
        va="center",
        fontsize=8.5,
        color=ALT_COLORS[a],
    )
ax1.axvline(5, color=GREY, lw=1, ls=":")
ax1.text(5.6, 2.05, "peso base 5 %", fontsize=8, color="#55606B")
ax1.axvline(w_star * 100, color=RED, lw=1, ls="--")
ax1.text(
    w_star * 100 + 0.6,
    4.25,
    f"empate {w_star * 100:.2f} %".replace(".", ","),
    fontsize=8,
    color=RED,
)
ax1.set_xlim(0, 40)
ax1.set_ylim(1.9, 4.45)
ax1.set_xlabel("Peso de «Evolución independiente» (%)")
ax1.set_ylabel("Puntaje ponderado (1–5)")
ax1.set_title("a) Barrido del único criterio que cambia el ganador", loc="left")
ax1.grid(axis="y", color="#E3E7EB", lw=0.8)

bins = np.linspace(-1.0, 1.6, 40)
ax2.hist(score_margin, bins=bins, color=BLUE, alpha=0.85, label="Notas ±1")
ax2.hist(margins, bins=np.linspace(0, 0.8, 33), color=NAVY, alpha=0.9, label="Pesos ±50 %")
ax2.axvline(0, color=RED, lw=1.2, ls="--")
ax2.text(
    -0.06,
    ax2.get_ylim()[1] * 0.62,
    "← ALT-1 deja\nde ganar",
    color=RED,
    fontsize=8,
    ha="right",
    va="top",
)
ax2.set_xlabel("Margen de ALT-1 sobre la siguiente alternativa")
ax2.set_ylabel("Corridas (de 10 000)")
ax2.set_title("b) Monte Carlo: pesos y notas inciertos", loc="left")
ax2.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "F07_sensibilidad.png")
plt.close(fig)


# --- 2. Distribución de latencias bajo carga ------------------------------------------
def latencies(path):
    with gzip.open(ROOT / path, "rt") as fh:
        return np.sort(np.array([json.loads(line)["ms"] for line in fh]))


l50 = latencies("evidencia/carga_postgresql_operaciones.jsonl.gz")
l200 = latencies("evidencia/carga_postgresql_200_operaciones.jsonl.gz")
fig, ax = plt.subplots(figsize=(9.2, 3.1))
for data, color, label in (
    (l50, NAVY, "50 sesiones (30 000 operaciones)"),
    (l200, ORANGE, "200 sesiones (120 000 operaciones)"),
):
    y = np.arange(1, len(data) + 1) / len(data)
    ax.plot(data, y * 100, color=color, lw=2, label=label)
    p95 = np.percentile(data, 95)
    ax.plot([p95], [95], "o", color=color, ms=5)
    ax.annotate(
        f"p95 = {p95:,.0f} ms".replace(",", "."),
        (p95, 95),
        xytext=(6, -12),
        textcoords="offset points",
        fontsize=8.5,
        color=color,
    )
ax.axvline(1000, color=NAVY, lw=1, ls=":")
ax.text(1010, 8, "umbral RNF-R02\n(50 sesiones): 1000 ms", fontsize=8, color=NAVY)
ax.axvline(1500, color=ORANGE, lw=1, ls=":")
ax.text(1510, 30, "objetivo comercial\n(200 sesiones): 1500 ms", fontsize=8, color=ORANGE)
ax.set_xlim(0, 3000)
ax.set_ylim(0, 101)
ax.set_xlabel("Tiempo de respuesta por operación (ms)")
ax.set_ylabel("Operaciones con tiempo ≤ x (%)")
ax.legend(frameon=False, loc="lower right", fontsize=8.5)
ax.grid(color="#E3E7EB", lw=0.8)
fig.tight_layout()
fig.savefig(OUT / "F08_latencias.png")
plt.close(fig)

# --- 3. Análisis operacional: rendimiento X(N) y cotas asintóticas ---------------------
d50 = json.loads((ROOT / "evidencia/demanda_cpu_50.json").read_text())
d200 = json.loads((ROOT / "evidencia/demanda_cpu_200.json").read_text())
c50 = json.loads((ROOT / "evidencia/carga_postgresql.json").read_text())
c200 = json.loads((ROOT / "evidencia/carga_postgresql_200.json").read_text())
cpus = d50["cpus"]
dmax = d50["demanda_total_ms"] / 1000 / cpus  # s por operación en el recurso CPU (C servidores)
N = np.linspace(1, 260, 300)
pacing = N / 1.0  # cada sesión emite como máximo 1 operación por segundo
xmax50 = 1 / dmax
xmax200 = d200["x_max_predicho_ops_s"]
fig, ax = plt.subplots(figsize=(9.2, 3.3))
ax.plot(N, pacing, color=GREY, lw=1.5, ls="--")
ax.text(70, 74, "cota de demanda: X ≤ N × 1 op/s", color="#55606B", fontsize=8, rotation=0)
ax.axhline(xmax50, color=NAVY, lw=1.5, ls="--")
ax.text(
    4,
    xmax50 + 4,
    f"cota de CPU con demanda medida a baja carga: {xmax50:.0f} op/s",
    color=NAVY,
    fontsize=8,
)
ax.axhline(xmax200, color=BLUE, lw=1, ls=":")
ax.text(
    4,
    xmax200 - 12,
    f"misma cota con la demanda medida en saturación: {xmax200:.0f} op/s",
    color=BLUE,
    fontsize=8,
)
pts = [
    (50, c50["operations"] / c50["wall_seconds"], "50 sesiones · 600 s"),
    (200, c200["operations"] / c200["wall_seconds"], "200 sesiones · 600 s"),
    (200, d200["rendimiento_ops_s"], "200 sesiones · 180 s (con muestreo de CPU)"),
]
for n, x, label in pts:
    ax.plot([n], [x], "o", color=ORANGE, ms=6, zorder=3)
ax.annotate(
    f"{pts[0][1]:.1f} op/s".replace(".", ","),
    (50, pts[0][1]),
    xytext=(8, -4),
    textcoords="offset points",
    fontsize=8.5,
    color=ORANGE,
)
ax.annotate(
    f"{pts[1][1]:.1f} y {pts[2][1]:.1f}\nop/s medidos".replace(".", ","),
    (200, pts[1][1]),
    xytext=(14, -34),
    textcoords="offset points",
    fontsize=8.5,
    color=ORANGE,
)
nstar = xmax50 * 1.0
ax.axvline(nstar, color=RED, lw=1, ls=":")
ax.text(nstar - 2, 20, f"N* ≈ {nstar:.0f} sesiones", color=RED, fontsize=8, ha="right")
ax.set_xlim(0, 260)
ax.set_ylim(0, 230)
ax.set_xlabel("Sesiones concurrentes N")
ax.set_ylabel("Rendimiento X (operaciones/s)")
ax.grid(color="#E3E7EB", lw=0.8)
fig.tight_layout()
fig.savefig(OUT / "F09_analisis_operacional.png")
plt.close(fig)

print(
    json.dumps(
        {
            "w_star": w_star,
            "score_wins": wins,
            "margin_min": float(margins.min()),
            "xmax50": xmax50,
        },
        indent=1,
    )
)

# --- 4. Diagrama de secuencia UML del flujo crítico -----------------------------------
actors = [
    ("Estudiante", 0.75),
    ("Navegador", 2.55),
    ("Vistas Django\n(views.py)", 4.6),
    ("Dominio\n(domain, riasec)", 6.85),
    ("PostgreSQL 17", 9.05),
]
X = {"Estudiante": 0.75, "Navegador": 2.55, "Vistas": 4.6, "Dominio": 6.85, "PostgreSQL": 9.05}
events = [
    ("msg", "Estudiante", "Navegador", "alias, clave, tramo, aviso"),
    ("msg", "Navegador", "Vistas", "POST /acceso/ (token CSRF)"),
    ("self", "Vistas", "límite de intentos (HMAC);\ntramo < 14 ⇒ rechazo"),
    ("open", "transaction.atomic"),
    ("msg", "Vistas", "PostgreSQL", "INSERT User, Process, ConsentRecord"),
    ("close",),
    ("ret", "Vistas", "Navegador", "302 / (panel propio; cookie __Host-, 30 min)"),
    ("msg", "Estudiante", "Navegador", "30 respuestas Mini-IP (0–4)"),
    ("msg", "Navegador", "Vistas", "POST /intereses/"),
    ("open", "transaction.atomic: el perfil nunca queda desactualizado"),
    ("msg", "Vistas", "Dominio", "save_riasec_progress(proceso, respuestas)"),
    ("self", "Dominio", "por ítem: N aleatorio (12 B);\nN‖C‖T = AES-GCM(K, N, m, AAD)"),
    ("msg", "Dominio", "PostgreSQL", "UPSERT InterestResponse × 30"),
    ("msg", "Dominio", "PostgreSQL", "UPSERT RiasecResult (Σ, 0–20)"),
    ("close",),
    ("ret", "Vistas", "Navegador", "302 /intereses/ (perfil RIASEC versionado)"),
    ("msg", "Estudiante", "Navegador", "prioriza y elige dos ofertas"),
    ("msg", "Navegador", "Vistas", "GET /comparar/"),
    ("msg", "Vistas", "Dominio", "compare(A, B, prioridades)"),
    ("msg", "Dominio", "PostgreSQL", "SELECT Offer, Datum"),
    ("self", "Dominio", "resta solo si unidad y período\ncoinciden; faltante = «sin dato»"),
    ("ret", "Vistas", "Navegador", "HTML: tabla factual y prioridades resaltadas"),
]
step = {"msg": 1.12, "ret": 1.12, "self": 1.5, "open": 0.85, "close": 0.5}
total = sum(step[e[0]] for e in events) + 1.6
fig, ax = plt.subplots(figsize=(9.6, total * 0.40))
ax.set_xlim(0, 10.1)
ax.set_ylim(0, total + 0.9)
ax.axis("off")
top = total + 0.35
for name, x in actors:
    dark = name != "Estudiante"
    ax.add_patch(
        plt.Rectangle(
            (x - 0.82, top - 0.45),
            1.64,
            0.95,
            fc="#223C6A" if dark else "white",
            ec="#223C6A",
            lw=1.2,
        )
    )
    ax.text(
        x,
        top + 0.02,
        name,
        ha="center",
        va="center",
        fontsize=8.8,
        color="white" if dark else "#223C6A",
        weight="bold",
    )
    ax.plot([x, x], [0.3, top - 0.45], color="#8A96A3", lw=0.9, ls=(0, (4, 3)))
y = top - 1.5
frame_top = None
for e in events:
    kind = e[0]
    if kind in ("msg", "ret"):
        _, a, b, text = e
        ret = kind == "ret"
        ax.annotate(
            "",
            xy=(X[b], y),
            xytext=(X[a], y),
            arrowprops=dict(
                arrowstyle="-|>" if ret else "->", lw=1.1, color="#223C6A", ls="--" if ret else "-"
            ),
        )
        ax.text(
            (X[a] + X[b]) / 2,
            y + 0.12,
            text,
            ha="center",
            va="bottom",
            fontsize=9,
            color="#223C6A",
            linespacing=1.1,
        )
    elif kind == "self":
        _, a, text = e
        x = X[a]
        ax.plot(
            [x, x + 0.35, x + 0.35, x + 0.05],
            [y + 0.25, y + 0.25, y - 0.25, y - 0.25],
            color="#223C6A",
            lw=1,
        )
        ax.annotate(
            "",
            xy=(x + 0.03, y - 0.25),
            xytext=(x + 0.2, y - 0.25),
            arrowprops=dict(arrowstyle="->", lw=1, color="#223C6A"),
        )
        ax.text(
            x + 0.48,
            y,
            text,
            ha="left",
            va="center",
            fontsize=8.6,
            color="#223C6A",
            linespacing=1.15,
        )
    elif kind == "open":
        frame_top, frame_label = y + 0.35, e[1]
        ax.text(
            3.55,
            frame_top - 0.08,
            frame_label,
            ha="left",
            va="top",
            fontsize=8.6,
            color=RED,
            weight="bold",
        )
        y -= step[kind] - 0.0
        continue
    elif kind == "close":
        bottom = y + 0.35
        ax.add_patch(
            plt.Rectangle((3.45, bottom), 6.6, frame_top - bottom, fc="none", ec=RED, lw=1)
        )
    y -= step[kind]
fig.savefig(OUT / "F06_secuencia.png")
plt.close(fig)
