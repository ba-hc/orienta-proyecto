"""Generador determinista de informe PDF versionado para el proceso del estudiante."""

from __future__ import annotations

from .models import Comparison, Process, RiasecResult
from .riasec import (
    DIMENSION_LABELS,
    EXPECTED_ITEMS,
    INSTRUMENT_VERSION as RIASEC_INSTRUMENT_VERSION,
    ITEM_DIMENSIONS,
    SCORING_VERSION as RIASEC_SCORING_VERSION,
)


def _pdf_escape(text: str) -> str:
    ascii_safe = text.encode("latin-1", errors="replace").decode("latin-1")
    return ascii_safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_report_lines(process: Process, answered_items: set[int] | None = None) -> list[str]:
    answered = (
        answered_items
        if answered_items is not None
        else set(process.responses.values_list("item", flat=True))
    )
    is_riasec = process.instrument_version == RIASEC_INSTRUMENT_VERSION or answered_items is not None
    expected_total = len(EXPECTED_ITEMS) if is_riasec else 12
    missing_ids = (
        sorted(set(range(1, expected_total + 1)) - answered)
        if is_riasec
        else sorted(set(range(1, 13)) - answered)
    )

    lines: list[str] = [
        "ORIENTA - INFORME DE EXPLORACION VOCACIONAL (ACADEMICO)",
        f"Proceso: {process.pk}",
        f"Instrumento: {process.instrument_version} | Scoring: {process.scoring_version}",
        "Aviso: Apoyo a la exploracion. Sin ganador global ni probabilidad de exito.",
        f"Avance de respuestas: {len(answered)} de {expected_total} (Faltantes: {len(missing_ids)})",
    ]

    if missing_ids:
        faltantes_txt = ", ".join(
            f"Item {i} ({DIMENSION_LABELS.get(ITEM_DIMENSIONS.get(i, ''), ITEM_DIMENSIONS.get(i, ''))})"
            for i in missing_ids[:10]
        )
        if len(missing_ids) > 10:
            faltantes_txt += f" ... (+{len(missing_ids) - 10} mas)"
        lines.append(f"Perfil incompleto - faltantes visibles: {faltantes_txt}")
    else:
        lines.append("Cuestionario completo: sin items faltantes.")

    riasec_res = RiasecResult.objects.filter(process=process).first()
    if riasec_res and not missing_ids:
        lines.append(
            f"Puntajes RIASEC (0..20): R={riasec_res.score_r}, I={riasec_res.score_i}, "
            f"A={riasec_res.score_a}, S={riasec_res.score_s}, E={riasec_res.score_e}, C={riasec_res.score_c}"
        )
        if riasec_res.ties:
            ties_str = "; ".join(" = ".join(g) for g in riasec_res.ties if g)
            lines.append(f"Empates registrados: {ties_str}")
        else:
            lines.append("Empates registrados: ninguno")
    elif riasec_res and missing_ids:
        lines.append("Perfil RIASEC bloqueado por respuestas incompletas; revisa los faltantes.")

    priorities = list(process.priorities.order_by("dimension").values_list("dimension", "level"))
    if priorities:
        prio_txt = ", ".join(f"{dim}={lvl}" for dim, lvl in priorities)
        lines.append(f"Prioridades declaradas: {prio_txt}")
    else:
        lines.append("Prioridades declaradas: ninguna registrada.")

    comp = (
        Comparison.objects.filter(process=process)
        .select_related("offer_a__career", "offer_a__campus", "offer_b__career", "offer_b__campus")
        .first()
    )
    if comp:
        lines.append(
            f"Comparacion activa: {comp.offer_a.career.name} ({comp.offer_a.code}) vs "
            f"{comp.offer_b.career.name} ({comp.offer_b.code}) - sin veredicto."
        )
    else:
        lines.append("Comparacion activa: ninguna registrada.")

    return lines


def render_process_pdf(process: Process, answered_items: set[int] | None = None) -> bytes:
    lines = build_report_lines(process, answered_items=answered_items)

    content_ops: list[str] = ["BT", "/F1 11 Tf", "50 750 Td", "15 TL"]
    for idx, line in enumerate(lines):
        escaped = _pdf_escape(line)
        if idx == 0:
            content_ops.append(f"({escaped}) Tj")
        else:
            content_ops.append(f"T* ({escaped}) Tj")
    content_ops.append("ET")
    stream_data = ("\n".join(content_ops) + "\n").encode("latin-1", errors="replace")

    obj1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    obj2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    obj3 = (
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
    )
    obj4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    obj5 = (
        f"5 0 obj\n<< /Length {len(stream_data)} >>\nstream\n".encode("ascii")
        + stream_data
        + b"endstream\nendobj\n"
    )

    header = b"%PDF-1.4\n"
    objects = [obj1, obj2, obj3, obj4, obj5]

    body = bytearray(header)
    offsets: list[int] = [0]
    for obj in objects:
        offsets.append(len(body))
        body.extend(obj)

    xref_pos = len(body)
    xref_lines = [f"xref\n0 {len(offsets)}\n", "0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref_lines.append(f"{off:010d} 00000 n \n")
    trailer = (
        "".join(xref_lines)
        + f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    ).encode("ascii")

    return bytes(body) + trailer
