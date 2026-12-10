# Reflexión individual · Mauro

| Campo | Valor |
| --- | --- |
| Integrante | Mauro (`mauromg18`) |
| Rol | Líder de datos y seguridad; ingeniería y QA (ENG-01/02/03, QA-01) |
| Período | Septiembre–diciembre de 2026 |
| HH | 37,67 h |

## Qué hice

Como líder de datos y seguridad, mi trabajo se concentró en la infraestructura, la verificación y la seguridad.

- **E1/E2:** modelo de datos (3FN/BCNF), PoC y diseño E2.
- **E3:** migración a PostgreSQL 17, settings por entorno, Docker y CI sobre PostgreSQL; cola durable, sondas, alertas y respaldos cifrados.
- **QA-01:** regresiones reales, matriz de 21 RNF con SHA, fecha y entorno; E2E en tres motores; carga de 50 y 200 sesiones en PostgreSQL.
- **SCI-04 / #28:** regeneración de la evidencia E2E y auditoría sobre `93a478f`; cotejo de aranceles (92 filas).

## Qué aprendí

- La CI en SQLite ocultaba defectos que PostgreSQL detectó (período de arancel que superaba `varchar(35)`, `FOR UPDATE` con outer join). Correr la CI sobre la base de producción desde el primer día ahorraba ese trabajo.
- Un «APROBADO» sin ejecución que lo respalde no vale: la primera versión de la matriz marcaba aprobado cosas que la CI fallaba.
- Regenerar la evidencia con SHA y fecha es lo que la vuelve verificable; sin eso, un `e2e.json` no acredita nada.

## Qué costó y qué faltó

Lo más costoso fue conseguir que la CI corrigiera los defectos que PostgreSQL descubría, y que WebKit pasara el assert de la comparación en el primer intento.

## Qué haría distinto

- Ejecutar el E2E contra el `main` congelado antes de declararlo listo.
- Fijar el bundle de axe-core como parte de la instalación, no descargarlo a mano.

## Contribución verificable

| Evidencia | Enlace o ruta | Qué demuestra |
| --- | --- | --- |
| traceability.csv | `docs/qa/traceability.csv` | 21 RNF con SHA, fecha y veredicto |
| QA_Gates_Report | `docs/qa/QA_Gates_Report.md` | 12 RNF cumplen, 7 parciales, 2 pendientes |
| E2E | `evidencia/e2e.json` | 6/6 PASS sobre `93a478f` |
| Auditoría | `evidencia/auditoria_web.json` | 18 pantallas, 0 violaciones axe |
| Registro HH | `docs/E4/gestion/Registro_HH_Mauro.csv` | 37,67 h con evidencia por bloque |

## Autoría

| Fecha | Nombre |
| --- | --- |
| 10/12/2026 | Mauro |

Preparado con asistencia de IA y revisado por Mauro.
