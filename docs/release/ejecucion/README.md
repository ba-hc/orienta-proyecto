# Ejecución de la v1.0.0 · paquete de trabajo

Artefactos para ejecutar los pasos que dependen de personas: envíos, cotejos, actas, revisiones y registros de evidencia. Cada archivo deja el campo que exige un dato real en blanco. **Nada de este directorio se completa por inferencia ni por memoria.**

## Estado verificado el 10-12-2026 (cierre de la Fase 0)

| Hecho | Valor |
| --- | --- |
| `main` | `93a478f` (merge del PR #41); release anclada a `a883e19` |
| CI de `main` | Run `48638713933` sobre `a883e19` y `48649389426` sobre `93a478f`: los cuatro jobs en `success` |
| Tag `v1.0.0` | Creado y publicado en `origin`, apuntando a `a883e19` |
| Release de GitHub | **Creada** el 2026-12-10T21:15:46Z, `target_commitish=main` |
| PR #41 | **MERGED** el 2026-12-10T21:15:58Z; trae duraciones 89/91 y la consulta a O*NET |
| Issues abiertos | 16 (ninguno cerrado por ejecución del agente) |
| Verificación en seco | 180 filas válidas; duración 89/91; arancel 91/91; lote `1` no revertido |
| Cotejo duraciones | 88/88 revisadas (Diego), 0 discrepancias |
| Cotejo aranceles | 92/92 revisadas (Mauro), 0 discrepancias; diferencia 92/91 explicada |
| Evidencia E2E/auditoría | Regenerada sobre `93a478f` (6/6 PASS; 18 pantallas, 0 violaciones axe) |
| Instalación limpia | Diego (~60 s, 91 ofertas, 89/91+91/91, E2E 2/2, `check --deploy` sin issues) |
| Consulta O*NET | Enviada el 10-12-2026 (LI-1); respuesta pendiente |

El tag se creó antes de mergear #41, como pide el orden. La release queda anclada a `a883e19`; el PR #41 entró después.

## Orden de ejecución

1. ~~Crear la release con las notas ya versionadas y verificar que apunte a `a883e19`.~~ **Hecho.**
2. ~~Mergear #41.~~ **Hecho.**
3. ~~Correr la validación en seco del enriquecimiento sobre `main` (0.5).~~ **Hecho.**
4. ~~Enviar la consulta a O*NET y registrar el envío en la sección 1.1 del checklist.~~ **Enviado; respuesta pendiente.**
5. ~~Cotejar las planillas `cotejo_duraciones.csv` y `cotejo_aranceles.csv` según las secciones 1.2 y 1.3.~~ **Hecho.**
6. Trabajo de equipo: aprobación cruzada, instalación limpia, evidencia científica, gestión y gates. **Parcial: ver `REPORTE_EJECUCION_2026-12-10.md`.**

Los pasos 1 y 2 no se invierten: si se mergea antes del tag, la release y los documentos E4/E5 describen un estado que ya no es el del código.

## Índice

| Archivo | Qué contiene |
| --- | --- |
| [`CHECKLIST.md`](CHECKLIST.md) | El paso a paso completo, fases 0–6, con comandos, criterios y evidencia por ítem. Incluye el prompt de ejecución al final. |
| [`cotejo_duraciones.csv`](cotejo_duraciones.csv) | Las 88 filas del extracto de duraciones, cotejadas por Diego. |
| [`cotejo_aranceles.csv`](cotejo_aranceles.csv) | Las 92 filas del extracto de aranceles, cotejadas por Mauro. |
| [`revision_cotejos.md`](revision_cotejos.md) | Detalle de los cotejos y la diferencia 92/91. |
| [`registro_envio_onet.md`](registro_envio_onet.md) | Registro del envío de la consulta O*NET (LI-1). |
| [`revision_issue_28.md`](revision_issue_28.md) | Revisión de #28 (SHA, E2E/auditoría regenerada). |
| [`revision_gates.md`](revision_gates.md) | Revisión de gates y tabla de decisión. |
| [`REPORTE_EJECUCION_2026-12-10.md`](REPORTE_EJECUCION_2026-12-10.md) | Informe de la ejecución de la Fase 0. |
| [`evidencia_2026-12-10/`](evidencia_2026-12-10/) | Evidencia cruda de la sesión del 10-12-2026. |

Para el ensayo y el acta de la defensa ya existen [`docs/E5/Acta_Ensayo.md`](../../E5/Acta_Ensayo.md), [`Checklist_Ensayo.md`](../../E5/Checklist_Ensayo.md) y [`Actualizacion_v1.md`](../../E5/Actualizacion_v1.md); no se duplican aquí.

## Gates al 10-12-2026

| Gate | Estado | Qué falta para moverlo |
| --- | --- | --- |
| Release técnica | **GO** | Nada; CI en verde y tag/release creados |
| G0 · Base científica y derechos | **NO-GO comercial** | Respuesta de O*NET (enviada) y revisión jurídica (LI-1) |
| G1 · Entrega académica | **GO (parcial)** | Fecha y sala oficial de la defensa |
| G2 · Validación psicométrica | **NO-GO** | SCI-03 completo |
| G3 · Piloto con datos reales | **NO-GO** | Legal, hosting, pentest, segundo operador, usabilidad |
| G4 · Lanzamiento comercial | **NO-GO** | G0 + G3 + titularidad y vehículo legal |
| G5 · Operación sostenida | **No aplica** | Ventana real de operación |

## Regla de este paquete

Un campo vacío significa que nadie lo verificó todavía. No se completa con una suposición, con lo que «debería» decir la fuente ni con lo que respondió otra persona. Si un paso no se ejecutó, el acta queda como plantilla y el issue sigue abierto.
