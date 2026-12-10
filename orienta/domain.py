"""Reglas del dominio: sin ranking ni inferencias psicométricas."""

import hashlib
import os
from decimal import Decimal
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from .models import InterestResponse, Process, RiasecResult
from .riasec import (
    INSTRUMENT_VERSION as RIASEC_INSTRUMENT_VERSION,
    SCORING_VERSION as RIASEC_SCORING_VERSION,
    RiasecValidationError,
    score_mini_ip,
    validate_partial_answers,
)

DIMENSIONS = [
    ("duracion", "Duración"),
    ("arancel", "Arancel anual"),
    ("empleabilidad", "Empleabilidad histórica"),
]
INTERESTS = [
    (
        "Investigar",
        "Me interesa observar fenómenos y buscar explicaciones.",
        "Me interesa analizar datos para responder preguntas.",
    ),
    (
        "Construir",
        "Me interesa diseñar y probar soluciones prácticas.",
        "Me interesa comprender cómo funcionan herramientas y sistemas.",
    ),
    (
        "Crear",
        "Me interesa expresar ideas mediante textos, imágenes o música.",
        "Me interesa proponer formas nuevas de comunicar una idea.",
    ),
    (
        "Acompañar",
        "Me interesa escuchar y apoyar el aprendizaje de otras personas.",
        "Me interesa colaborar para mejorar el bienestar de mi comunidad.",
    ),
    (
        "Organizar",
        "Me interesa planificar actividades y coordinar recursos.",
        "Me interesa revisar detalles y mantener información ordenada.",
    ),
    (
        "Participar",
        "Me interesa conversar y construir acuerdos con otras personas.",
        "Me interesa impulsar proyectos colectivos.",
    ),
]
ITEMS = [
    (i * 2 + j + 1, label, text)
    for i, (label, *texts) in enumerate(INTERESTS)
    for j, text in enumerate(texts)
]


def payload_keys() -> list[bytes]:
    """Clave vigente primero y luego las anteriores aún aceptadas para descifrar (rotación)."""
    return [settings.PAYLOAD_KEY, *getattr(settings, "PAYLOAD_KEYS_PREVIOUS", [])]


def _decrypt_with_rotation(blob: bytes, aad: bytes) -> bytes:
    from cryptography.exceptions import InvalidTag

    for key in payload_keys():
        try:
            return AESGCM(key).decrypt(blob[:12], blob[12:], aad)
        except InvalidTag:
            continue
    raise InvalidTag()


def encrypt_response(process_id, item, value):
    nonce = os.urandom(12)
    aad = f"{process_id}:{item}:ORIENTA-EXPLORA-1".encode()
    return nonce + AESGCM(settings.PAYLOAD_KEY).encrypt(nonce, str(value).encode(), aad)


def decrypt_response(response):
    blob = bytes(response.encrypted_value)
    aad = f"{response.process_id}:{response.item}:ORIENTA-EXPLORA-1".encode()
    value = int(_decrypt_with_rotation(blob, aad))
    if not 1 <= value <= 5:
        raise ValueError("Respuesta fuera de escala")
    return value


def summarize(values):
    if set(values) != set(range(1, 13)) or any(
        type(v) is not int or not 1 <= v <= 5 for v in values.values()
    ):
        raise ValueError("Completa los doce ítems con valores de 1 a 5.")
    return [
        {"label": label, "mean": (values[i * 2 + 1] + values[i * 2 + 2]) / 2}
        for i, (label, *_rest) in enumerate(INTERESTS)
    ]


def compare(offer_a, offer_b, priorities):
    if offer_a.pk == offer_b.pk:
        raise ValueError("Elige exactamente dos ofertas distintas.")
    maps = [{d.dimension: d for d in offer.data.all()} for offer in (offer_a, offer_b)]
    rows = []
    for key, label in DIMENSIONS:
        a, b = [m.get(key) for m in maps]
        missing = a is None or b is None or a.value is None or b.value is None
        compatible = (
            not missing
            and offer_a.cycle == offer_b.cycle
            and (a.unit, a.period) == (b.unit, b.period)
        )
        if missing:
            reason = "Falta información publicada. No se reemplaza por cero ni se infiere una diferencia."
        elif not compatible:
            reason = "Unidad, período o ciclo diferentes: estos datos no son homologables."
        else:
            delta = abs(Decimal(a.value) - Decimal(b.value))
            if delta == delta.to_integral_value():
                shown = f"{int(delta):,}".replace(",", ".")
            else:
                shown = f"{delta.normalize():f}".replace(".", ",")
            reason = (
                f"Diferencia factual: {shown} {a.unit} ({a.period}). "
                "Es un dato para conversar, sin veredicto."
            )
        rows.append(
            {"label": label, "priority": priorities.get(key), "a": a, "b": b, "reason": reason}
        )
    return rows


