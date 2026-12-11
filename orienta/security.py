"""Controles de privacidad y seguridad (ENG-02).

- Filtro de logs que elimina identificadores (correo, RUT, UUID, query strings).
- Limitación de intentos persistente y compartida entre procesos (base de datos), con
  claves seudonimizadas por HMAC: no se guarda la IP ni el alias en claro.
- TOTP (RFC 6238) para el segundo factor de cuentas con privilegios.
- Lápidas de supresión (tombstones) que se reaplican después de restaurar un respaldo.
- Enlaces firmados con caducidad.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import struct
import time
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.utils import timezone

logger = logging.getLogger("orienta")


# --------------------------------------------------------------------------- logs sin PII
class PIISanitizingFilter(logging.Filter):
    """Reescribe el mensaje del registro sin correos, RUT, UUID ni parámetros de consulta."""

    EMAIL_RE = re.compile(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]+")
    RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b")
    # UUID canónico (con guiones), como aparece en rutas /proceso/<uuid>/. El identificador de
    # correlación (32 hex sin guiones) se conserva: es lo que permite cruzar un reporte con el log.
    UUID_RE = re.compile(
        r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
    )
    QUERY_RE = re.compile(r"\?[^\s\"']*")
    # Los enlaces de invitación son credenciales de un solo uso.
    INVITE_RE = re.compile(r"/invitacion/[^/\s\"']+")

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # pragma: no cover - formato defectuoso: se registra igual
            message = str(record.msg)
        message = self.EMAIL_RE.sub("[correo]", message)
        message = self.RUT_RE.sub("[rut]", message)
        message = self.UUID_RE.sub("[id]", message)
        message = self.QUERY_RE.sub("?[consulta]", message)
        message = self.INVITE_RE.sub("/invitacion/[token]", message)
        record.msg = message
        record.args = ()
        # Las vistas de Django adjuntan la petición completa; no debe llegar a ningún handler.
        if hasattr(record, "request"):
            record.request = None
        return True


# ---------------------------------------------------------------- derivación de claves
def _derived_key(purpose: str) -> bytes:
    """Clave HMAC independiente por propósito, derivada de la clave de cifrado."""
    return hmac.new(settings.PAYLOAD_KEY, f"orienta:{purpose}".encode(), hashlib.sha256).digest()


def pseudonym(purpose: str, value: str) -> str:
    return hmac.new(_derived_key(purpose), value.encode(), hashlib.sha256).hexdigest()


def client_ip(request) -> str:
    """IP del cliente. Solo confía en X-Forwarded-For si el despliegue lo declara."""
    if getattr(settings, "ORIENTA_TRUST_X_FORWARDED_FOR", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


# ------------------------------------------------------------- limitación de intentos
def throttle_keys(request, alias: str) -> list[tuple[str, int]]:
    limits = settings.ORIENTA_THROTTLE
    keys = [(pseudonym("throttle-ip", client_ip(request)), limits["per_ip"])]
    if alias:
        keys.append((pseudonym("throttle-alias", alias.lower()), limits["per_alias"]))
    return keys


def is_throttled(request, alias: str) -> bool:
    from .models import ThrottleBucket

    window = timedelta(seconds=settings.ORIENTA_THROTTLE["window_seconds"])
    since = timezone.now() - window
    for key, limit in throttle_keys(request, alias):
        bucket = ThrottleBucket.objects.filter(key=key, window_start__gte=since).first()
        if bucket and bucket.count >= limit:
            return True
    return False


def register_failure(request, alias: str) -> None:
    from .models import ThrottleBucket

    window = timedelta(seconds=settings.ORIENTA_THROTTLE["window_seconds"])
    now = timezone.now()
    with transaction.atomic():
        for key, _limit in throttle_keys(request, alias):
            bucket, created = ThrottleBucket.objects.select_for_update().get_or_create(
                key=key, defaults={"window_start": now, "count": 1}
            )
            if created:
                continue
            if bucket.window_start < now - window:
                bucket.window_start, bucket.count = now, 1
            else:
                bucket.count += 1
            bucket.save(update_fields=["window_start", "count"])


def clear_failures(request, alias: str) -> None:
    from .models import ThrottleBucket

    alias_key = pseudonym("throttle-alias", alias.lower())
    ThrottleBucket.objects.filter(key=alias_key).delete()


# ------------------------------------------------- límite de intentos del segundo factor
# Un código TOTP de 6 dígitos aceptado en ±1 paso acierta al azar con probabilidad 3/10^6
# por intento. Sin límite, quien conoce la contraseña lo adivina en horas. Se aplican dos
# ventanas por usuario: 5 fallos en 15 minutos y 100 en 30 días (NIST SP 800-63B §5.2.2).
MFA_LIMITS = (("mfa-15m", timedelta(minutes=15), 5), ("mfa-30d", timedelta(days=30), 100))


def mfa_locked(user_id) -> bool:
    from .models import ThrottleBucket

    now = timezone.now()
    for purpose, window, limit in MFA_LIMITS:
        bucket = ThrottleBucket.objects.filter(
            key=pseudonym(purpose, str(user_id)), window_start__gte=now - window
        ).first()
        if bucket and bucket.count >= limit:
            return True
    return False


def register_mfa_failure(user_id) -> None:
    from .models import ThrottleBucket

    now = timezone.now()
    with transaction.atomic():
        for purpose, window, _limit in MFA_LIMITS:
            bucket, created = ThrottleBucket.objects.select_for_update().get_or_create(
                key=pseudonym(purpose, str(user_id)), defaults={"window_start": now, "count": 1}
            )
            if created:
                continue
            if bucket.window_start < now - window:
                bucket.window_start, bucket.count = now, 1
            else:
                bucket.count += 1
            bucket.save(update_fields=["window_start", "count"])


def clear_mfa_failures(user_id) -> None:
    from .models import ThrottleBucket

    keys = [pseudonym(purpose, str(user_id)) for purpose, _w, _l in MFA_LIMITS]
    ThrottleBucket.objects.filter(key__in=keys).delete()


# ------------------------------------------------------------------------ TOTP (MFA)
TOTP_STEP = 30
TOTP_DIGITS = 6


def new_totp_secret() -> str:
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _b32decode(secret: str) -> bytes:
    return base64.b32decode(secret + "=" * (-len(secret) % 8), casefold=True)


def totp_at(secret: str, counter: int) -> str:
    digest = hmac.new(_b32decode(secret), struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return str(code % (10**TOTP_DIGITS)).zfill(TOTP_DIGITS)


def verify_totp(secret: str, code: str, last_counter: int | None = None, now: float | None = None):
    """Devuelve el contador aceptado o None. Tolera ±1 paso y rechaza reutilización."""
    code = (code or "").strip().replace(" ", "")
    if not code.isdigit() or len(code) != TOTP_DIGITS:
        return None
    current = int((now if now is not None else time.time()) // TOTP_STEP)
    for counter in (current - 1, current, current + 1):
        if last_counter is not None and counter <= last_counter:
            continue
        if hmac.compare_digest(totp_at(secret, counter), code):
            return counter
    return None


def provisioning_uri(secret: str, account: str, issuer: str = "Orienta") -> str:
    label = quote(f"{issuer}:{account}")
    return f"otpauth://totp/{label}?secret={secret}&issuer={quote(issuer)}&digits=6&period=30"


def encrypt_secret(user_id: int, secret: str) -> bytes:
    nonce = os.urandom(12)
    aad = f"totp:{user_id}".encode()
    return nonce + AESGCM(settings.PAYLOAD_KEY).encrypt(nonce, secret.encode(), aad)


def decrypt_secret(user_id: int, blob: bytes) -> str:
    from .domain import payload_keys

    blob = bytes(blob)
    aad = f"totp:{user_id}".encode()
    last_error = None
    for key in payload_keys():
        try:
            return AESGCM(key).decrypt(blob[:12], blob[12:], aad).decode()
        except Exception as error:  # InvalidTag con una clave anterior
            last_error = error
    raise last_error  # type: ignore[misc]


MFA_SESSION_KEY = "orienta_mfa_ok"


def requires_mfa(user) -> bool:
    """Toda cuenta con privilegios (staff o rol institucional) necesita segundo factor."""
    if not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    memberships = getattr(user, "memberships", None)
    return bool(memberships is not None and memberships.exists())


# ------------------------------------------------------------- lápidas de supresión
def _tombstone_log() -> Path | None:
    path = getattr(settings, "ORIENTA_TOMBSTONE_LOG", None)
    return Path(path) if path else None


def record_tombstone(user) -> str:
    """Registra la supresión con un seudónimo estable, en BD y en el registro externo."""
    from .models import DeletionTombstone

    subject = pseudonym("tombstone", f"user:{user.pk}")
    DeletionTombstone.objects.get_or_create(subject=subject)
    path = _tombstone_log()
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(
                json.dumps({"subject": subject, "deleted_at": timezone.now().isoformat()}) + "\n"
            )
    return subject


def tombstone_subjects() -> set[str]:
    from .models import DeletionTombstone

    subjects = set(DeletionTombstone.objects.values_list("subject", flat=True))
    path = _tombstone_log()
    if path and path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                subjects.add(json.loads(line)["subject"])
    return subjects


# -------------------------------------------------------------------- enlaces firmados
def sign_link(payload: dict, salt: str = "orienta-enlace") -> str:
    return signing.TimestampSigner(salt=salt).sign_object(payload)


def read_link(token: str, max_age: int = 900, salt: str = "orienta-enlace") -> dict:
    """Lanza signing.BadSignature o signing.SignatureExpired si no es válido."""
    return signing.TimestampSigner(salt=salt).unsign_object(token, max_age=max_age)
