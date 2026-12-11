# Costos y costo-beneficio E4

Corte: 03/12/2026. Moneda: CLP. No se declara un gasto total cero: la ejecución local usa equipo, energía y accesos ya disponibles. No hay desembolsos nuevos acreditados en E4.

## 1. Presupuesto y ejecución

| Partida | Estimación E1 | Ejecutado acreditado | Lectura E4 |
| --- | ---: | ---: | --- |
| Horas del equipo | 400 HH + 100 HH de reserva | Sin registro por integrante | No se calcula variación sin bitácoras; el tiempo del agente no es HH humana |
| Valorización del esfuerzo | CLP 9.240.000 con tarifas sin fuente | No pagado | Se usa sensibilidad uniforme, no una nómina |
| Hosting/BD | CLP 30.000 | CLP 0 nuevo | Hardware existente; sin servicio contratado |
| Dominio/DNS | CLP 15.000 | CLP 0 | Fuera de alcance; localhost no lo requiere |
| Logística de validación | CLP 20.000 | CLP 0 | No hubo sesiones ni compras |
| Contingencia/licencias | CLP 35.000 | CLP 0 nuevo | Dependencias libres; no se compró instrumento |
| Recuperación E2 (ACA-01) | No prevista | CLP 0 | Copia local; 5,3 MB adicionales en Git |
| Caja máxima | CLP 100.000 | CLP 0 de desembolso nuevo | Techo interno de E1, no financiamiento demostrado |

## 2. Valorización horaria

La referencia de E3 se mantiene: ingreso de egresados de Informática citado por Admisión UdeC, CLP 2,5–3,0 millones mensuales, convertido a 182 h/mes (42 × 52 / 12). Tarifa referencial: CLP 13.736–16.484 por hora. Para 400 HH: CLP 5.494.400–6.593.600.

Ese rango es una sensibilidad, no una cotización ni un salario pagado. No incluye impuestos, cotizaciones ni costos de contratación. La estimación original de CLP 9.240.000 se conserva como referencia histórica, no como ejecución.

## 3. Costo de la recuperación E2

| Concepto | Costo incremental | Nota |
| --- | ---: | --- |
| Copia y verificación | CLP 0 | Trabajo local; sin servicio nuevo |
| Almacenamiento en Git | CLP 0 directo | 5,3 MB; el repositorio ya existe |
| Licencias | CLP 0 | No se compró material; la licencia de redistribución sigue sin resolver |
| Reejecución de la PoC | No realizada | No se contabiliza como gasto ni como evidencia nueva |

## 4. Costo-beneficio

No se monetizan beneficios de retención, claridad vocacional ni ahorro de tiempo: no hay evidencia causal ni validación con estudiantes. El beneficio verificable es documental: E2 pasó de tener activos faltantes y enlaces rotos a un paquete con 79 activos inventariados, hashes y 51 enlaces locales sin errores.

La comparación de alternativas sigue abierta:

| Alternativa | Costo conocido | Costo desconocido | Decisión |
| --- | --- | --- | --- |
| A. Demo local | Equipo existente y horas del responsable | Horas de operación y soporte | Viable para E5; no es operación permanente |
| B. Servicio público | Infraestructura, TLS, respaldo y monitoreo | Cotizaciones, soporte, cumplimiento y datos de menores | No asumir sin responsable, presupuesto y gates |

No se presenta la proyección de CLP 123.250/mes de E1 como precio confirmado. Cualquier costo operativo requiere cotización y una persona que lo acepte.

## 4 bis. Cotización de la alternativa B (10/12/2026)

La alternativa B ya tiene una fuente verificable: precios públicos de Render consultados el 10/12/2026. El detalle está en [`docs/commercial/modelo_costos.md`](../../commercial/modelo_costos.md).

- **Piloto mínimo** (web, worker, PostgreSQL 1 GB, cron y dominio): **≈ USD 55–57/mes**. La cotización inicial (USD 37–39) suponía una web de 0,5 CPU; la medición de demanda de CPU del informe E4 (§4.3) mostró que un curso de 50 sesiones necesita una de 1 CPU.
- **Con margen para el SLO de 99,5 %:** ≈ USD 90–110/mes.
- **No cubre:** horas de soporte, asesoría legal ni validación psicométrica.
- **Condición:** usar Render implica transferencia internacional de datos (BIZ-01). La cotización no compromete gasto.

## 5. Qué falta

- [ ] Registrar HH reales por integrante.
- [x] Adjuntar cotización o fuente verificable para la alternativa B (§4 bis; falta que alguien la acepte).
- [ ] Confirmar si el hosting y el dominio siguen fuera de alcance.
- [ ] Revisar la sensibilidad horaria con el equipo.
- [ ] Separar el costo académico del costo de una operación real.

Sin esos insumos, el costo-beneficio se declara **cualitativo y parcial**, no una conclusión económica cerrada.
