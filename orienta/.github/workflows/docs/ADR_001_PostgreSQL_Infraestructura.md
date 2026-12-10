# ADR-001: Migración a PostgreSQL, Settings por Entorno e Infraestructura de Despliegue

- **Estado:** Aceptado
- **Fecha:** 2026-12-10
- **Coordinación:** SCI-02 (modelos base) y PROD-02 (despliegue/operación)

## 1. Contexto y Decisión
El proyecto operaba con SQLite (`RUNTIME/orienta.sqlite3`) y credenciales locales en `.runtime/`. Para soportar concurrencia multi-tenant (`tenant_id`), integridad referencial estricta y desbloquear `ENG-02`, `ENG-03`, `QA-01`, `PROD-01` y `PROD-02`, se migra el motor a **PostgreSQL 16** y se separan los perfiles de configuración (`dev`, `ci`, `staging`, `prod`) mediante variables de entorno (`DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`).

## 2. Arquitectura de Hosting, Ubicación y Costos Verificados

| Componente | Proveedor Evaluado | Región / Ubicación | Plan / Especificación | Costo Mensual Estimado (USD) |
| :--- | :--- | :--- | :--- | :--- |
| **App Web (Django/Gunicorn)** | Railway / Render | `us-east-1` (Virginia, EE.UU. - ~110 ms a Chile) | Starter / Hobby (512 MB RAM, 0.5 vCPU, SSL incluido) | $5.00 – $7.00 USD |
| **Base de Datos (PostgreSQL 16)** | Neon / Supabase / Railway PG | `us-east-1` (misma región que App) | Free Tier (500 MB almacenamiento, backups diarios) o Básico 1 GB | $0.00 – $5.00 USD |
| **CI/CD** | GitHub Actions | Runners Ubuntu estándar | Plan Free (2.000 min/mes incluidos) | $0.00 USD |
| **Total Estimado** | — | — | **Operación mensual completa** | **$5.00 – $12.00 USD/mes** |

## 3. Estrategia de Rollback y Seguridad
- **Secretos:** Uso estricto de `.env` local ignorado por Git y GitHub Secrets en CI/CD.
- **Rollback de Esquema:** Verificado automáticamente en CI (`migrate orienta 0001` y retorno a última migración) y respaldos `pg_dump` antes de despliegues productivos.

## 4. Limitaciones Reales y Registro de Horas (HH)
- **Limitaciones:**
  1. En `dev` local sin Docker activo se mantiene respaldo en SQLite solo para desarrollo rápido, pero toda validación oficial exige PostgreSQL.
  2. Los planes gratuitos de bases de datos gestionadas limitan conexiones simultáneas (20–60 conexiones), mitigado con `conn_max_age=600`.
- **Registro de HH (Esfuerzo: 5 pts):**
  - Revisión de migraciones `0001`–`0004` y coordinación con `SCI-02`: 1.5 HH
  - Refactorización de `settings.py`, `docker-compose.yml` y `.env.example`: 2.0 HH
  - Configuración de pipeline CI con PostgreSQL, rollback y `check --deploy`: 1.5 HH
  - Redacción de ADR-001 y costos de hosting verificados: 1.5 HH
  - **Total:** 6.5 HH