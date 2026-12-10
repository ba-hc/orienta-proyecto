# Runbook Operacional, Confiabilidad (SLO) y Simulacro de Recuperación (Orienta)

- **Versión:** 1.0
- **Fecha:** 2026-12-10
- **SLO Objetivo:** Disponibilidad mensual $\ge 99.5\%$ (presupuesto de error máximo: $3.6\text{ horas/mes}$).
- **Objetivos de Recuperación:** $\text{RPO} \le 24\text{ horas}$ | $\text{RTO} \le 4\text{ horas}$.

---

## 1. Arquitectura de Cola Durable Idempotente (PDF / ETL) y DLQ sin PII

Para evitar bloqueos HTTP durante la exportación de reportes PDF y procesos ETL del catálogo UdeC (`herramientas/exportar_documentos.py`, `herramientas/importar_catalogo.py`):
- **Cola Durable:** Tabla transaccional en PostgreSQL (`orienta.jobs`) con bloqueo optimista (`SELECT ... FOR UPDATE SKIP LOCKED`), garantizando persistencia ante reinicios sin requerir infraestructura adicional en el tier actual.
- **Idempotencia:** Cada tarea exige una clave única `idempotency_key` (hash SHA-256 de `tenant_id + tipo_tarea + parametros_canonicos`). Si se reenvía una solicitud duplicada, el sistema retorna el resultado previo sin reprocesar.
- **Reintentos y Dead-Letter Queue (DLQ):** Política de *exponential backoff* (3 intentos: $10\text{s}$, $60\text{s}$, $300\text{s}$). Al agotar intentos, el registro pasa a estado `DLQ` almacenando únicamente el código de error técnico y `job_id`, **eliminando cualquier dato personal (PII)** del payload de diagnóstico.

---

## 2. Monitoreo, Métricas y Alertas con Responsable

| Señal Monitoreada | Herramienta / Endpoint | Umbral de Alerta | Responsable Asignado | Tiempo de Respuesta |
| :--- | :--- | :--- | :--- | :--- |
| **Uptime / Salud HTTP** | Endpoint `/healthz/` + UptimeRobot / GitHub Scheduled Check | 2 fallos consecutivos (HTTP $\neq 200$) | Operador de Turno (`OPS-01`) | $\le 15\text{ min}$ |
| **Latencia y Tasa de Error** | Logs estructurados Gunicorn / Django | Latencia $p_{95} > 800\text{ ms}$ o HTTP 5xx $> 1\%$ en $5\text{ min}$ | Líder Técnico (`ENG-01`) | $\le 30\text{ min}$ |
| **Base de Datos y Cola** | `pg_isready` + conteo de tareas en estado `DLQ` | Conexiones $> 80\%$ o `DLQ > 5` tareas en $10\text{ min}$ | Responsable BD (`ENG-01`) | $\le 30\text{ min}$ |
| **Certificado TLS** | Verificación automática SSL/TLS | Expiración $< 14\text{ días}$ | Infraestructura (`PROD-02`) | $\le 24\text{ horas}$ |
| **Respaldo (Backup)** | Job diario `pg_dump` comprimido | Ausencia de snapshot exitoso en últimas $24\text{ horas}$ | Infraestructura (`PROD-02`) | $\le 2\text{ horas}$ |

---

## 3. Procedimientos Operativos Estándar (SOP)

### 3.1. Despliegue (Deploy)
1. Verificar que el pipeline CI (`GitHub Actions`) esté en verde en `main`.
2. Ejecutar respaldo preventivo antes de migrar:
   ```bash
   pg_dump "$DATABASE_URL" -Fc -f "backup_pre_deploy_$(date +%Y%m%d_%H%M).dump"