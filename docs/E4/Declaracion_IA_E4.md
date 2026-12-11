# Declaración de uso de IA · E4

## Alcance

Este paquete E4 fue preparado con asistencia de un agente de código en OpenCode. La recuperación del paquete E2, la verificación de hashes y la redacción de la gestión se ejecutaron en la rama `work/orienta-aca-jorge`; el responsable humano de ACA-01/04/05/06 debe revisar, corregir y defender el contenido.

La declaración de E3 sigue siendo el registro histórico de esa entrega. Esta declaración cubre solo los documentos E4 y no reescribe la anterior.

## Qué se asistió

- Recuperación y clasificación del paquete E2, inventario SHA-256 y verificación de enlaces.
- Redacción del plan de gestión, matriz de riesgos, costos, bitácora y plantillas.
- Borrador del informe E4, matriz R4, manifiesto y esta declaración.
- Revisión de fuentes públicas y contraste con documentos existentes.

## Qué no se generó

- No se crearon participantes, entrevistas, respuestas de usuarios, consentimientos, firmas, actas, reuniones, horas humanas ni aprobaciones docentes.
- No se inventaron cotizaciones, precios, licencias ni permisos de la marca UdeC.
- No se atribuyó autoría humana a commits del agente.
- No se presentó la ficha de 12 ítems como Mini-IP, RIASEC validado ni instrumento psicométrico.
- No se declaró validación con personas ni operación real.

## Responsabilidad

El equipo debe verificar cada afirmación, completar los capítulos que dependen de otras issues y asumir la defensa oral. Las decisiones de visibilidad, licencia, marca, tratamiento de datos de menores y operación son humanas; el agente solo las hace visibles.

## Material de terceros

Se conservan las fuentes y licencias declaradas en [Exposición y licencias](../H1/Exposicion_y_Licencias.md) y [Declaración E3](../E3/Declaracion_IA_Licencias.md). La recuperación E2 no concede permiso de redistribución; el repositorio sigue sin licencia declarada y la marca UdeC no tiene permiso verificado.

## Trazabilidad

| Documento | Asistencia | Revisión humana |
| --- | --- | --- |
| [Informe_Final.md](Informe_Final.md) v3.0 | Reescritura completa contra el enunciado y la rúbrica R4, mediciones de demanda de CPU, figuras y exportación (Claude, a pedido del coordinador, 10/12/2026); corrección del límite de intentos del segundo factor (`f087491`) | Pendiente |
| [Matriz_R4.md](Matriz_R4.md) | Trazabilidad de criterios | Pendiente por área |
| [gestion/](gestion/README.md) | Plan, riesgos, costos y plantillas | Pendiente de HH y actas |
| [Manifiesto_Paquete.md](Manifiesto_Paquete.md) | Índice y estado | Pendiente |
| Paquete E2 | Copia, hashes y enlaces | Verificado por el responsable de ACA-01 |
| [SRS_v3_Final.md](SRS_v3_Final.md), [ADR](../adr/), [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md), [ASVS](../security/ASVS_5_L2.md), [runbook](../operations/runbook.md), [QA](../qa/QA_Gates_Report.md), [checklist legal](../commercial/legal-checklist.md), [gates](../release/gates.md) | Redacción con asistencia de Claude (Anthropic) a partir del código y de mediciones ejecutadas | Pendiente por área |
| Código de E4 (PR #31–#37 y release) | Implementación y corrección de PR con asistencia de Claude Code; cada cambio pasó por la CI obligatoria | Pendiente de revisión independiente |

## Corte v1.0.0 (10/12/2026)

La asistencia de IA del cierre se limitó a lo que se puede verificar en el repositorio: código con pruebas, mediciones con SHA y documentos que citan esa evidencia. No generó sesiones de usuarios, horas, actas, firmas, aprobaciones legales ni resultados psicométricos. Las afirmaciones de controles inexistentes en los PR iniciales #31–#34 se retiraron antes de fusionarlos.
