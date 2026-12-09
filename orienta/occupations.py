"""Servicios de correspondencias ocupacionales para DATA-02.

El cuestionario ORIENTA-EXPLORA-1 no es RIASEC. Estos servicios aceptan
un perfil RIASEC explícito y no se conectan al cuestionario existente.
"""

from collections import defaultdict

from django.db import transaction

from .models import CareerOccupationMapping, MappingReview
from .riasec import RIASEC, pearson_affinity


def _occupation_profile(occupation):
    values = {row.dimension: row.value for row in occupation.profile_scores.all()}
    if set(values) != set(RIASEC):
        return None
    return values


def build_suggestions(profile, limit=8):
    """Sugiere solo mappings aprobados, vigentes, completos y de confianza alta."""
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit debe estar entre 1 y 50.")

    _, reason = pearson_affinity(profile, profile)
    if reason:
        return {"suggestions": [], "has_ties": False, "reason": reason}

    mappings = (
        CareerOccupationMapping.objects.filter(
            status="approved",
            confidence="high",
            occupation__release__is_current=True,
        )
        .select_related("career", "occupation", "occupation__release")
        .prefetch_related(
            "occupation__families",
            "occupation__profile_scores",
            "offer_links__offer__campus",
        )
    )

    candidates = []
    for mapping in mappings:
        vector = _occupation_profile(mapping.occupation)
        if vector is None:
            continue
        score, error = pearson_affinity(profile, vector)
        if error:
            continue
        candidates.append(
            {
                "career": mapping.career,
                "occupation": mapping.occupation,
                "score": score,
                "mapping": mapping,
                "families": list(mapping.occupation.families.all()),
            }
        )

    candidates.sort(
        key=lambda item: (
            -item["score"],
            item["occupation"].code,
            item["career"].name.casefold(),
        )
    )

    # Empates: puntajes idénticos a 9 decimales. El orden sigue siendo determinista
    # (código de ocupación, luego nombre de carrera) pero se informa explícitamente.
    score_counts = defaultdict(int)
    for item in candidates:
        score_counts[round(item["score"], 9)] += 1
    for item in candidates:
        item["tied"] = score_counts[round(item["score"], 9)] > 1

    selected, used_families, selected_ids = [], set(), set()
    for item in candidates:
        family_codes = {family.code for family in item["families"]}
        if family_codes and family_codes.isdisjoint(used_families):
            selected.append(item)
            used_families.update(family_codes)
            selected_ids.add(item["mapping"].pk)
            if len(selected) == limit:
                break

    if len(selected) < limit:
        for item in candidates:
            if item["mapping"].pk not in selected_ids:
                selected.append(item)
                if len(selected) == limit:
                    break

    return {
        "suggestions": selected,
        "has_ties": any(item["tied"] for item in selected),
        "reason": None
        if selected
        else ("No hay correspondencias aprobadas de confianza alta con perfiles completos."),
    }


@transaction.atomic
def record_mapping_review(mapping_id, reviewer, decision, comment):
    """Exige dos revisores distintos del autor; cualquier rechazo impide aprobar."""
    if decision not in {"approve", "reject"}:
        raise ValueError("Decisión de revisión inválida.")
    if (
        not reviewer
        or not getattr(reviewer, "is_authenticated", False)
        or not getattr(reviewer, "is_staff", False)
    ):
        raise ValueError("La revisión requiere una cuenta revisora autorizada.")
    if not isinstance(comment, str) or not comment.strip():
        raise ValueError("La revisión debe incluir un comentario.")

    mapping = CareerOccupationMapping.objects.select_for_update().get(pk=mapping_id)
    if not mapping.occupation.release.is_current:
        raise ValueError("La versión de O*NET de esta correspondencia ya no está vigente.")
    if mapping.created_by_id == reviewer.pk:
        raise ValueError("Quien creó la correspondencia no puede revisarla.")
    if mapping.status != "pending":
        raise ValueError("La correspondencia ya fue resuelta.")
    if mapping.reviews.filter(reviewer=reviewer).exists():
        raise ValueError("Esta persona ya revisó la correspondencia.")

    MappingReview.objects.create(
        mapping=mapping,
        reviewer=reviewer,
        decision=decision,
        comment=comment.strip(),
    )
    decisions = list(mapping.reviews.values_list("decision", flat=True))
    if len(decisions) >= 2:
        mapping.status = "rejected" if "reject" in decisions else "approved"
    mapping.save(update_fields=["status"])
    return mapping


def regional_mapping_coverage():
    """Cobertura por región usando ofertas activas y mapping de oferta aprobado."""
    from .models import Offer, MappingOffer

    totals = defaultdict(set)
    mapped = defaultdict(set)
    occupation_ids = defaultdict(set)

    for offer in Offer.objects.filter(active=True).select_related("campus"):
        region = offer.campus.region.strip() or "Sin región"
        totals[region].add(offer.pk)

    links = MappingOffer.objects.filter(
        mapping__status="approved",
        mapping__occupation__release__is_current=True,
        offer__active=True,
    ).select_related("offer__campus", "mapping__occupation")

    for link in links:
        region = link.offer.campus.region.strip() or "Sin región"
        mapped[region].add(link.offer_id)
        occupation_ids[region].add(link.mapping.occupation_id)

    report = []
    for region in sorted(totals, key=str.casefold):
        total = len(totals[region])
        covered = len(mapped[region])
        report.append(
            {
                "region": region,
                "total_offers": total,
                "mapped_offers": covered,
                "unmapped_offers": total - covered,
                "coverage_percent": round(100 * covered / total, 2) if total else None,
                "distinct_occupations": len(occupation_ids[region]),
            }
        )
    return report
