# Orienta · Especificación de requisitos · versión 3.0 (E4)

Grupo 9 · Proyecto Informático · DIICC · Universidad de Concepción · 10 de diciembre de 2026 · Issue ACA-02 (#14).

Este documento **congela el alcance construido** al cierre de E4. No reescribe los antecedentes: el SRS v1.8 de E1 sigue en [`docs/fuentes/SRS_E1_original.pdf`](../fuentes/SRS_E1_original.pdf) y la versión 2.0 de E3 en [`docs/E3/SRS_IEEE830_E3.md`](../E3/SRS_IEEE830_E3.md). Las secciones 1 a 14 de la plantilla IEEE 830 conservan la estructura de la versión 2.0. Aquí solo se registra lo que cambió y el estado de cada requisito contra el código de `main`.

> **Estado de aprobación:** borrador consolidado con asistencia de IA. Falta la **aprobación cruzada** de los responsables de cada área, que exige el criterio de aceptación de ACA-02. No se declara aprobado.

## Control de cambios

| Versión | Fecha | Cambio y fuente |
| --- | --- | --- |
| 1.8 | 08/10/2026 | Línea base E1: 17 RF y 21 RNF |
| 2.0 | 16/11/2026 | RF atómicos, RF-18 importación, RF-19 supresión, construcción E3 |
| **3.0** | **10/12/2026** | RF-02/03 pasan al Mini-IP de 30 ítems (SCI-01/02). RF-14 y RF-15 pasan de Could/Won't a implementados. Se agregan RF-20 a RF-27 (privacidad, sugerencias, institucional, operación). RNF medidos sobre PostgreSQL (QA-01). Se suman ADR-001 a ADR-004 y la sensibilidad de la matriz. |

## 1. Alcance v3.0

**Incluye:**

- Acceso por alias con consentimiento versionado y tramo de edad.
- Cuestionario O*NET® Interest Profiler (Mini-IP) en español, sin modificaciones (30 ítems), con perfil RIASEC versionado.
- Sugerencias de ocupaciones por afinidad, solo con mappings aprobados por doble revisión.
- Prioridades.
- Catálogo UdeC 2027 de 91 ofertas en 3 campus, con aranceles 2026 de fuente oficial.
- Guardados, comparación factual de dos ofertas, informe PDF y exportación de datos propios.
- Supresión, retención y lápidas de supresión.
- Panel institucional con cursos, invitaciones de un uso, cupos y agregados con k ≥ 10.
- Cola durable, respaldos cifrados y operación con Docker y PostgreSQL.

**Excluye:**

- RUT, nombre, correo y fecha de nacimiento.
- Diagnóstico psicológico.
- Ranking de carreras o de estudiantes y porcentaje global de compatibilidad.
- Chat con IA, pago en línea y postulación oficial.
- Validación psicométrica chilena: SCI-03 sigue bloqueado.

El sistema no implica aprobación ni patrocinio de la UdeC.

## 2. Requisitos funcionales

Estados: **Implementado** (código y pruebas en `main`), **Parcial**, **Excluido**. «Prueba» indica el archivo de `tests/` que lo cubre.

| ID | Requisito | MoSCoW | Criterio Dado / Cuando / Entonces | Estado | Prueba |
| --- | --- | --- | --- | --- | --- |
| RF-01 | Crear y acceder a proceso propio | M | Dado un alias nuevo, un tramo ≥ 14 y el aviso aceptado, cuando confirma, obtiene su proceso; credencial incorrecta no da acceso | Implementado | `test_workflow`, `test_privacy_security` |
| RF-02 | Registrar respuestas versionadas | M | Dados los 30 ítems Mini-IP (0–4), cuando guarda, se cifran por ítem y versión `ONET-MINI-IP-ES-V1`; parciales se reanudan y valores inválidos no se guardan | Implementado | `test_riasec_scoring`, `test_workflow` |
| RF-03 | Mostrar perfil RIASEC con límites | M | Dados los 30 ítems, cuando consulta, ve seis puntajes 0–20 con empates explícitos y aviso de no diagnóstico; con faltantes no hay perfil | Implementado | `test_riasec_scoring`, `test_qa_gates` |
| RF-04 | Registrar prioridad por dimensión | M | Ubicación, duración, arancel y empleabilidad; vacío = sin definir | Implementado | `test_workflow` |
| RF-05 | Filtrar catálogo UdeC 2027 | M | Filtra por campus, código o nombre | Implementado | `test_workflow` (regresión de contexto) |
| RF-06 | Mostrar ficha y procedencia | M | Muestra fuente, fecha, período y faltantes; una ausencia nunca se muestra como 0 | Implementado | `test_workflow`, `test_data01` |
| RF-07a/b | Incorporar y retirar guardados | M | Idempotente; retira solo lo propio | Implementado | `test_workflow` |
| RF-08 | Seleccionar par distinto | M | Una selección incompleta o igual se rechaza y conserva el par anterior | Implementado | `test_qa_gates` |
| RF-09/10 | Comparación factual y faltantes | M | Diferencias solo homologables (unidad, período, ciclo); sin ganador | Implementado | `test_workflow`, `test_data01` |
| RF-11 | Recuperar estado propio | M | Sale y vuelve; un ID ajeno responde 404 | Implementado | `test_workflow`, `test_privacy_security` |
| RF-12a | Editar prioridad existente | S | Queda un único nivel actualizado | Implementado | `test_qa_gates` |
| RF-12b | Recalcular al editar | S | El resalte sigue a la prioridad sin rehacer el par. Al editar respuestas completas, **el perfil se recalcula en la misma transacción** (corrige un defecto de `824ccd4`) | Implementado | `test_qa_gates` |
| RF-13 | Mostrar avance | S | El panel muestra respuestas, prioridades, guardados, comparación e informe | Implementado | `test_qa_gates` |
| RF-14 | Exportar resumen propio | S (antes C) | PDF versionado y exportación JSON de todos los datos propios | Implementado | `test_prod03`, `test_privacy_security` |
| RF-15 | Panel institucional | S (antes W) | Solo agregados de estudiantes que autorizan, con k ≥ 10; sin respuestas, alias ni ranking | Implementado | `test_prod02` |
| RF-16 | Chat IA | W | — | Excluido | — |
| RF-17 | Ranking global | W | — | Excluido | `test_prod02` verifica que no existe |
| RF-18 | Importar catálogo controlado | M | En seco por defecto, atómico, idempotente | Implementado | `test_workflow`, `test_operations` |
| RF-19 | Suprimir cuenta y proceso | M | Confirmación literal; la lápida se reaplica tras restaurar | Implementado | `test_workflow`, `test_privacy_security` |
| RF-20 | Consentimiento y tramo de edad | M (nuevo) | Aviso versionado; un menor de 14 solo entra con invitación que registra la autorización del representante | Implementado | `test_privacy_security`, `test_prod02` |
| RF-21 | Sugerencias de ocupaciones | S (nuevo) | Desde el `RiasecResult` propio; solo mappings aprobados con doble revisión; perfil plano o incompleto sin afinidad | Implementado; **sin datos O*NET reales cargados** | `test_prod03`, `test_data02` |
| RF-22 | Cursos, invitaciones y cupos | S (nuevo) | Invitación de un uso con caducidad; con el cupo agotado se rechaza sin consumirla | Implementado | `test_prod02` |
| RF-23 | Segundo factor del personal | M (nuevo) | TOTP obligatorio para staff y roles institucionales | Implementado | `test_privacy_security` |
| RF-24 | Retención | S (nuevo) | Supresión de cuentas inactivas tras `ORIENTA_RETENTION_DAYS` (plazo provisional) | Implementado | `test_privacy_security` |
| RF-25 | Respaldo y restauración | S (nuevo) | Cifrado, verificado; la restauración reaplica supresiones | Implementado | `test_operations`, simulacro |
| RF-26 | Enriquecimiento con rollback | S (nuevo) | Lote atómico, revertible al estado exacto anterior | Implementado | `test_data01` |
| RF-27 | Doble revisión de mappings | S (nuevo) | Dos revisores distintos del autor; un rechazo bloquea | Implementado | `test_data02` |

## 3. Requisitos no funcionales

Los 21 RNF y sus umbrales no cambian respecto de la versión 2.0. Su verificación vigente, con entorno, SHA, fecha, evidencia y veredicto, está en [`docs/qa/traceability.csv`](../qa/traceability.csv) y se resume en [`docs/qa/QA_Gates_Report.md`](../qa/QA_Gates_Report.md). Las mediciones SQLite de E3 no se reutilizan como PostgreSQL.

## 4. Restricciones de diseño

Se mantienen RC-01 a RC-07 de la versión 2.0. Hay dos precisiones nuevas:

- **RC-03 (privacidad):** ahora se materializa en ENG-02. Ver la [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md); la Ley 21.719 rige desde el 15-10-2027 según la Ley 21.855.
- **RC-05 (instrumento):** el Mini-IP se usa sin modificaciones bajo CC BY-ND 4.0, con la atribución visible. Cualquier adaptación exigiría la O*NET Tools Developer License y validar el producto (BIZ-01, SCI-03).

## 5. Alternativas, matriz y sensibilidad

Las tres alternativas de E2 (ALT-1 monolito con estado propio, ALT-2 frontend/backend separados, ALT-3 proveedor vocacional) y sus pesos están en [`docs/antecedentes/Matriz_Decision_E2.csv`](../antecedentes/Matriz_Decision_E2.csv). Ese archivo se conserva sin cambios.

El análisis de sensibilidad (`herramientas/sensibilidad_matriz.py` → [`evidencia/sensibilidad_matriz.json`](../../evidencia/sensibilidad_matriz.json)) da:

- **Puntaje base:** ALT-1 3,95 · ALT-2 3,60 · ALT-3 2,20.
- **Mover un peso ±10 puntos**, renormalizando el resto, no cambia el ganador en ninguno de los 7 criterios.
- **Umbral de cambio:** la única forma de que gane otra alternativa es subir *Evolución independiente* (EVO) de 5 a **20** puntos; entonces gana ALT-2. Ningún otro criterio cambia el ganador en todo su rango 0–100.
- **Monte Carlo:** 10 000 corridas con cada peso perturbado ±50 % (semilla 20261210). ALT-1 gana en **10 000 de 10 000**.

**Lectura:** la decisión es robusta frente a la incertidumbre de los pesos. Solo se revisaría si el equipo valorara la evolución independiente de cliente y API cuatro veces más que hoy. Los puntajes siguen siendo juicios de ingeniería, no un benchmark.

## 6. Decisiones de arquitectura (ADR)

| ADR | Decisión | Fecha | Estado |
| --- | --- | --- | --- |
| [ADR-001](../adr/ADR-001-postgresql-y-entornos.md) | PostgreSQL, configuración por entorno y Docker | 2026-12-10 | Aceptada |
| [ADR-002](../adr/ADR-002-cola-durable-en-base-de-datos.md) | Cola durable en la base; PDF individual síncrono | 2026-12-10 | Aceptada |
| [ADR-003](../adr/ADR-003-sugerencias-desde-perfil-persistido.md) | Sugerencias desde el perfil persistido; entrada manual solo para personal | 2026-12-10 | Aceptada |
| [ADR-004](../adr/ADR-004-tenant-por-establecimiento.md) | Tenant lógico por establecimiento con agregados k ≥ 10 | 2026-12-10 | Aceptada |

Cada ADR registra alternativas, trade-offs y consecuencias. Las decisiones anteriores (monolito ALT-1, catálogo atómico, supresión propia) están en el dossier E2 y en las iteraciones de E3.

## 7. Trazabilidad

Necesidad → RF → RNF → componente → prueba → evidencia:

- Requisitos de E3: [`docs/E3/Trazabilidad_RF_RB.md`](../E3/Trazabilidad_RF_RB.md).
- RF-20 a RF-27: la columna «Prueba» de la §2.
- RNF: [`docs/qa/traceability.csv`](../qa/traceability.csv).

## 8. Pendientes que este SRS no cierra

- Aprobación cruzada del SRS por cada responsable de área.
- Validación con usuarios (RNF-U02, ACA-03), que **queda pendiente** por decisión del coordinador.
- Validación psicométrica chilena (SCI-03).
- Snapshot O*NET licenciado y mappings curados con doble revisión real (DATA-02).
- Duración de las ofertas: 3 de 91 con fuente oficial (DATA-01).