def encrypt_riasec_response(
    process_id, item: int, value: int, version: str = RIASEC_INSTRUMENT_VERSION
) -> bytes:
    if type(value) is not int or not (0 <= value <= 4):
        raise RiasecValidationError("Respuesta fuera de escala (0..4).")
    nonce = os.urandom(12)
    aad = f"{process_id}:{item}:{version}".encode()
    return nonce + AESGCM(settings.PAYLOAD_KEY).encrypt(nonce, str(value).encode(), aad)


def decrypt_riasec_response(
    response: InterestResponse, version: str = RIASEC_INSTRUMENT_VERSION
) -> int:
    blob = bytes(response.encrypted_value)
    aad = f"{response.process_id}:{response.item}:{version}".encode()
    value = int(_decrypt_with_rotation(blob, aad))
    if not (0 <= value <= 4):
        raise RiasecValidationError("Respuesta descifrada fuera de escala (0..4).")
    return value


def _compute_attempt_fingerprint(
    process_id, answers: dict[int, int], instrument_version: str, scoring_version: str
) -> str:
    canonical = "|".join(f"{k}:{answers[k]}" for k in sorted(answers))
    payload = f"{process_id}:{instrument_version}:{scoring_version}:{canonical}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@transaction.atomic
def save_riasec_progress(process: Process, partial_answers: dict[int, int]) -> int:
    """Guarda respuestas parciales (reanudación) sin calcular perfil hasta completar los 30 ítems."""
    locked = Process.objects.select_for_update().get(pk=process.pk)
    if locked.instrument_version == "ORIENTA-EXPLORA-1":
        if locked.responses.exists():
            raise RiasecValidationError(
                "El proceso histórico ORIENTA-EXPLORA-1 no puede sobrescribirse con respuestas Mini-IP."
            )
        locked.instrument_version = RIASEC_INSTRUMENT_VERSION
        locked.scoring_version = RIASEC_SCORING_VERSION
        locked.save(update_fields=["instrument_version", "scoring_version", "updated_at"])

    if locked.instrument_version != RIASEC_INSTRUMENT_VERSION:
        raise RiasecValidationError(f"Versión incompatible: {locked.instrument_version}")

    cleaned = validate_partial_answers(partial_answers)
    for item_id, val in cleaned.items():
        InterestResponse.objects.update_or_create(
            process=locked,
            item=item_id,
            defaults={
                "encrypted_value": encrypt_riasec_response(
                    locked.pk, item_id, val, locked.instrument_version
                )
            },
        )
    locked.save(update_fields=["updated_at"])
    return locked.responses.count()


@transaction.atomic
def finalize_riasec_attempt(process: Process, idempotency_key: str | None = None) -> RiasecResult:
    """Calcula y persiste el resultado RIASEC de forma idempotente solo si los 30 ítems están completos."""
    locked = Process.objects.select_for_update().get(pk=process.pk)
    if locked.instrument_version != RIASEC_INSTRUMENT_VERSION:
        raise RiasecValidationError(
            "Solo los procesos versionados como ONET-MINI-IP-ES-V1 pueden puntuarse con Mini-IP."
        )

    responses = list(locked.responses.all())
    answers = {r.item: decrypt_riasec_response(r, locked.instrument_version) for r in responses}
    scored = score_mini_ip(
        answers,
        instrument_version=locked.instrument_version,
        scoring_version=locked.scoring_version,
    )

    key = idempotency_key or _compute_attempt_fingerprint(
        locked.pk, answers, scored.instrument_version, scored.scoring_version
    )

    existing = RiasecResult.objects.select_for_update().filter(process=locked).first()
    if existing:
        if existing.idempotency_key == key:
            return existing
        # RF-12: el estudiante editó respuestas ya completas. El perfil se recalcula en la
        # misma transacción para que respuestas y resultado nunca queden desalineados.
        existing.instrument_version = scored.instrument_version
        existing.scoring_version = scored.scoring_version
        existing.idempotency_key = key
        existing.score_r = scored.scores["R"]
        existing.score_i = scored.scores["I"]
        existing.score_a = scored.scores["A"]
        existing.score_s = scored.scores["S"]
        existing.score_e = scored.scores["E"]
        existing.score_c = scored.scores["C"]
        existing.ties = [list(group) for group in scored.ties]
        existing.computed_at = timezone.now()
        existing.save()
        return existing

    return RiasecResult.objects.create(
        process=locked,
        instrument_version=scored.instrument_version,
        scoring_version=scored.scoring_version,
        idempotency_key=key,
        score_r=scored.scores["R"],
        score_i=scored.scores["I"],
        score_a=scored.scores["A"],
        score_s=scored.scores["S"],
        score_e=scored.scores["E"],
        score_c=scored.scores["C"],
        ties=[list(group) for group in scored.ties],
    )
