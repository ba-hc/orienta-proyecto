# Plan de ejecución y responsabilidades

Corte: 03/12/2026. El plan distingue fechas verificadas de ventanas propuestas. No hay una fecha oficial de E4/E5 en el repositorio; cualquier fecha de entrega debe confirmarse en el LMS o con el docente.

## 1. Hitos verificados

| Fecha | Hito | Evidencia | Estado |
| --- | --- | --- | --- |
| 08/10/2026 | SRS E1 v1.8 | [SRS E1](../../fuentes/SRS_E1_original.pdf), 49 páginas | Histórico |
| 27/10/2026 | Diseño E2 y revisión R2 | `ba-hc/orienta-grupo9@a92f1fd`, dossier y matriz | Histórico |
| 16/11/2026 | Corte E3 | Commit `e04eb2d`, [manifiesto](../../../entrega/manifest.json) | Histórico |
| 23/11/2026 | Regularización H1 | Commit `e0c075a`, [docs/H1](../../H1/README.md) | Histórico |
| 30/11/2026 | Apertura de las 21 issues | GitHub, timestamps entre 15:54 y 15:56 UTC | Histórico |
| 03/12/2026 | Recuperación del paquete E2 | Commit `c34f420`, [procedencia](../../antecedentes/PROCEDENCIA_E2.md) | Verificado |

## 2. Frentes y responsables

Las asignaciones provienen de GitHub al 03/12/2026. «En este cambio» indica el trabajo documental de esta rama; no implica que la issue esté cerrada.

| Frente | Issues | Responsable | Entregable | Estado |
| --- | --- | --- | --- | --- |
| Antecedentes y documentación | [ACA-01](https://github.com/ba-hc/orienta-proyecto/issues/13) | JorshSlimming | Paquete E2, inventario y enlaces | Verificado en esta rama |
| Gestión, riesgos y costos | [ACA-04](https://github.com/ba-hc/orienta-proyecto/issues/16) | JorshSlimming | Plan, matriz, bitácora y HH | Parcial: faltan HH y actas |
| Informe E4 | [ACA-05](https://github.com/ba-hc/orienta-proyecto/issues/17) | JorshSlimming | Informe y manifiesto | Depende de ACA-02/03/04 y evidencia técnica |
| Defensa E5 | [ACA-06](https://github.com/ba-hc/orienta-proyecto/issues/18) | JorshSlimming | Guion, demo y ensayo | Depende de PROD-01, QA-01 y ACA-05 |
| SRS y decisiones | ACA-02 | ba-hc | SRS final congelado | Fuera de esta rama |
| Validación externa | ACA-03 | ElPerroGuaton | Sesiones y análisis | Bloqueada por personas |
| Flujo y producto | PROD-01 | Falling-Bridge | Recorrido completo e informe | Fuera de esta rama |
| Regresiones y RNF | QA-01 | mauromg18 | Matriz y pruebas | Fuera de esta rama |

## 3. Dependencias

| Trabajo | Necesita | Efecto si falta |
| --- | --- | --- |
| ACA-05 | Capítulos de ACA-02, ACA-03 y ACA-04; evidencia de PROD-01/QA-01 | Informe incompleto; no se puede declarar cierre |
| ACA-06 | Demo estable de PROD-01; RNF de QA-01; informe ACA-05 | Ensayo sin recorrido completo o sin cifras verificables |
| ACA-04 | Horas por integrante, actas y reflexiones | Plan sin ejecución real; no se cumple la aceptación |
| E5 | Fecha oficial, sala/enlace y disponibilidad de los cinco | No se puede agendar ensayo ni defensa |

## 4. Ventanas propuestas

La replanificación de E3 usó semanas S15–S18. Se conservan como referencia relativa, no como calendario oficial.

| Ventana | Trabajo | Criterio de salida |
| --- | --- | --- |
| S15–S16 | Cerrar antecedentes, SRS y validación pendiente | Paquete E2 autosuficiente; SRS congelado; validación con evidencia o declaración de ausencia |
| S16 | Must, defectos y segunda verificación | Sin bloqueantes; pruebas repetidas sobre el cambio |
| S17 | Informe E4, costos ejecutados y continuidad | Revisión cruzada y entrega oficial |
| S17–S18 | Ensayo de cinco voces y demo E5 | 15 min + preguntas; contingencia probada |

## 5. Horas y capacidad

La línea base de E1 fija 400 HH planificadas y 100 HH de reserva. Jorge registra 88 h; los otros cuatro integrantes aún no aportan registro. El tiempo del agente no es HH humana y no se suma a la capacidad del equipo.

| Concepto | Horas | Estado |
| --- | ---: | --- |
| Plan E1 | 400 | Línea base |
| Reserva E1 | 100 | Línea base |
| Ejecutado registrado | 88 | Solo Jorge: E1 18, E2 12, E3 8, E4/E5 50 |
| Variación de Jorge | +8 | Preliminar sobre 80 HH planificadas; no representa al equipo |

El resumen por integrante está en [Registro_HH.csv](Registro_HH.csv) y el detalle por bloque en [Plantilla_Registro_HH.md](Plantilla_Registro_HH.md), con la [planilla personal de Jorge](Registro_HH_Jorge.csv). El registro de Jorge suma 88 h. Cada fila debe completarse con período, horas, evidencia y validación de la persona. No se completa por inferencia.

## 6. Qué falta para cerrar ACA-04

- [ ] Registrar horas reales por integrante, con período y respaldo.
- [ ] Adjuntar actas de reuniones con fecha, participantes, acuerdos y responsables.
- [ ] Adjuntar una reflexión individual por integrante.
- [ ] Confirmar la fecha oficial de E4/E5 y actualizar las ventanas.
- [ ] Revisar la matriz de riesgos con el equipo y asignar dueños aceptados.
- [ ] Contrastar al menos una alternativa de operación con cotización o fuente verificable.

Los dos últimos puntos pueden documentarse con supuestos, pero no convertirse en compromiso sin responsable.
