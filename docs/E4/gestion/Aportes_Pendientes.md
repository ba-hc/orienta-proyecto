# Aportes pendientes del equipo

Corte: 09/12/2026. Esta lista responde una sola pregunta: qué falta de cada persona para que Jorge pueda cerrar ACA-01/04/05/06. No reemplaza la aceptación de cada responsable ni convierte una ausencia en evidencia.

## 1. Revisor propuesto para ACA-01

Según los roles de E1 (p. 24):

| Persona | Rol E1 | Pertinencia para ACA-01 |
| --- | --- | --- |
| Mauro (`mauromg18`) | Líder de datos y seguridad | Revisa privacidad, licencias, seguridad y exposición. Es el revisor principal propuesto |
| Diego (`ElPerroGuaton`) | Líder de calidad | Revisa inventario, enlaces y verificabilidad. Es el suplente propuesto |
| Benjamín (`ba-hc`) | Líder técnico | Puede revisar los activos técnicos, pero no es el foco de licencias |
| Lucas (`Falling-Bridge`) | Líder de operación | Menos directo para este alcance |

**Propuesta:** Mauro como revisor principal y Diego como suplente. Ambos deben aceptar. La revisión se registra como comentario en #13 con el SHA revisado y el resultado del verificador.

## 2. Qué falta por persona

| Persona | Rol E1 | Issue | Qué falta | Evidencia esperada | Desbloquea |
| --- | --- | --- | --- | --- | --- |
| Benjamín (`ba-hc`) | Líder técnico | ACA-02 (#14) | ~~SRS final~~ **entregado**: SRS v3.0, matriz R4, ADR e integración. Aprobación cruzada registrada (Diego revisa SRS). | `docs/E4/SRS_v3_Final.md`, `Matriz_R4.md`, `docs/adr/` | #17, criterios C2–C4 |
| Diego (`ElPerroGuaton`) | Líder de calidad | ACA-03 (#15) | ~~Protocolo y sesiones~~ **entregado**: 5 sesiones P01–P05, T4 4/5; rama `Diego` integrada. | `docs/E4/validacion.md` §9, `validacion_usuarios.csv` | #17, criterios C1 y C7 |
| Mauro (`mauromg18`) | Líder de datos y seguridad | QA-01 (#12), ENG-01/02/03 (#9–11) | ~~Matriz 21 RNF, PostgreSQL, E2E, carga~~ **entregado**. Evidencia E2E/auditoría regenerada sobre `93a478f`. Resta SLO en ventana real. | `docs/qa/traceability.csv`, `evidencia/e2e.json`, `auditoria_web.json` | #17, C5–C7/C9–C10; #18, demo |
| Lucas (`Falling-Bridge`) | Líder de operación | PROD-01, SCI-03 (#4) | ~~Demo E2E y manual~~ **entregado**. SCI-03 solo avance preparatorio, sin validación empírica. | PR #23 integrado, manual y evidencia | #17, C6/C8/C10; #18, demo |
| Los cinco | — | ACA-04 (#16) | ~~HH, reflexión individual~~ **entregado** (230,35 h, cinco reflexiones). Faltan actas de reuniones contemporáneas. | `Registro_HH.csv`, `Reflexion_*.md` | #16 |
| Los cinco | — | ACA-06 (#18) | ~~Ensayo cronometrado~~ **hecho** (14:35, cinco voces, contingencia). Falta la fecha y sala oficial de la defensa. | `Acta_Ensayo.md` | #18 |

## 3. Estado visible en GitHub

Al 09/12/2026:

- **#14 ACA-02:** abierta, sin comentarios de avance ni PR visible.
- **#15 ACA-03:** abierta, sin comentarios de avance ni PR visible.
- **#12 QA-01:** abierta, sin comentarios de avance ni PR visible.
- **#9–11 ENG:** abiertas, sin comentarios de avance.
- **#4 SCI-03:** solo avance preparatorio; no hay validación empírica.
- **#5–6 DATA:** PR #25 abierto por Diego (`ElPerroGuaton`), aún sin merge.
- **PROD-01:** PR #23 mergeado en la rama `Lucas`, no en `main`.
- **#19 BIZ-01 y #21 REL-01:** abiertas, sin comentarios de avance.

La ausencia de comentarios no prueba que nadie trabaje; prueba que no hay evidencia versionada ni comunicación registrada en la issue.

## 4. Qué falta para el informe E4

| Criterio R4 | Quién debe aportar | Qué falta |
| --- | --- | --- |
| C1 Problema y contexto | Benjamín / Jorge | Cerrar factores del entorno y estado del arte |
| C2 Requisitos | Benjamín | SRS congelado y RF-02 resuelto |
| C3 Alternativas | Jorge | Actualizar supuestos 2027 y declarar pesos como juicios |
| C4 Iteraciones | Jorge | Completar ADR con fecha y efecto |
| C5 Ciencias | Mauro | Revisar 3FN/BCNF y AES-GCM; no certificar |
| C6 Arquitectura | Mauro | Separar entornos y documentar PostgreSQL/rollback |
| C7 Verificación | Mauro / Diego | Repetir regresiones, RNF y validación real |
| C8 Economía | Jorge / Lucas | HH reales, desviaciones y costo de operación |
| C9 Ética | Benjamín / Mauro / Jorge | Licencia, marca, menores y metadatos |
| C10 Operación | Mauro / Lucas | Responsable, respaldo, monitoreo y deuda técnica |
| C11 Conclusiones | Jorge | Completar con reflexión individual |
| C12 Comunicación | Jorge | ABET F.2, referencias y edición final |

## 5. Mensaje sugerido para pedir aportes

> Hola [nombre]. Para cerrar E4 necesito de tu parte [entregable] con evidencia [ruta/PR/SHA] antes de [fecha]. ¿Puedes confirmar si lo tienes o si necesitas ajustar el alcance? Sin ese insumo, la issue [#N] queda bloqueada y el informe debe declarar la brecha.

No se debe pedir “que firmen” un documento que no revisaron. Cada aporte debe venir con su autoría y su evidencia.
