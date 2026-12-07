"""Simulación sintética reproducible del motor RIASEC-SUM-V1 (sin datos reales)."""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from orienta.riasec import DIMENSIONS, ITEM_DIMENSIONS, score_mini_ip  # noqa: E402


def generate_uniform_answers(rng: random.Random) -> dict[int, int]:
    return {item_id: rng.randint(0, 4) for item_id in range(1, 31)}


def generate_dominant_dimension_answers(rng: random.Random, target_dim: str) -> dict[int, int]:
    answers: dict[int, int] = {}
    for item_id in range(1, 31):
        if ITEM_DIMENSIONS[item_id] == target_dim:
            answers[item_id] = rng.randint(3, 4)
        else:
            answers[item_id] = rng.randint(0, 2)
    return answers


def run_simulation(n_profiles: int, seed: int) -> None:
    rng = random.Random(seed)

    any_tie = 0
    top1_tie = 0
    dim_totals = {dim: 0 for dim in DIMENSIONS}

    for _ in range(n_profiles):
        result = score_mini_ip(generate_uniform_answers(rng))
        for dim in DIMENSIONS:
            dim_totals[dim] += result.scores[dim]
        if result.ties:
            any_tie += 1
            top_score = result.ordered_scales[0][1]
            tied_dims_at_top = [
                dim for group in result.ties for dim in group if result.scores[dim] == top_score
            ]
            if len(tied_dims_at_top) > 1:
                top1_tie += 1

    print(f"[SINTÉTICO - NO EMPÍRICO] Semilla={seed}, N={n_profiles} perfiles uniformes (0..4)")
    means = {dim: round(dim_totals[dim] / n_profiles, 3) for dim in DIMENSIONS}
    print(f"Medias por dimensión (rango teórico 0..20): {means}")
    print(f"Perfiles con algún empate: {any_tie}/{n_profiles} ({any_tie / n_profiles:.2%})")
    print(
        f"Perfiles con empate en el 1er lugar: {top1_tie}/{n_profiles} ({top1_tie / n_profiles:.2%})"
    )

    dominant_sample = score_mini_ip(generate_dominant_dimension_answers(rng, "I"))
    print(f"Ejemplo perfil sintético dominante en 'I': {dominant_sample.ordered_scales}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulación sintética RIASEC-SUM-V1.")
    parser.add_argument("--n", type=int, default=5000, help="Cantidad de perfiles sintéticos.")
    parser.add_argument("--seed", type=int, default=42, help="Semilla aleatoria reproducible.")
    args = parser.parse_args()
    run_simulation(n_profiles=args.n, seed=args.seed)


if __name__ == "__main__":
    main()
