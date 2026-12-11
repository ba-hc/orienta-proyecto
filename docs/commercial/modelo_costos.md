# Modelo de costos y margen · hipótesis de operación

- **Versión:** 1 · 10-12-2026 · Issues BIZ-02 (#20) y ACA-04 (#16)
- **Naturaleza:** cotización de referencia con precios públicos del proveedor, consultados el 10-12-2026 en <https://render.com/pricing> y en resúmenes secundarios de esa página. **No es un contrato.** Antes de contratar hay que confirmar los precios vigentes y la región (ver BIZ-01, DP-5: Render no tiene región en Sudamérica, lo que implica transferencia internacional).
- **Precio de venta:** hipótesis de BIZ-02 ([offer.md](offer.md)), sin conversión medida.

## 1. Infraestructura mínima de un piloto (Render, plan Hobby)

| Componente | Instancia | USD/mes | Nota |
| --- | --- | --- | --- |
| Web (Gunicorn, imagen `Dockerfile`) | Standard (1 CPU) | 25 | Corregido el 10-12-2026: con la demanda medida (7,2–7,6 ms de CPU por operación) un curso de 50 sesiones usa 0,38 vCPU; una Starter de 0,5 CPU quedaría en ρ ≈ 0,76, sobre el objetivo de 0,6 (informe E4 §4.3) |
| Worker de la cola (`entrypoint worker`) | Starter | 7 | |
| PostgreSQL | Basic-1gb | 19 | La versión mayor debe coincidir con la del cliente `pg_dump` de la imagen (17) |
| Almacenamiento de BD (5 GB a USD 0,30/GB) | — | 1,5 | |
| Tareas programadas (`respaldar`, `revisar_alertas`, `encolar retention_purge`) | Cron jobs | ~1–3 | Mínimo USD 1 por servicio cron |
| Dominio y TLS | — | ~1 | TLS administrado por el proveedor |
| **Total** | | **≈ USD 55–57/mes** | Sin réplica ni alta disponibilidad. Con la web Starter original eran USD 37–39 |

Para cumplir el SLO de 99,5 % con margen, conviene además un workspace Pro (USD 25 por usuario al mes): **≈ USD 80–110/mes**. Para 200 sesiones simultáneas se estiman 3 instancias web de 1 CPU (informe E4 §4.3, Tabla 19), lo que hay que verificar midiendo en el proveedor.

## 2. Margen por establecimiento (hipótesis)

Supuestos: piloto de **un curso de 45 estudiantes** a precio medio de **CLP 7.000** por estudiante al año, con el mínimo contractual de **CLP 450.000** por establecimiento ([offer.md](offer.md)).

- Ingreso anual por establecimiento: máx(45 × 7.000; 450.000) = **CLP 450.000**. El mínimo domina hasta 64 estudiantes.
- Costo de infraestructura anual del escenario mínimo: 12 × USD 56 ≈ **USD 672** (≈ CLP 696 000 al dólar observado de CLP 1 035,90 del 7-12-2026), compartido entre todos los establecimientos.
- **Punto de equilibrio de la infraestructura:** con cualquier tipo de cambio razonable, 1 o 2 establecimientos cubren el escenario mínimo. El costo dominante no es la infraestructura sino **las horas de soporte, la capacitación y la revisión legal**, que no están cotizadas (ver §3).

No se convierte a CLP con un tipo de cambio fijo en este documento. Al cotizar hay que usar el valor del dólar observado del día.

## 3. Costos no cotizados (bloquean una conclusión económica)

| Costo | Por qué falta | Dueño |
| --- | --- | --- |
| Asesoría legal (contratos, DPIA, PI) | BIZ-01, sin cotizar | Equipo |
| Validación psicométrica (SCI-03) | Profesional, ética y muestra | Equipo / institución |
| Soporte N1–N3 y capacitación | Horas reales sin medir (ACA-04) | Equipo |
| Constitución de la sociedad y contabilidad | CT-1 de la checklist legal | Equipo |

## 4. Lectura

La infraestructura no es la barrera: menos de USD 60 al mes alcanzan para un piloto con datos reales una vez cerrados los gates. La viabilidad depende de los costos humanos y legales y de que el precio hipotético se confirme con compradores reales. Este modelo **no** demuestra rentabilidad.
