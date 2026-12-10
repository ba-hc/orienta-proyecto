# Cierre y evidencia — PROD-01

- **Issue:** `[P0] PROD-01 — Flujo estudiante: test, perfil, exploración e informe`
- **Alcance cubierto:** flujo E2E (alta con alias, RIASEC 30 ítems, prioridades, catálogo, guardados, comparación factual sin ganador ni probabilidad de éxito, reingreso, informe PDF `%PDF-1.4` versionado y supresión con `ELIMINAR`), faltantes visibles sin perfil incompleto, acceso teclado / enlace «Saltar al contenido», autorización por propietario (`404` cruzado) y guía del estudiante (`docs/E3/Guia_Estudiante.md`).

## Limitaciones reales
- Las auditorías automatizadas (`axe`) y pruebas de teclado no sustituyen una revisión manual exhaustiva con lector de pantalla ni pruebas de usabilidad con usuarios externos reales.
- Métricas `LCP`/`CLS` de `evidencia/auditoria_web.json` corresponden a laboratorio local (`n=1`).
- Sin datos personales reales, secretos ni evidencia simulada.

## Metadatos del PR / Issue al cerrar
- **PR:** #26 (`integracion/e4` → `main`, mergeado 2026-12-09; integración Jorge + Lucas + Diego) con SCI-04/PROD-03 de #36 y datos de #25/#41.
- **SHA:** `824ccd4` (integración E4 en `main`, 2026-12-09); evidencia E2E y auditoría regeneradas sobre `93a478f` (merge de #41, 2026-12-10).
- **Revisión independiente:** Mauro (`mauromg18`), 10-12-2026.
- **HH reales:** 3 h (registro de Mauro para SCI-04: regeneración de E2E/auditoría y verificación de #28).

## Evidencia E2E y auditoría (regenerada sobre `93a478f`)

| Artefacto | Commit | Fecha (UTC) | Resultado |
| --- | --- | --- | --- |
| `evidencia/e2e.json` | `93a478f` | 2026-12-10T22:11Z | 6/6 PASS: Chromium 159, Firefox 159, WebKit 27.2 × 1440/360 px; 0 errores de página, 0 desbordes |
| `evidencia/auditoria_web.json` | `93a478f` | 2026-12-10T22:14Z | 18 pantallas, 0 violaciones axe 4.14.1 (Chromium 159) |

Ambos archivos quedan versionados con SHA y fecha, como exige el criterio de aceptación de SCI-04 (#28). El SHA único del instrumento sigue siendo `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` (`data/instrumento_mini_ip_es_v1.json`, `orienta/riasec.py`, `docs/science/instrument.md` y `technical-manual.md`).
