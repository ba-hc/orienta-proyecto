# Revisión de gates · 10-12-2026

## Qué se revisó

- `docs/release/gates.md` define G0–G5 y una tabla de evaluación con la release técnica en **GO**.
- La fila de la release técnica ya no dice «tag pendiente de crear»: el tag `v1.0.0` existe y apunta a `a883e19`, y la release está publicada.
- **No se agregó ni se firmó ninguna decisión nueva.** La decisión **G1 sigue pendiente**: falta el ensayo, las HH, las actas, la aprobación cruzada del SRS y la validación de usuarios que el propio gate exige.

## Observaciones

- La fila de la release técnica dice «tag `v1.0.0` pendiente de crear por la coordinación». El tag ya existe y apunta a `a883e19`; el texto quedó desactualizado. No se editó para no alterar una decisión ya registrada.
- G3/G4 siguen en **NO-GO** por los bloqueos legales, de hosting, pentest, segundo operador y validación de oferta.
- G2 sigue en **NO-GO** por la validación psicométrica.
- G5 no aplica todavía: no hay ventana real de operación.

## Tabla de decisión (sin firmar)

| Gate | Decisión | Fundamento | Responsable | Fecha |
| --- | --- | --- | --- | --- |
| G0 | | | | |
| G1 | | | | |
| G2 | | | | |
| G3 | | | | |
| G4 | | | | |
| G5 | | | | |

Esta tabla se deja vacía a propósito. La única decisión preexistente es la de la release técnica en `docs/release/gates.md`; no se replica aquí como si fuera nueva.
