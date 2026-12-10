"""Rota la clave AES-256-GCM: recifra respuestas y secretos TOTP con la clave vigente.

Procedimiento (docs/operations/runbook.md): definir ORIENTA_PAYLOAD_KEY con la clave nueva y
ORIENTA_PAYLOAD_KEYS_PREVIOUS con la anterior, ejecutar con --aplicar y, al terminar sin
errores, retirar la clave anterior de la configuración.
"""

import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from orienta.domain import _decrypt_with_rotation
from orienta.models import InterestResponse, TOTPDevice


def _aad_for(response: InterestResponse) -> bytes:
    version = response.process.instrument_version
    return f"{response.process_id}:{response.item}:{version}".encode()


class Command(BaseCommand):
    help = "Recifra con la clave vigente lo cifrado con claves anteriores."

    def add_arguments(self, parser):
        parser.add_argument("--aplicar", action="store_true", help="Escribe los cambios.")

    def handle(self, *args, **options):
        if not settings.PAYLOAD_KEYS_PREVIOUS:
            raise CommandError("Define ORIENTA_PAYLOAD_KEYS_PREVIOUS con la clave anterior.")
        current = AESGCM(settings.PAYLOAD_KEY)
        responses = 0
        devices = 0
        with transaction.atomic():
            for response in InterestResponse.objects.select_related("process").select_for_update(
                of=("self",)
            ):
                aad = _aad_for(response)
                plain = _decrypt_with_rotation(bytes(response.encrypted_value), aad)
                nonce = os.urandom(12)
                response.encrypted_value = nonce + current.encrypt(nonce, plain, aad)
                response.save(update_fields=["encrypted_value"])
                responses += 1
            for device in TOTPDevice.objects.select_for_update():
                aad = f"totp:{device.user_id}".encode()
                plain = _decrypt_with_rotation(bytes(device.encrypted_secret), aad)
                nonce = os.urandom(12)
                device.encrypted_secret = nonce + current.encrypt(nonce, plain, aad)
                device.save(update_fields=["encrypted_secret"])
                devices += 1
            if not options["aplicar"]:
                transaction.set_rollback(True)
        mode = "Recifrado aplicado" if options["aplicar"] else "Validación en seco (revertida)"
        self.stdout.write(f"{mode}: {responses} respuestas y {devices} secretos TOTP.")
