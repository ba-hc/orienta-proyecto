# ADR-002 · Cola durable en la base de datos

- **Estado:** aceptada
- **Fecha:** 2026-12-10
- **Issue:** ENG-03 (#11) · PR #33
- **Autores:** propuesta inicial de @mauromg18 (`f72b7a0`, cola en memoria); reemplazo e integración en el mismo PR.

## Contexto

ENG-03 pide una cola idempotente para PDF/ETL, con reintentos y una DLQ sin datos personales. La propuesta inicial guardaba los trabajos en un diccionario de Python: se perdían al reiniciar, no se compartían entre los workers de Gunicorn y la DLQ copiaba el `tenant_id`.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Celery + Redis/RabbitMQ | Estándar; planificación y monitoreo maduros | Dos servicios más que operar y pagar para un volumen de decenas de trabajos al día |
| **B. Tabla `Job` en PostgreSQL con `SKIP LOCKED`** | Sin infraestructura nueva; transaccional con los datos; se respalda junto a la base | Menor rendimiento que un broker. No conviene para miles de trabajos por segundo. |
| C. Cola en memoria (propuesta inicial) | Simple | No es durable ni compartida; no cumple el issue |

## Decisión

Se adopta **B**:

- **Modelo `Job`:** clave idempotente única, que en importaciones incluye el hash del archivo. Reintentos a los 10 s, 60 s, 300 s y 900 s; `PermanentJobError` envía el trabajo directo a la DLQ. Los trabajos de un worker caído se recuperan.
- **Errores:** se registra solo la clase de la excepción.
- **Payload:** se rechazan las claves con datos personales (`alias`, `email`, `rut`…).
- **Worker y observabilidad:** `procesar_trabajos` deja un latido en `WorkerHeartbeat`. `/health/ready/`, `/ops/metrics` y `revisar_alertas` leen el estado de la cola.

### PDF del estudiante: sigue síncrono

El informe individual (`/proceso/<id>/informe.pdf`) se genera en la misma petición. Es un PDF de una página, generado sin dependencias, cuyo tiempo de respuesta se mide en la prueba de carga de QA-01. Encolarlo agregaría estado y una página de espera sin un beneficio medible. Los trabajos pesados o masivos sí van a la cola: importación del catálogo, retención y reportes institucionales de PROD-02.

## Consecuencias

- El volumen esperado (un catálogo por ciclo, purgas semanales, reportes por cohorte) cabe holgadamente en la base.
- Si el volumen crece en órdenes de magnitud, la interfaz `enqueue`/`handler` permite migrar a un broker sin tocar los handlers.
- Verificación: `tests/test_operations.py` cubre idempotencia, rechazo de PII, reintentos, DLQ, recuperación, confinamiento de rutas, sondas, métricas y alertas. El job `docker` de la CI encola, procesa, respalda y restaura dentro de la imagen.
