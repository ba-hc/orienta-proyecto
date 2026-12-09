"""Importadores offline y trazables para DATA-02; no realizan solicitudes HTTP."""

import hashlib
import json
import math
import re
from datetime import date
from urllib.parse import urlparse

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    Career,
    CareerOccupationMapping,
    MappingOffer,
    Occupation,
    OccupationDatasetRelease,
    OccupationFamily,
    OccupationFamilyMembership,
    OccupationProfileScore,
    Offer,
)


def _valid_https(value):
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.hostname)


def normalized_snapshot_hash(payload):
    """Hash estable del JSON normalizado, sin la opción operativa activate."""
    normalized = {key: value for key, value in payload.items() if key != "activate"}
    canonical = json.dumps(
        normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def validate_occupation_snapshot(payload, source_bytes):
    if not isinstance(source_bytes, (bytes, bytearray)) or not source_bytes:
        raise ValidationError("El archivo fuente O*NET está vacío o no es binario.")
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise ValidationError("Esquema de snapshot ocupacional inválido.")
    release = payload.get("release")
    if not isinstance(release, dict):
        raise ValidationError("Faltan metadatos de versión/licencia.")

    required = (
        "provider",
        "version",
        "source_url",
        "license_name",
        "license_url",
        "retrieved_on",
        "sha256",
    )
    if any(not release.get(key) for key in required):
        raise ValidationError("La versión requiere fuente, licencia, fecha y SHA-256.")
    if any(not isinstance(release.get(key), str) for key in required):
        raise ValidationError("Los metadatos de versión deben ser texto.")
    if (
        len(release["license_name"]) > 180
        or len(release["source_url"]) > 700
        or len(release["license_url"]) > 700
    ):
        raise ValidationError("Los metadatos de fuente o licencia exceden el largo permitido.")
    if (
        release["provider"] != "O*NET"
        or not isinstance(release["version"], str)
        or not 1 <= len(release["version"]) <= 40
    ):
        raise ValidationError("El proveedor debe ser O*NET y la versión debe ser válida.")
    source_host = urlparse(release["source_url"]).hostname or ""
    if (
        not _valid_https(release["source_url"])
        or not (source_host == "onetcenter.org" or source_host.endswith(".onetcenter.org"))
        or not _valid_https(release["license_url"])
    ):
        raise ValidationError("La fuente debe ser O*NET oficial y la licencia debe usar HTTPS.")
    try:
        date.fromisoformat(release["retrieved_on"])
    except (TypeError, ValueError) as error:
        raise ValidationError("Fecha de descarga inválida.") from error

    actual_hash = hashlib.sha256(source_bytes).hexdigest()
    if not re.fullmatch(r"[0-9a-f]{64}", release["sha256"]) or actual_hash != release["sha256"]:
        raise ValidationError("El SHA-256 no coincide con el archivo fuente.")

    for key in ("families", "occupations", "memberships", "profiles"):
        if not isinstance(payload.get(key, []), list):
            raise ValidationError(f"'{key}' debe ser una lista.")
    if not payload.get("families") or not payload.get("occupations"):
        raise ValidationError("El snapshot debe incluir familias y ocupaciones.")

    family_codes = set()
    for row in payload["families"]:
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("code"), str)
            or not row["code"].strip()
            or not isinstance(row.get("title"), str)
            or not row["title"].strip()
            or len(row["code"]) > 30
            or len(row["title"]) > 180
            or not isinstance(row.get("description", ""), str)
        ):
            raise ValidationError("Familia con código o título inválido.")
        if row["code"] in family_codes:
            raise ValidationError("Código de familia duplicado.")
        family_codes.add(row["code"])

    occupation_codes = set()
    for row in payload["occupations"]:
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("code"), str)
            or not row["code"].strip()
            or not isinstance(row.get("title"), str)
            or not row["title"].strip()
            or len(row["code"]) > 30
            or len(row["title"]) > 220
            or not isinstance(row.get("description", ""), str)
        ):
            raise ValidationError("Ocupación con código o título inválido.")
        if row["code"] in occupation_codes:
            raise ValidationError("Código de ocupación duplicado.")
        occupation_codes.add(row["code"])

    membership_keys = set()
    for row in payload.get("memberships", []):
        if (
            not isinstance(row, dict)
            or row.get("occupation_code") not in occupation_codes
            or row.get("family_code") not in family_codes
        ):
            raise ValidationError("Relación ocupación-familia inválida o inexistente.")
        key = (row["occupation_code"], row["family_code"])
        if key in membership_keys:
            raise ValidationError("Relación ocupación-familia duplicada.")
        membership_keys.add(key)
    return release


