"""Servicio puro y determinista de scoring para O*NET® Interest Profiler™ Mini-IP."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from math import fsum, isfinite, sqrt
from pathlib import Path

INSTRUMENT_VERSION = "ONET-MINI-IP-ES-V1"
SCORING_VERSION = "RIASEC-SUM-V1"
EXPECTED_SHA256 = "a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e"

DIMENSIONS: tuple[str, ...] = ("R", "I", "A", "S", "E", "C")
# Alias usado por DATA-02 (afinidad carrera-ocupación).
RIASEC = DIMENSIONS
DIMENSION_LABELS: dict[str, str] = {
    "R": "Realista",
    "I": "Investigador",
    "A": "Artístico",
    "S": "Social",
    "E": "Emprendedor",
    "C": "Convencional",
}

SCALE_LABELS: dict[int, str] = {
    0: "Me disgusta mucho",
    1: "Me disgusta",
    2: "No estoy seguro",
    3: "Me gusta",
    4: "Me gusta mucho",
}

# Clave oficial O*NET Mini-IP (30 ítems en ciclo estricto R-I-A-S-E-C)
ITEM_DIMENSIONS: dict[int, str] = {
    item_id: DIMENSIONS[(item_id - 1) % 6] for item_id in range(1, 31)
}
EXPECTED_ITEMS: frozenset[int] = frozenset(range(1, 31))


class RiasecValidationError(ValueError):
    """Error determinista cuando las respuestas no cumplen las reglas del instrumento."""


@dataclass(frozen=True)
class RiasecScoreResult:
    instrument_version: str
    scoring_version: str
    scores: dict[str, int]
    ordered_scales: tuple[tuple[str, int], ...]
    ties: tuple[tuple[str, ...], ...]

    def to_dict(self) -> dict:
        return {
            "instrument_version": self.instrument_version,
            "scoring_version": self.scoring_version,
            "scores": dict(self.scores),
            "ordered_scales": [
                {"dimension": dim, "label": DIMENSION_LABELS[dim], "score": score}
                for dim, score in self.ordered_scales
            ],
            "ties": [list(group) for group in self.ties],
        }


def load_official_items(base_dir: Path | None = None) -> list[dict]:
    """Carga y verifica integridad SHA-256 del artefacto oficial Mini-IP en español."""
    root = base_dir or Path(__file__).resolve().parent.parent
    artifact_path = root / "data" / "instrumento_mini_ip_es_v1.json"
    # El hash se calcula sobre LF: un checkout con CRLF (Windows) no debe romper la verificación.
    raw_bytes = artifact_path.read_bytes().replace(b"\r\n", b"\n")
    digest = hashlib.sha256(raw_bytes).hexdigest()
    if digest != EXPECTED_SHA256:
        raise RuntimeError(
            f"Integridad comprometida en {artifact_path.name}: SHA-256 esperado {EXPECTED_SHA256}, obtenido {digest}."
        )
    payload = json.loads(raw_bytes.decode("utf-8"))
    items = payload["items"]
    if len(items) != 30:
        raise RuntimeError("El artefacto oficial debe contener exactamente 30 ítems.")
    for item in items:
        expected_dim = ITEM_DIMENSIONS[item["id"]]
        if item["dimension"] != expected_dim:
            raise RuntimeError(
                f"Clave inconsistente en ítem {item['id']}: esperado {expected_dim}, obtenido {item['dimension']}."
            )
    return items


def validate_partial_answers(answers: Mapping[int, int]) -> dict[int, int]:
    """Valida un subconjunto (0 a 30 ítems) para guardado parcial y reanudación."""
    if not isinstance(answers, Mapping):
        raise RiasecValidationError("Las respuestas deben entregarse como un mapeo ítem -> valor.")
    cleaned: dict[int, int] = {}
    for raw_item, raw_val in answers.items():
        if type(raw_item) is not int or raw_item not in EXPECTED_ITEMS:
            raise RiasecValidationError(f"Identificador de ítem inválido: {raw_item!r}.")
        if type(raw_val) is not int or not (0 <= raw_val <= 4):
            raise RiasecValidationError(
                f"Valor fuera de escala Likert (0..4) en ítem {raw_item}: {raw_val!r}."
            )
        cleaned[raw_item] = raw_val
    return cleaned


def score_mini_ip(
    answers: Mapping[int, int],
    *,
    instrument_version: str = INSTRUMENT_VERSION,
    scoring_version: str = SCORING_VERSION,
) -> RiasecScoreResult:
    """Calcula de forma pura y determinista los puntajes RIASEC (0..20 por dimensión)."""
    if instrument_version != INSTRUMENT_VERSION:
        raise RiasecValidationError(f"Versión de instrumento no soportada: {instrument_version!r}.")
    if scoring_version != SCORING_VERSION:
        raise RiasecValidationError(f"Versión de scoring no soportada: {scoring_version!r}.")

    cleaned = validate_partial_answers(answers)
    missing = sorted(EXPECTED_ITEMS - set(cleaned.keys()))
    if missing:
        raise RiasecValidationError(
            f"Cuestionario incompleto: faltan {len(missing)} ítems ({missing[:5]}...)."
            if len(missing) > 5
            else f"Cuestionario incompleto: faltan los ítems {missing}."
        )

    totals: dict[str, int] = {dim: 0 for dim in DIMENSIONS}
    for item_id in range(1, 31):
        totals[ITEM_DIMENSIONS[item_id]] += cleaned[item_id]

    # Orden determinista: mayor puntaje primero; ante empate conserva orden canónico R-I-A-S-E-C
    ordered = tuple(
        sorted(
            ((dim, totals[dim]) for dim in DIMENSIONS),
            key=lambda pair: (-pair[1], DIMENSIONS.index(pair[0])),
        )
    )

    by_score: dict[int, list[str]] = {}
    for dim in DIMENSIONS:
        by_score.setdefault(totals[dim], []).append(dim)
    ties = tuple(
        tuple(group) for score, group in sorted(by_score.items(), reverse=True) if len(group) > 1
    )

    return RiasecScoreResult(
        instrument_version=instrument_version,
        scoring_version=scoring_version,
        scores=totals,
        ordered_scales=ordered,
        ties=ties,
    )


def pearson_affinity(profile, occupation_profile):
    """Afinidad RIASEC por Pearson (DATA-02). Retorna (r, None) o (None, motivo)."""
    if not isinstance(profile, dict) or not isinstance(occupation_profile, dict):
        return None, "Se requieren dos perfiles RIASEC explícitos."
    if set(profile) != set(RIASEC) or set(occupation_profile) != set(RIASEC):
        return None, "Faltan dimensiones RIASEC; no se calcula afinidad."

    if any(
        isinstance(value, bool)
        for value in list(profile.values()) + list(occupation_profile.values())
    ):
        return None, "Los perfiles contienen valores no numéricos."
    try:
        x = [float(profile[key]) for key in RIASEC]
        y = [float(occupation_profile[key]) for key in RIASEC]
    except (TypeError, ValueError, OverflowError):
        return None, "Los perfiles contienen valores no numéricos."
    if not all(isfinite(value) for value in x + y):
        return None, "Los perfiles contienen valores no finitos."

    mean_x = fsum(x) / len(x)
    mean_y = fsum(y) / len(y)
    centered_x = [value - mean_x for value in x]
    centered_y = [value - mean_y for value in y]
    sum_x = fsum(value * value for value in centered_x)
    sum_y = fsum(value * value for value in centered_y)
    if sum_x == 0 or sum_y == 0:
        return None, "Perfil plano: la correlación de Pearson no está definida."

    score = fsum(a * b for a, b in zip(centered_x, centered_y)) / sqrt(sum_x * sum_y)
    return max(-1.0, min(1.0, score)), None
