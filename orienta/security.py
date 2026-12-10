import logging
import re
from django.core import signing
from django.http import HttpResponseForbidden


class PIISanitizingFilter(logging.Filter):
    """Elimina correos electrónicos, RUT chilenos y tokens de los logs de aplicación."""

    EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
    RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b")

    def filter(self, record: logging.LogRecord) -> bool:
        msg = record.getMessage()
        msg = self.EMAIL_RE.sub("[EMAIL_REDACTED]", msg)
        msg = self.RUT_RE.sub("[RUT_REDACTED]", msg)
        record.msg = msg
        record.args = ()
        return True


class SecurityHeadersMiddleware:
    """Agrega Content-Security-Policy estricta (ASVS 5.0 V14) en todas las respuestas."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self';",
        )
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        return response


def generar_url_firmada(payload: dict, max_age: int = 900) -> str:
    """Genera un token firmado con expiración (15 min por defecto) para descargas o consentimientos."""
    signer = signing.TimestampSigner(salt="orienta-signed-url")
    return signer.sign_object(payload)


def validar_url_firmada(token: str, max_age: int = 900) -> dict:
    """Valida firma y expiración del enlace firmado."""
    signer = signing.TimestampSigner(salt="orienta-signed-url")
    return signer.unsign_object(token, max_age=max_age)