@transaction.atomic
def import_occupation_snapshot(payload, source_bytes):
    """Importa un JSON normalizado y opcionalmente activa su versión."""
    release_data = validate_occupation_snapshot(payload, source_bytes)
    normalized_hash = normalized_snapshot_hash(payload)
    release, created = OccupationDatasetRelease.objects.get_or_create(
        provider=release_data["provider"],
        version=release_data["version"],
        sha256=release_data["sha256"],
        defaults={
            "source_url": release_data["source_url"],
            "license_name": release_data["license_name"],
            "license_url": release_data["license_url"],
            "retrieved_on": release_data["retrieved_on"],
            "normalized_sha256": normalized_hash,
        },
    )
    if not created:
        expected = {
            "source_url": release_data["source_url"],
            "license_name": release_data["license_name"],
            "license_url": release_data["license_url"],
            "retrieved_on": date.fromisoformat(release_data["retrieved_on"]),
            "normalized_sha256": normalized_hash,
        }
        if any(getattr(release, key) != value for key, value in expected.items()):
            raise ValidationError(
                "Los metadatos o el JSON normalizado no coinciden con la versión registrada."
            )

    for row in payload.get("families", []):
        if not isinstance(row, dict) or not row.get("code") or not row.get("title"):
            raise ValidationError("Familia sin código o título.")
        OccupationFamily.objects.update_or_create(
            release=release,
            code=str(row["code"]),
            defaults={"title": row["title"], "description": row.get("description", "")},
        )

    for row in payload.get("occupations", []):
        if not isinstance(row, dict) or not row.get("code") or not row.get("title"):
            raise ValidationError("Ocupación sin código o título.")
        Occupation.objects.update_or_create(
            release=release,
            code=str(row["code"]),
            defaults={"title": row["title"], "description": row.get("description", "")},
        )

    for row in payload.get("memberships", []):
        if (
            not isinstance(row, dict)
            or not row.get("occupation_code")
            or not row.get("family_code")
        ):
            raise ValidationError("Relación ocupación-familia inválida.")
        occupation = Occupation.objects.get(release=release, code=str(row["occupation_code"]))
        family = OccupationFamily.objects.get(release=release, code=str(row["family_code"]))
        OccupationFamilyMembership.objects.get_or_create(occupation=occupation, family=family)

    seen_scores = set()
    for row in payload.get("profiles", []):
        if not isinstance(row, dict) or not row.get("occupation_code"):
            raise ValidationError("Fila de perfil ocupacional inválida.")
        occupation = Occupation.objects.get(release=release, code=str(row["occupation_code"]))
        dimension = row.get("dimension")
        key = (occupation.pk, dimension)
        if key in seen_scores:
            raise ValidationError("Dimensión RIASEC duplicada para una ocupación.")
        seen_scores.add(key)
        if dimension not in {"R", "I", "A", "S", "E", "C"}:
            raise ValidationError("Dimensión RIASEC inválida.")
        if (
            not _valid_https(row.get("source_url"))
            or not isinstance(row.get("source_reference"), str)
            or not row["source_reference"].strip()
            or len(row["source_url"]) > 700
            or len(row["source_reference"]) > 180
        ):
            raise ValidationError("Cada puntuación necesita fuente y referencia.")
        if isinstance(row.get("value"), bool):
            raise ValidationError("La puntuación ocupacional no puede ser booleana.")
        try:
            value = float(row["value"])
        except (KeyError, TypeError, ValueError, OverflowError) as error:
            raise ValidationError("Puntuación ocupacional no numérica.") from error
        if not math.isfinite(value):
            raise ValidationError("La puntuación ocupacional debe ser finita.")
        OccupationProfileScore.objects.update_or_create(
            occupation=occupation,
            dimension=dimension,
            defaults={
                "value": row["value"],
                "source_url": row["source_url"],
                "source_reference": row["source_reference"],
            },
        )

    activate = payload.get("activate", False)
    if type(activate) is not bool:
        raise ValidationError("'activate' debe ser booleano.")
    if activate:
        OccupationDatasetRelease.objects.filter(provider=release.provider).exclude(
            pk=release.pk
        ).update(is_current=False)
        if not release.is_current:
            release.is_current = True
            release.save(update_fields=["is_current"])
    return release


