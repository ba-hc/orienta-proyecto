"""ACA-02: sensibilidad de la matriz ponderada E2 (ALT-1 monolito, ALT-2 separado, ALT-3 proveedor).

Lee docs/antecedentes/Matriz_Decision_E2.csv sin modificarla y calcula:
1. puntajes base; 2. variación de cada peso en ±10 puntos (resto renormalizado);
3. peso mínimo de cada criterio que haría ganar a otra alternativa;
4. Monte Carlo (semilla fija) con pesos perturbados ±50 %.
"""

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = list(
    csv.DictReader((ROOT / "docs/antecedentes/Matriz_Decision_E2.csv").open(encoding="utf-8"))
)
criteria = [r["id"] for r in rows]
weights = {r["id"]: float(r["peso"]) for r in rows}
scores = {alt: {r["id"]: float(r[alt]) for r in rows} for alt in ("ALT1", "ALT2", "ALT3")}


def total(w):
    norm = sum(w.values())
    return {alt: round(sum(w[c] * s[c] for c in criteria) / norm, 4) for alt, s in scores.items()}


def shifted(base, criterion, delta):
    w = dict(base)
    new = max(0.0, w[criterion] + delta)
    rest = sum(v for k, v in w.items() if k != criterion)
    factor = (100 - new) / rest
    return {k: (new if k == criterion else v * factor) for k, v in w.items()}


base = total(weights)
one_way = []
for c in criteria:
    for delta in (-10, 10):
        t = total(shifted(weights, c, delta))
        one_way.append({"criterio": c, "delta": delta, **t, "gana": max(t, key=t.get)})

thresholds = {}
for c in criteria:
    found = None
    for w in range(0, 101):
        t = total(shifted(weights, c, w - weights[c]))
        winner = max(t, key=t.get)
        if winner != "ALT1":
            found = {"peso": w, "gana": winner}
            break
    thresholds[c] = found

rng = random.Random(20261210)
wins = {"ALT1": 0, "ALT2": 0, "ALT3": 0}
runs = 10000
for _ in range(runs):
    w = {c: weights[c] * rng.uniform(0.5, 1.5) for c in criteria}
    t = total(w)
    wins[max(t, key=t.get)] += 1

report = {
    "fuente": "docs/antecedentes/Matriz_Decision_E2.csv",
    "pesos": weights,
    "puntajes_base": base,
    "variacion_un_criterio": one_way,
    "umbral_para_cambiar_ganador": thresholds,
    "monte_carlo": {
        "corridas": runs,
        "semilla": 20261210,
        "perturbacion": "±50 % por peso",
        "gana": wins,
    },
}
(ROOT / "evidencia/sensibilidad_matriz.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps({"base": base, "umbrales": thresholds, "monte_carlo": wins}, ensure_ascii=False))
