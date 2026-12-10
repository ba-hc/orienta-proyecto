"""PROD-02: establecimientos, cursos, invitaciones de un solo uso, cupos y reportes agregados.

Reglas de privacidad:
- La institución nunca ve respuestas, perfiles, comparaciones ni alias de estudiantes.
- El avance individual solo entra en agregados si el estudiante autorizó compartirlo.
- Un agregado se muestra solo si el grupo autorizado tiene al menos K estudiantes. Cada
  celda debe tener K o más en ambos lados (cumple y no cumple), o ser 0 o el total.
- No hay ranking de estudiantes ni de cursos.
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import (
    Cohort,
    Comparison,
    Enrollment,
    Invitation,
    Membership,
    Organization,
    Priority,
    RiasecResult,
    SavedOffer,
)

K_ANONYMITY = 10
STAGES = [
    ("cuestionario", "Completó el cuestionario de intereses"),
    ("prioridades", "Definió prioridades"),
    ("guardados", "Guardó al menos una oferta"),
    ("comparacion", "Comparó dos ofertas"),
]


class InvitationError(Exception):
    """Mensaje apto para mostrar al usuario; no revela si la invitación existió."""


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_invitations(
    organization: Organization,
    role: str,
    count: int = 1,
    cohort: Cohort | None = None,
    days: int = 14,
    guardian_authorization: bool = False,
    created_by=None,
) -> list[str]:
    """Crea invitaciones y devuelve los tokens en claro (se muestran una sola vez)."""
    if role not in dict(Invitation.ROLES):
        raise ValueError("Rol de invitación inválido.")
    if role == "estudiante" and cohort is None:
        raise ValueError("Una invitación de estudiante requiere un curso.")
    if cohort is not None and cohort.organization_id != organization.pk:
        raise ValueError("El curso no pertenece al establecimiento.")
    if not 1 <= count <= 200 or not 1 <= days <= 60:
        raise ValueError("Entre 1 y 200 invitaciones, con vigencia de 1 a 60 días.")
    tokens = []
    expires = timezone.now() + timedelta(days=days)
    with transaction.atomic():
        for _ in range(count):
            token = secrets.token_urlsafe(24)
            Invitation.objects.create(
                organization=organization,
                cohort=cohort,
                role=role,
                token_hash=hash_token(token),
                expires_at=expires,
                guardian_authorization=guardian_authorization and role == "estudiante",
                created_by=created_by,
            )
            tokens.append(token)
    return tokens


def find_invitation(token: str) -> Invitation | None:
    invitation = (
        Invitation.objects.select_related("organization", "cohort")
        .filter(token_hash=hash_token(token or ""))
        .first()
    )
    if (
        invitation is None
        or invitation.used_at is not None
        or invitation.expires_at <= timezone.now()
        or not invitation.organization.active
    ):
        return None
    return invitation


def accept_invitation(token: str, user, share_progress: bool = False):
    """Consume la invitación de forma atómica. Devuelve el Membership o el Enrollment."""
    with transaction.atomic():
        invitation = (
            Invitation.objects.select_for_update()
            .filter(token_hash=hash_token(token or ""))
            .first()
        )
        if (
            invitation is None
            or invitation.used_at is not None
            or invitation.expires_at <= timezone.now()
        ):
            raise InvitationError("La invitación no es válida, ya se usó o venció.")
        organization = Organization.objects.select_for_update().get(pk=invitation.organization_id)
        if not organization.active:
            raise InvitationError("La invitación no es válida, ya se usó o venció.")
        if invitation.role == "estudiante":
            if Enrollment.objects.filter(user=user).exists():
                raise InvitationError("Tu cuenta ya está vinculada a un establecimiento.")
            if Membership.objects.filter(user=user).exists() or user.is_staff:
                raise InvitationError(
                    "Una cuenta de personal no puede inscribirse como estudiante."
                )
            if organization.seats_used() >= organization.seats:
                raise InvitationError(
                    "El establecimiento no tiene cupos disponibles. Avísale a tu orientador u "
                    "orientadora."
                )
            result = Enrollment.objects.create(
                user=user,
                cohort=invitation.cohort,
                share_progress=share_progress,
                share_changed_at=timezone.now() if share_progress else None,
            )
        else:
            if Enrollment.objects.filter(user=user).exists():
                raise InvitationError("Una cuenta de estudiante no puede ser personal.")
            result, _ = Membership.objects.get_or_create(
                user=user, organization=organization, defaults={"role": invitation.role}
            )
        invitation.used_at = timezone.now()
        invitation.save(update_fields=["used_at"])
        return result


def role_in(user, organization: Organization) -> str | None:
    if not user.is_authenticated:
        return None
    return (
        Membership.objects.filter(user=user, organization=organization)
        .values_list("role", flat=True)
        .first()
    )


def _cell(count: int, total: int, k: int) -> dict:
    visible = count in (0, total) or (count >= k and total - count >= k)
    return {
        "count": count if visible else None,
        "percent": round(100 * count / total) if visible and total else None,
        "suppressed": not visible,
    }


def cohort_report(cohort: Cohort, k: int = K_ANONYMITY) -> dict:
    """Agregados por etapa solo de estudiantes que autorizaron compartir su avance."""
    enrollments = Enrollment.objects.filter(cohort=cohort)
    total = enrollments.count()
    authorized_users = list(
        enrollments.filter(share_progress=True).values_list("user_id", flat=True)
    )
    n = len(authorized_users)
    report = {
        "cohort": str(cohort),
        "enrolled": total,
        "authorized": n,
        "k": k,
        "visible": n >= k,
        "stages": [],
    }
    if n < k:
        return report
    processes = {"process__owner_id__in": authorized_users}
    counts = {
        "cuestionario": RiasecResult.objects.filter(**processes).count(),
        "prioridades": Priority.objects.filter(**processes).values("process").distinct().count(),
        "guardados": SavedOffer.objects.filter(**processes).values("process").distinct().count(),
        "comparacion": Comparison.objects.filter(**processes).count(),
    }
    report["stages"] = [
        {"key": key, "label": label, **_cell(counts[key], n, k)} for key, label in STAGES
    ]
    return report


def report_csv(report: dict) -> str:
    lines = ["curso,etapa,estudiantes_autorizados,cumplen,porcentaje,nota"]
    if not report["visible"]:
        lines.append(
            f'"{report["cohort"]}",todas,{report["authorized"]},,,"Grupo menor que {report["k"]}: '
            'agregados ocultos"'
        )
    for stage in report["stages"]:
        note = f"suprimido (celda menor que {report['k']})" if stage["suppressed"] else ""
        count = "" if stage["count"] is None else stage["count"]
        percent = "" if stage["percent"] is None else stage["percent"]
        lines.append(
            f'"{report["cohort"]}","{stage["label"]}",{report["authorized"]},{count},{percent},'
            f'"{note}"'
        )
    return "\n".join(lines) + "\n"


def offboard(organization: Organization, keep_students: bool = False, apply: bool = False) -> dict:
    """Baja de un establecimiento: desvincula todo y, salvo indicación, suprime estudiantes."""
    from .security import record_tombstone

    enrollments = Enrollment.objects.filter(cohort__organization=organization).select_related(
        "user"
    )
    summary = {
        "estudiantes": enrollments.count(),
        "personal": Membership.objects.filter(organization=organization).count(),
        "cursos": organization.cohorts.count(),
        "invitaciones": organization.invitations.count(),
        "estudiantes_suprimidos": 0 if keep_students else enrollments.count(),
    }
    if not apply:
        return summary
    with transaction.atomic():
        students = [enrollment.user for enrollment in enrollments]
        Invitation.objects.filter(organization=organization).delete()
        Enrollment.objects.filter(cohort__organization=organization).delete()
        staff = [m.user for m in Membership.objects.filter(organization=organization)]
        Membership.objects.filter(organization=organization).delete()
        organization.cohorts.all().delete()
        if not keep_students:
            for user in students:
                record_tombstone(user)
                user.delete()
        for user in staff:
            # El personal sin otra membresía pierde el segundo factor y queda sin privilegios.
            if not Membership.objects.filter(user=user).exists():
                from .models import TOTPDevice

                TOTPDevice.objects.filter(user=user).delete()
        organization.active = False
        organization.seats = 0
        organization.offboarded_at = timezone.now()
        organization.save(update_fields=["active", "seats", "offboarded_at"])
    return summary


def report_link_salt() -> str:
    return "orienta-reporte-institucional"


def report_link_max_age() -> int:
    return getattr(settings, "ORIENTA_REPORT_LINK_SECONDS", 900)
