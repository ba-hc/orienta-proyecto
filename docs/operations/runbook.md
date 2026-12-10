# Runbook de operación · Orienta

- **Versión:** 2 · 10-12-2026 · Issue ENG-03 (#11) · PR #33
- **Versión 1:** borrador de @mauromg18 (`f72b7a0`), que quedó cortado en la sección de despliegue. Esta versión lo completa y lo ajusta a lo que el código realmente hace.
- **Estado:** listo para usar con datos sintéticos. El segundo operador (Diego) ejecutó la instalación limpia el 10-12-2026 (§9 bis) y el runbook completo con cronómetro; los responsables nominales de la §3 los asigna el equipo.

## 1. Arquitectura operativa

| Componente | Qué es | Dónde está definido |
| --- | --- | --- |
| `web` | Gunicorn + Django, sin privilegios, estáticos con WhiteNoise | `Dockerfile`, `docker/entrypoint.sh web` |
| `worker` | Cola durable: importaciones, retención y reportes institucionales | `docker/entrypoint.sh worker` → `procesar_trabajos` |
| `db` | PostgreSQL 16 (gestionado en producción) | `docker-compose.yml` / proveedor |
| Volumen de estado | `/var/lib/orienta`: registro de supresiones y respaldos locales | `ORIENTA_TOMBSTONE_LOG`, `ORIENTA_BACKUP_DIR` |
| Proxy TLS | Termina HTTPS y reescribe `X-Forwarded-Proto`/`-For` | Proveedor; `DJANGO_BEHIND_TLS_PROXY=true` |

Endpoints operativos:

- `/health/`: el proceso responde y la base contesta (liveness).
- `/health/ready/`: base arriba, migraciones al día, estado de la cola y edad del último respaldo (readiness). Devuelve 503 si no está listo.
- `/ops/metrics`: formato Prometheus. Solo existe si se define `ORIENTA_METRICS_TOKEN`, y exige `Authorization: Bearer <token>`.

## 2. Objetivos de servicio

| Objetivo | Valor | Cómo se mide |
| --- | --- | --- |
| Disponibilidad (SLO) | ≥ 99,5 % mensual; presupuesto de error de 3,6 h en 30 días | Monitor externo cada 60 s sobre `/health/ready/` |
| Latencia | p95 ≤ 1 s con 50 sesiones (RNF-R02) | `herramientas/medir_carga.py` antes de cada release |
| RPO | ≤ 24 h | `respaldar` diario; alerta `respaldo_vencido` a las 26 h |
| RTO | ≤ 4 h | Simulacro de restauración (§9) |
| Despliegue | ≤ 30 min (RNF-P02) | Cronometraje del segundo operador: ~60 s (§9 bis) |

Si en un mes se agota el presupuesto de error, se congelan los cambios funcionales y se prioriza la confiabilidad.

## 3. Responsables

| Rol | Responde a | Titular |
| --- | --- | --- |
| Operador de turno | Alertas de disponibilidad, cola y respaldos (≤ 15 min en horario de uso) | _por asignar_ |
| Responsable técnico | Despliegues, rollback, incidentes Sev-1/2 | _por asignar_ |
| Responsable de datos | Supresiones, incidentes de datos personales, contacto con establecimientos | _por asignar_ |
| Custodio de claves | `ORIENTA_PAYLOAD_KEY`, `ORIENTA_BACKUP_KEY`, credenciales de BD | _por asignar_ (dos personas) |

## 4. Despliegue

1. Confirmar que la CI de `main` está en verde (`verificar`, `sqlite`, `docker`) y que hay un tag de release.
2. Hacer un respaldo previo: `docker compose run --rm web manage respaldar`.
3. Construir o descargar la imagen del tag: `docker compose build` (o `docker pull` del registro).
4. Publicar: `docker compose run --rm web release` aplica migraciones e importación idempotente del catálogo.
5. Reiniciar los servicios: `docker compose up -d web worker`.
6. Verificar:
   - `curl -fsS https://<host>/health/ready/` responde `ready`.
   - `manage revisar_alertas` responde «Sin alertas».
   - Recorrido de humo: acceso, intereses, catálogo y comparación con una cuenta sintética.
7. Registrar el tag, la hora y el operador en la bitácora de cambios.

## 5. Rollback

| Situación | Acción |
| --- | --- |
| Error de aplicación sin cambios de esquema | Volver a la imagen del tag anterior y `docker compose up -d web worker` |
| Migración reversible | `manage migrate orienta <migración anterior>` y luego la imagen anterior. La CI prueba `migrate orienta zero` en cada push, así que todas las migraciones actuales son reversibles. |
| Migración irreversible o datos dañados | Restaurar el respaldo previo al despliegue (§8). Se pierden los cambios hechos desde ese respaldo. |

## 6. Cola de trabajos

- Encolar: `manage encolar catalog_import --archivo catalogo_udec_2027.json`, o `manage encolar retention_purge`. La misma clave no se encola dos veces.
- Los trabajos fallidos se reintentan a los 10 s, 60 s, 300 s y 900 s. Después pasan a la DLQ (`status=dead`), que guarda solo la clase del error, nunca su mensaje.
- Revisar la DLQ: `/health/ready/` → `queue.dead`, o la métrica `orienta_jobs{status="dead"}`.
- Reintentar tras corregir la causa: `manage encolar --reintentar <id>`.
- Si un worker muere a mitad de un trabajo, otro lo recupera pasados `ORIENTA_JOB_LOCK_SECONDS` (600 s).

## 7. Monitoreo y alertas

`manage revisar_alertas` corre cada 5 minutos (cron del proveedor o del host). Sale con código 1 y notifica a `ORIENTA_ALERT_WEBHOOK` (Slack, Teams o similar) cuando:

| Alerta | Umbral | Primera acción |
| --- | --- | --- |
| `servicio_no_listo` | `/health/ready/` ≠ 200 | Revisar la base y las migraciones pendientes |
| `trabajos_en_dlq=N` | N ≥ 1 | Revisar la clase del error, corregir y `--reintentar` |
| `cola_atascada` | Trabajo pendiente > 15 min | Revisar el worker |
| `worker_sin_latido` | Hay pendientes y no hay latido en 5 min | Reiniciar `worker` |
| `respaldo_vencido` | Último respaldo verificado > 26 h (staging/prod) | Ejecutar `respaldar` y revisar el cron |

Fuera de la aplicación:

- **Certificado TLS:** alertar con 14 días de anticipación (lo hace el proveedor o el monitor externo).
- **Disponibilidad:** monitor externo sobre `/health/ready/`.

## 8. Respaldos y restauración

**Respaldo:**

- `manage respaldar` hace `pg_dump` en formato custom, cifra con AES-256-GCM usando `ORIENTA_BACKUP_KEY` y verifica que el archivo descifra.
- Registra el respaldo en `BackupRecord`, copia el registro de supresiones y poda lo que supera `ORIENTA_BACKUP_RETENTION_DAYS` (30).
- **Programación:** diario a las 03:00 y antes de cada despliegue. Copiar `/var/lib/orienta/respaldos` a un almacenamiento externo, en otra cuenta o región.
- Sin `ORIENTA_BACKUP_KEY` no hay restauración posible. Guardar la clave en dos custodias separadas.

**Restauración:**

1. Detener `worker` y poner `web` en mantenimiento, o detenerlo.
2. Ejecutar `manage restaurar /var/lib/orienta/respaldos/orienta-<fecha>.orbk --aplicar`. El comando:
   - descifra y ejecuta `pg_restore --clean --single-transaction`;
   - migra;
   - fusiona las copias del registro de supresiones;
   - ejecuta `reaplicar_supresiones`, para que las cuentas eliminadas después del respaldo **no reaparezcan**.
3. Levantar `web` y `worker`, verificar `/health/ready/` y registrar el incidente.

## 9. Simulacros registrados

| Fecha | Entorno | Resultado | Evidencia |
| --- | --- | --- | --- |
| 10-12-2026 | Local, PostgreSQL 16.15, 360 procesos sintéticos | Restauración coincide; RTO de base 0,188 s; 3 supresiones reaplicadas; 2 altas perdidas en la ventana RPO, como se esperaba | [`evidencia/restauracion_postgresql.json`](../../evidencia/restauracion_postgresql.json) |
| Cada push | CI, job `docker` | La imagen encola, procesa, respalda, restaura y queda sin alertas | Pestaña Actions |

**Pendiente:** un segundo operador ejecuta este runbook completo con cronómetro y lo registra aquí. Repetir el simulacro cada trimestre y después de cada cambio de proveedor.

## 9 bis. Instalación limpia por segundo operador (10-12-2026)

Diego (`ElPerroGuaton`) instaló Orienta desde cero en un contenedor limpio, siguiendo solo el README, sobre el `main` `93a478f`.

| Paso | Comando | Resultado |
| --- | --- | --- |
| Clon | `git clone --depth 1` | `93a478f`, 7,5 s |
| Entorno | `python3 -m venv .venv` + `pip install -r requirements-lock.txt` | Django 5.2.18, 1,8 + 9,2 s |
| Claves | `herramientas/inicializar.py` | Claves locales fuera de Git, 0,04 s |
| Migraciones | `manage.py migrate --noinput` | 8 migraciones, 0,7 s |
| Catálogo | `importar_catalogo.py data/catalogo_udec_2027.json --aplicar` | 91 ofertas verificadas, 0,5 s |
| Enriquecimiento | `enriquecer_catalogo.py --aplicar` | 89/91 duración, 91/91 arancel, 0,7 s |
| Despliegue Docker | `docker compose up --build -d db` + `run web release` + `up -d web worker` | `env=prod`, `/health/` 200, `check --deploy` sin issues |
| E2E | `e2e_navegadores.py --navegadores chromium` | 2/2 PASS (1440/360), commit `93a478f` |

**Despliegue medido:** ~60 s (meta RNF-P02 ≤30 min). **Fricciones encontradas y corregidas:**

| Fricción | Corrección |
| --- | --- |
| `check --deploy` en `prod` exigía `DATABASE_URL` | Definir `DATABASE_URL` de PostgreSQL en `.env` |
| `POSTGRES_PASSWORD` requerida por compose | Generarla en `.env` |
| `DB_SSL_REQUIRE` no surtía efecto hasta recrear el contenedor | `docker compose up -d --force-recreate web worker` |
| `DJANGO_SECURE_SSL_REDIRECT` redirige a HTTPS sin proxy TLS | Documentado: en demo local se usa `dev` o `BEHIND_TLS_PROXY=true` |

Evidencia: [`evidencia/e2e_instalacion.json`](../../evidencia/e2e_instalacion.json).

## 10. Incidentes

| Severidad | Ejemplos | Respuesta |
| --- | --- | --- |
| Sev-1 | Caída total, fuga o sospecha de acceso indebido a datos | Inmediata; responsable técnico y de datos |
| Sev-2 | Función principal degradada; DLQ creciente | ≤ 1 h |
| Sev-3 | Defecto sin impacto en datos | Siguiente día hábil |

Pasos:

1. Detectar y abrir el registro (hora, alerta, operador).
2. Contener: aislar, revocar credenciales o retroceder.
3. Comunicar a los establecimientos afectados por el canal acordado.
4. Corregir.
5. Escribir un postmortem sin culpables en un plazo de 5 días hábiles.

**Incidentes de datos personales:** evaluar el alcance con el inventario de la [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md). Las notificaciones a titulares y a la autoridad se coordinan con la asesoría legal (BIZ-01), según la norma vigente a la fecha del incidente.

## 11. Rotación de secretos

| Secreto | Procedimiento | Efecto |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Reemplazar y reiniciar | Se cierran todas las sesiones y caducan los enlaces firmados |
| `ORIENTA_PAYLOAD_KEY` | Nueva clave en `ORIENTA_PAYLOAD_KEY` y la anterior en `ORIENTA_PAYLOAD_KEYS_PREVIOUS`; reiniciar; `manage rotar_clave_respuestas` (en seco) y luego con `--aplicar`; retirar la anterior | Respuestas y secretos TOTP quedan recifrados |
| `ORIENTA_BACKUP_KEY` | Clave nueva para respaldos nuevos. Conservar la anterior hasta que venzan los respaldos cifrados con ella (30 días) | — |
| Contraseña de PostgreSQL | Rotar en el proveedor y actualizar `DATABASE_URL`; reiniciar | — |
| `ORIENTA_METRICS_TOKEN` | Reemplazar en la app y en el monitor | — |
| TOTP de una persona del personal | Borrar su `TOTPDevice`; vuelve a enrolarse en el siguiente acceso | — |

Frecuencia mínima: anual, o inmediata ante sospecha de exposición o salida de una persona con acceso.

## 12. Retención y baja

- Retención: `manage encolar retention_purge` semanal. Usa `ORIENTA_RETENTION_DAYS`, provisional hasta la aprobación de BIZ-01.
- Baja de un establecimiento (PROD-02): `manage dar_baja_institucion <slug>`. Se ejecuta primero en seco y luego con `--aplicar`. Desvincula y suprime las cuentas invitadas, registra las lápidas y borra cohortes, invitaciones y membresías.
