"""Reglas técnicas de comparación, independientes del renderizado."""
import json
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings

FIELDS = [("duracion", "Duración"), ("arancel", "Arancel anual"), ("empleabilidad", "Empleabilidad histórica")]


def encrypt_payload(process_id, payload):
    nonce = os.urandom(12)
    plaintext = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
    return nonce + AESGCM(settings.PAYLOAD_KEY).encrypt(nonce, plaintext, str(process_id).encode())


def decrypt_payload(process):
    ciphertext = bytes(process.encrypted_payload)
    value = AESGCM(settings.PAYLOAD_KEY).decrypt(ciphertext[:12], ciphertext[12:], str(process.id).encode())
    return json.loads(value)


def initial_state():
    return {"instrument_version": "SINTETICO-TECNICO-1", "responses": {}, "priority": "duracion", "saved": [], "pair": []}


def compare(a, b, priority):
    if a.code == b.code:
        raise ValueError("Elige exactamente dos ofertas distintas.")
    rows = []
    for key, label in FIELDS:
        av, bv = a.attributes.get(key, {}), b.attributes.get(key, {})
        a_missing, b_missing = av.get("value") is None, bv.get("value") is None
        compatible = a.cycle == b.cycle and av.get("unit") == bv.get("unit") and av.get("period") == bv.get("period")
        if a_missing or b_missing:
            reason = "Falta información: no se reemplaza por cero ni se calcula diferencia."
        elif not compatible:
            reason = "Datos no homologables: revisar unidad, período o ciclo antes de comparar."
        else:
            difference = abs(av["value"] - bv["value"])
            reason = f"Diferencia factual: {difference:g} {av['unit']}. No expresa conveniencia personal."
        rows.append({"label": label, "a": "No disponible" if a_missing else f"{av['value']:g} {av['unit']}",
                     "b": "No disponible" if b_missing else f"{bv['value']:g} {bv['unit']}",
                     "priority": priority == key, "reason": reason})
    return rows
