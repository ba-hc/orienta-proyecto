"""Cálculos puros de afinidad RIASEC, sin dependencias de Django."""

from math import fsum, isfinite, sqrt


RIASEC = ("R", "I", "A", "S", "E", "C")


def pearson_affinity(profile, occupation_profile):
    """Retorna (r, None) o (None, motivo) si Pearson no es válido."""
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
