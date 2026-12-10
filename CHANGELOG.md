# Cambios

## v1.0.0 · 10-12-2026

Primera release desplegable. La validación de usuarios y el lanzamiento comercial siguen pendientes (ver [gates](docs/release/gates.md)).

### Producto
- Cuestionario O*NET® Interest Profiler (Mini-IP) en español, sin modificaciones (30 ítems), con perfil RIASEC versionado. Al editar respuestas, el perfil se recalcula. La atribución CC BY-ND 4.0 aparece en la interfaz y en el PDF.
- Sugerencias de ocupaciones calculadas desde el perfil propio, solo con mappings aprobados por doble revisión (PROD-03, DATA-02).
- Catálogo UdeC 2027 (91 ofertas, 3 campus) con arancel 2026 oficial en las 91 ofertas; enriquecimiento atómico con rollback (DATA-01).
- Panel institucional: establecimientos, cursos, invitaciones de un uso, cupos, agregados con k ≥ 10 y exportación CSV por cola (PROD-02).
- Página pública para establecimientos, aviso de privacidad y términos (borradores).
- Corregido: catálogo, ficha, guardados y comparación no recibían su contexto desde la integración de diciembre.

### Seguridad y privacidad (ENG-02)
- Consentimiento versionado con tramo de edad; los menores de 14 solo entran por invitación con autorización del representante.
- Límite de intentos persistente (HMAC), TOTP obligatorio para el personal, exportación de datos propios, retención, lápidas de supresión y rotación de claves.
- Logs sin PII ni tokens de invitación y cabeceras COOP, CORP y Permissions-Policy. DPIA y matriz ASVS 5.0.

### Operación (ENG-01, ENG-03)
- Configuración por entorno con falla cerrada, PostgreSQL, imagen Docker sin privilegios y compose con worker.
- Cola durable con reintentos y DLQ, `/health/ready/`, métricas Prometheus, alertas, respaldos cifrados y restauración que reaplica supresiones. Runbook.

### Calidad (QA-01)
- CI: `verificar` (PostgreSQL 17, rollback de esquema, `check --deploy`), `sqlite`, `docker` (build, release, respaldo, restauración) y `e2e` (Chromium, Firefox y WebKit; recorrido del estudiante y del panel institucional; axe).
- Matriz de los 21 RNF con SHA, fecha, entorno y veredicto; carga de 50 y 200 sesiones en PostgreSQL; SBOM y `pip-audit`.

### Documentación
- SRS v3.0, ADR-001 a ADR-004, análisis de sensibilidad, informe E4 v2.0 (DOCX/PDF), checklist legal, modelo de costos, onboarding y diagramas E4.