@transaction.atomic
def import_mapping_proposals(payload, created_by=None):
    """Carga mappings pendientes. No publica ni sustituye propuestas existentes."""
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise ValidationError("Esquema de correspondencias inválido.")
    rows = payload.get("mappings")
    if not isinstance(rows, list) or not rows:
        raise ValidationError("El archivo debe contener propuestas de correspondencia.")

    release = OccupationDatasetRelease.objects.filter(provider="O*NET", is_current=True).first()
    if release is None:
        raise ValidationError("Primero debe importarse y activar una versión O*NET.")

    created = 0
    for row in rows:
        required = (
            "career",
            "occupation_code",
            "rationale",
            "evidence_url",
            "evidence_title",
            "evidence_reference",
            "confidence",
        )
        if (
            not isinstance(row, dict)
            or any(not row.get(key) for key in required)
            or not isinstance(row.get("rationale"), str)
            or not row["rationale"].strip()
            or not isinstance(row.get("career"), str)
            or not isinstance(row.get("occupation_code"), str)
            or not isinstance(row.get("rationale"), str)
            or not isinstance(row.get("evidence_url"), str)
            or not isinstance(row.get("evidence_title"), str)
            or not isinstance(row.get("evidence_reference"), str)
            or len(row.get("evidence_title", "")) > 220
            or len(row.get("evidence_reference", "")) > 180
            or len(row.get("evidence_url", "")) > 700
            or len(row.get("career", "")) > 180
            or len(row.get("occupation_code", "")) > 30
            or not isinstance(row.get("confidence"), str)
        ):
            raise ValidationError("Cada mapping requiere justificación y evidencia.")
        if not _valid_https(row["evidence_url"]):
            raise ValidationError("La evidencia debe usar HTTPS.")
        if row["confidence"] not in {"high", "medium", "low"}:
            raise ValidationError("Nivel de confianza inválido.")

        try:
            career = Career.objects.get(name=row["career"])
        except Career.DoesNotExist as error:
            raise ValidationError(f"No existe la carrera '{row['career']}'.") from error
        try:
            occupation = Occupation.objects.get(release=release, code=row["occupation_code"])
        except Occupation.DoesNotExist as error:
            raise ValidationError(
                f"El código {row['occupation_code']} no existe en la versión O*NET vigente."
            ) from error
        offer_codes = row.get("offer_codes", [])
        if not isinstance(offer_codes, list) or any(
            not isinstance(item, dict)
            or not isinstance(item.get("code"), str)
            or not item.get("code")
            or len(item.get("code", "")) > 20
            or type(item.get("cycle")) is not int
            for item in offer_codes
        ):
            raise ValidationError("'offer_codes' debe contener objetos con código y ciclo.")
        requested_offers = {(item["code"], item["cycle"]) for item in offer_codes}
        if len(requested_offers) != len(offer_codes):
            raise ValidationError("La lista de ofertas contiene duplicados.")

        mapping, was_created = CareerOccupationMapping.objects.get_or_create(
            career=career,
            occupation=occupation,
            defaults={
                "rationale": row["rationale"],
                "evidence_url": row["evidence_url"],
                "evidence_title": row["evidence_title"],
                "evidence_reference": row["evidence_reference"],
                "confidence": row["confidence"],
                "created_by": created_by,
                "status": "pending",
            },
        )
        if not was_created:
            expected = (
                mapping.rationale,
                mapping.evidence_url,
                mapping.evidence_title,
                mapping.evidence_reference,
                mapping.confidence,
            )
            supplied = (
                row["rationale"],
                row["evidence_url"],
                row["evidence_title"],
                row["evidence_reference"],
                row["confidence"],
            )
            if expected != supplied:
                raise ValidationError("La propuesta ya existe con otros datos; no se sobrescribe.")
            if mapping.status != "pending":
                existing_offers = set(
                    mapping.offer_links.values_list("offer__code", "offer__cycle")
                )
                if requested_offers != existing_offers:
                    raise ValidationError(
                        "No se pueden cambiar las ofertas de una correspondencia revisada."
                    )
                continue

        for offer_data in offer_codes:
            try:
                offer = Offer.objects.get(
                    code=offer_data["code"],
                    cycle=offer_data["cycle"],
                    career=career,
                )
            except Offer.DoesNotExist as error:
                raise ValidationError(
                    f"La oferta {offer_data['code']} ({offer_data['cycle']}) no existe "
                    f"para la carrera '{career.name}'."
                ) from error
            MappingOffer.objects.get_or_create(mapping=mapping, offer=offer)
        created += int(was_created)
    return created
