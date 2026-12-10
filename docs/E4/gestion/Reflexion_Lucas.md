# Reflexión individual · Lucas

| Campo | Valor |
| --- | --- |
| Integrante | Lucas (`Falling-Bridge`) |
| Rol | Líder de operación; operación y producto (PROD-01/02, ENG-03) |
| Período | Septiembre–diciembre de 2026 |
| HH | 35,34 h |

## Qué hice

Como líder de operación, mi trabajo se concentró en el flujo del estudiante, la continuidad y la demo.

- **E1/E2:** runbook de operación y despliegue local.
- **E3:** cola durable, respaldos cifrados, restauración verificada (RTO 0,188 s); flujo estudiante PROD-01 y panel institucional PROD-02.
- **E4/E5:** preparación de la demo de la defensa, guion y contingencia; cotejo de aranceles y validación de la oferta.

## Qué aprendí

- Un RTO medido (0,188 s) no es lo mismo que un RTO garantizado: falta un segundo operador que ejecute el runbook con cronómetro.
- La demo end-to-end encontró los huecos que las pruebas unitarias no: la comparación necesita las dos ofertas guardadas y la prioridad declarada para renderizar.
- El precio de venta es una hipótesis hasta que alguien lo convierte; las encuestas dan disposición, no conversión.

## Qué costó y qué faltó

Lo más costoso fue mantener la demo estable en tres motores y que el servidor de prueba levantara sin datos de más. La contingencia (PDF local del catálogo) se probó con una caída del servicio.

## Qué haría distinto

- Documentar la demo como un guion reproducible desde el primer día.
- Contratar el hosting antes de la defensa para medir el SLO real.

## Contribución verificable

| Evidencia | Enlace o ruta | Qué demuestra |
| --- | --- | --- |
| Runbook | `docs/operations/runbook.md` | Despliegue, respaldo, restauración, incidentes |
| Restauración | `evidencia/restauracion_postgresql.json` | RTO 0,188 s, 360 procesos |
| PROD-01 | `docs/E3/PROD01_Cierre.md` | Flujo estudiante E2E |
| offer.md | `docs/commercial/offer.md` | 10 encuestas de compradores |
| Registro HH | `docs/E4/gestion/Registro_HH_Lucas.csv` | 35,34 h con evidencia por bloque |

## Autoría

| Fecha | Nombre |
| --- | --- |
| 10/12/2026 | Lucas |

Preparado con asistencia de IA y revisado por Lucas.
