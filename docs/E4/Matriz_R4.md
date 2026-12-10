# Matriz R4 · trazabilidad del informe final

Fuente de los criterios: [R4, páginas 8–10](../fuentes/Rubricas_Proyecto_Semestral.pdf). Pesos: C1 10 %, C2 8 %, C3 12 %, C4 10 %, C5 10 %, C6 10 %, C7 12 %, C8 8 %, C9 6 %, C10 6 %, C11 5 %, C12 3 %.

Estados: `sólida` cuando la evidencia existe y es verificable; `parcial` cuando cubre parte o depende de un insumo humano; `pendiente` cuando no hay evidencia suficiente. No es una nota ni una autoevaluación oficial.

| Criterio | Evidencia principal | Estado al 10/12/2026 | Brecha / qué falta | Revisión |
| --- | --- | --- | --- | --- |
| C1 · Problema, contexto y factores del entorno (10 %) | [Informe §2](Informe_Final.md), SRS E1, [reanálisis de encuestas](../E3/Encuestas_Reanalisis.md), [fuentes públicas](../E3/Fuentes_Publicas.md) | Parcial | Revisar el estado del arte con fuentes 2026; la encuesta sigue siendo de conveniencia | Benjamín / Jorge |
| C2 · Requisitos y restricciones finales (8 %) | [SRS v3.0](SRS_v3_Final.md): RF-01..27 con estado y prueba, MoSCoW, RC-01..07 | Sólida en lo técnico | Aprobación cruzada de cada responsable | Benjamín |
| C3 · Espacio de soluciones, evaluación y decisión (12 %) | [Dossier E2 §3–4](../antecedentes/Dossier_E2_Completo.md), [matriz](../antecedentes/Matriz_Decision_E2.csv), [sensibilidad](../../evidencia/sensibilidad_matriz.json) | Sólida | Los pesos son juicios: declararlo en la defensa | Jorge |
| C4 · Iteración del diseño y trade-offs (10 %) | [ADR-001..004](../adr/), [Informe §3.3 y §5.2](Informe_Final.md), [iteraciones E3](../E3/Respuesta_Docente_Iteraciones.md) | Sólida | — | Jorge |
| C5 · Matemática, ciencias y ciencias de la ingeniería (10 %) | [Informe §4](Informe_Final.md), [Ciencias](../E3/Ciencias_Ingenieria.md), [modelo de datos E4](../modelos/E4_Modelo_Datos.svg) | Sólida | Mantener los límites declarados (3FN por razonamiento; AES-GCM sin certificación) | Mauro / Lucas |
| C6 · Arquitectura, implementación y despliegue (10 %) | [ADR-001](../adr/ADR-001-postgresql-y-entornos.md), [C4 E4](../modelos/E4_C4_Contenedores.svg), `Dockerfile`, CI `docker` | Sólida en CI | Hosting real no contratado | Mauro |
| C7 · Verificación, validación y trazabilidad (12 %) | [QA](../qa/QA_Gates_Report.md), [traceability.csv](../qa/traceability.csv), [E2E CI](../../evidencia/e2e_ci.json), [carga](../../evidencia/carga_postgresql.json) | Sólida | Verificación sólida; validación con usuarios realizada 10-12-2026 (T4 4/5); repetición de P05 recomendada | Mauro / Diego |
| C8 · Análisis económico y gestión de recursos (8 %) | [Costos E4 §4 bis](gestion/Costos.md), [modelo de costos](../commercial/modelo_costos.md), [riesgos](gestion/Matriz_Riesgos.md) | Sólida | HH reales de los cinco integrantes (230,35 h); plan versus ejecución | Jorge |
| C9 · Ética, legalidad y responsabilidad (6 %) | [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md), [checklist legal](../commercial/legal-checklist.md), [matriz de roles](../product/Matriz_Roles.md) | Parcial | Ninguna aprobación profesional; titularidad y licencia del repositorio | Benjamín / Jorge |
| C10 · Operación, mantención y continuidad (6 %) | [Runbook](../operations/runbook.md), [restauración PostgreSQL](../../evidencia/restauracion_postgresql.json), [gates](../release/gates.md) | Parcial | Segundo operador; titulares de guardia; SLO en una ventana real | Mauro |
| C11 · Conclusiones y aprendizaje autónomo (5 %) | [Informe §8](Informe_Final.md), [bitácora E4](gestion/Bitacora_E4.md) | Parcial | Reflexiones individuales | Jorge |
| C12 · Comunicación escrita y correspondencia ABET (3 %) | [Informe v2.0](Informe_Final.md) (MD, DOCX y PDF), [Manifiesto](Manifiesto_Paquete.md), [Declaración IA](Declaracion_IA_E4.md) | Parcial | Cotejar la tabla ABET F.2 con el enunciado; revisión de estilo humana | Jorge |

## Cómo se cierra

1. Cada revisor confirma su fila y adjunta el archivo o commit que la respalda.
2. Las filas `parcial` no se convierten en `sólida` por redacción; necesitan evidencia nueva o una reducción de alcance explícita.
3. Las filas `pendiente` se completan o se declaran como limitación en el informe.
4. La matriz se exporta al PDF final y se conserva en Markdown como fuente.
