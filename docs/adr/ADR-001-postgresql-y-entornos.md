# ADR-001 · PostgreSQL, configuración por entorno e imagen Docker

- **Estado:** aceptada
- **Fecha:** 2026-12-10
- **Issue:** ENG-01 (#9) · PR #31
- **Autores:** propuesta inicial de @mauromg18 (`825e3b1`); corrección e integración en el mismo PR.

## Contexto

Hasta `824ccd4` la aplicación usaba SQLite en `.runtime/orienta.sqlite3`, con `SECRET_KEY` y la clave AES-256-GCM (`payload.key`) leídas desde archivos del runtime local. No había entornos diferenciados, la CI no probaba PostgreSQL y no existía una forma reproducible de desplegar. ENG-01 bloqueaba ENG-02/03, QA-01 y PROD-02.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Mantener SQLite y sumar respaldos | Cero infraestructura nueva | Un solo escritor; sin roles de base ni TLS; no apto para varios colegios |
| **B. PostgreSQL 16 con `DATABASE_URL`, SQLite solo en dev** | Concurrencia real, `SELECT … FOR UPDATE SKIP LOCKED` para la cola de ENG-03, servicios gestionados con cifrado en reposo y respaldos | Requiere un servicio más y probar migraciones en ambos motores |
| C. Paquete de settings por entorno (`settings/dev.py`, `prod.py`…) | Separación explícita | Más archivos y duplicación para un monolito pequeño |

## Decisión

Se adopta **B** con un único `orienta/settings.py` gobernado por `DJANGO_ENV` (`dev`, `ci`, `staging`, `prod`):

- `staging`/`prod` fallan al arrancar sin `DJANGO_SECRET_KEY` (≥ 50 caracteres), `ORIENTA_PAYLOAD_KEY` (32 bytes base64url), `DJANGO_ALLOWED_HOSTS` y una `DATABASE_URL` **PostgreSQL**. Cada secreto acepta `*_FILE` para secretos montados.
- `dev`/`ci` conservan el runtime privado de `herramientas/inicializar.py` y SQLite cuando no hay `DATABASE_URL`, para no romper el recorrido académico documentado.
- En `staging`/`prod`: HTTPS obligatorio, HSTS de un año, cookies `Secure` con prefijo `__Host-`, WhiteNoise con manifiesto para estáticos y sin la vista `serve` insegura.
- Imagen `Dockerfile` (Python 3.13 slim, usuario sin privilegios, `HEALTHCHECK`) y `docker-compose.yml` con PostgreSQL 16. El paso `release` migra e importa el catálogo de forma idempotente.
- La CI obligatoria (`verificar`) corre sobre PostgreSQL 16: análisis, suite con cobertura ≥ 80 %, `makemigrations --check`, migración → `migrate orienta zero` → migración, importación doble del catálogo y `check --deploy --fail-level WARNING`. Jobs adicionales: paridad SQLite y prueba de humo de la imagen con `docker compose`.

### Cambios respecto de la propuesta inicial

La propuesta de `825e3b1` no pasaba la CI y se corrigió antes de fusionar:

- Eliminaba `PAYLOAD_KEY`, con lo que se rompía el cifrado de respuestas, y quitaba `orienta.middleware.ResponsePolicy` (CSP y correlación). Se restauraron los dos.
- Referenciaba un `TenantMiddleware` inexistente y agregaba `admin`/`messages` sin uso.
- Bajaba Django de 5.2.18 a 5.1.4 y quitaba `cryptography`. Se mantienen las versiones fijadas.
- El workflow y esta ADR estaban en `orienta/.github/workflows/`, ruta que GitHub no ejecuta.
- Exigía `DATABASE_URL` en `ci`, lo que impedía la paridad local con SQLite.

## Consecuencias

- **Positivas:** instalación reproducible con un comando, migraciones probadas en ambos motores y rollback de esquema ejercitado en cada push. Un despliegue mal configurado no arranca, en vez de arrancar inseguro.
- **Negativas:** dos motores que mantener en paridad (cubierto por el job `sqlite`). Perder `ORIENTA_PAYLOAD_KEY` impide descifrar respuestas; la custodia y rotación quedan en el runbook (ENG-03).
- **Pendiente humano:** instalación por un segundo integrante (criterio de ENG-01 y RNF-P01) y elección del proveedor de hosting según costos y transferencia internacional de datos (BIZ-01). Los costos se cotizan en `docs/E4/gestion/Costos.md`. Esta ADR no los da por verificados.

## Verificación

- `tests/test_entornos.py`: prod sin secreto, secreto corto, clave de cifrado de largo inválido, SQLite o sin base, sin hosts, entorno desconocido, `check --deploy` sin advertencias y variante `*_FILE`.
- Local (10-12-2026, PostgreSQL 16.x): suite completa en verde, `migrate orienta zero` y vuelta, y 91 ofertas importadas.

## Nota posterior (10-12-2026, ENG-03)

Compose y la CI pasan a **PostgreSQL 17**. Respaldar y restaurar dentro de la imagen exige que `pg_dump`/`pg_restore` tengan la misma versión mayor que el servidor, y la imagen trae el cliente 17 de Debian trixie. Un servidor gestionado debe usar la misma versión mayor que la imagen, o instalar el cliente que le corresponda. La suite también pasó localmente sobre PostgreSQL 16.
