# Reflexión individual · Benjamín

| Campo | Valor |
| --- | --- |
| Integrante | Benjamín Henríquez (`ba-hc`) |
| Rol | Líder técnico; requisitos y coordinación (ACA-02) |
| Período | Septiembre–diciembre de 2026 |
| HH | 37,17 h |

## Qué hice

Como líder técnico, mi trabajo se concentró en los requisitos, la matriz de decisión y la integración.

- **E1/E2:** formulé el problema y los requisitos; participé en la formulación del SRS y en el diseño E2.
- **E3:** integré el SRS IEEE 830 y el paquete verificable.
- **E4:** redacté el SRS v3.0 con RF-02 Mini-IP, RF-14/15/20+, MoSCoW y restricciones medibles; la matriz R4 y los ADR-001..004; y la integración de los PR #26, #38, #40 y #41 en `main`.
- **Release:** la release `v1.0.0` y las notas versionadas.

## Qué aprendí

- Congelar el alcance antes de construir evita re-trabajo: el Mini-IP de 30 ítems reemplazó a la ficha de 12 y cambió RF-02/03.
- La matriz de decisión con sensibilidad (Monte Carlo) muestra que un peso mal puesto no cambia la alternativa ganadora; eso conviene decirlo en la defensa.
- Integrar PRs de cuatro personas encontró los conflictos de plantilla y contexto; enseñó más que escribir el código.

## Qué costó y qué faltó

Lo más costoso fue coordinar tiempos entre los cinco y conseguir la aprobación cruzada del SRS. Faltaron HH de los otros integrantes y la decisión sobre la rama de Diego.

## Qué haría distinto

- Fijar revisores por documento desde el inicio, no al cierre.
- Congelar el instrumento y su licencia antes de escribir el scoring.

## Contribución verificable

| Evidencia | Enlace o ruta | Qué demuestra |
| --- | --- | --- |
| SRS v3.0 | `docs/E4/SRS_v3_Final.md` | 27 RF y 21 RNF con estado y prueba |
| Matriz R4 | `docs/E4/Matriz_R4.md` | Trazabilidad de los 12 criterios |
| ADR-001..004 | `docs/adr/` | Decisiones con trade-offs |
| PR #41 | <https://github.com/ba-hc/orienta-proyecto/pull/41> | Duraciones 89/91 y consulta O*NET |
| Registro HH | `docs/E4/gestion/Registro_HH_Benjamin.csv` | 37,17 h con evidencia por bloque |

## Autoría

| Fecha | Nombre |
| --- | --- |
| 10/12/2026 | Benjamín Henríquez |

Preparado con asistencia de IA y revisado por Benjamín.
