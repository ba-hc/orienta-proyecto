# Orienta v1.0.0 · notas de la release

Primera release desplegable de Orienta (Grupo 9, Proyecto Informático UdeC).

**Estado honesto:** el software se puede desplegar y operar con datos sintéticos (gate técnico **GO**). El uso con estudiantes reales y la venta siguen en **NO-GO** hasta cerrar los bloqueos legales, de validación y de licencia listados en [`docs/release/gates.md`](https://github.com/ba-hc/orienta-proyecto/blob/v1.0.0/docs/release/gates.md). **La validación de usuarios (ACA-03) queda pendiente por decisión del equipo.**

## Qué incluye
- **Producto:** Mini-IP O*NET en español sin modificaciones, con atribución CC BY-ND 4.0; perfil RIASEC que se recalcula al editar; sugerencias de ocupaciones con mappings con doble revisión; catálogo UdeC 2027 (91 ofertas) con arancel 2026 oficial; comparación y PDF.
- **Panel institucional (PROD-02):** establecimientos, cursos, invitaciones de un solo uso, cupos, agregados con k ≥ 10 y supresión complementaria, reporte CSV por cola con enlace firmado, baja del establecimiento.
- **Seguridad y privacidad (ENG-02):** consentimiento versionado con tramo de edad, límite de intentos persistente, TOTP para personal y administración, exportación de datos propios, retención, lápidas de supresión, rotación de claves AES-256-GCM, logs sin PII.
- **Operación (ENG-01/03):** configuración por entorno con falla cerrada, PostgreSQL 17, imagen Docker sin privilegios, compose con worker, cola durable con DLQ, `/health/ready/`, métricas Prometheus, alertas, respaldos cifrados y restauración probada. Runbook en `docs/operations/runbook.md`.
- **Documentación:** SRS v3.0, ADR-001 a 004, DPIA, matriz ASVS 5.0, informe E4 v2.0 (DOCX/PDF), checklist legal, modelo de costos y onboarding.

## Evidencia (CI en `main`)
- `verificar`: PostgreSQL 17, 181 pruebas, cobertura 88 % global y 90,8 % en ramas críticas, rollback de esquema, `check --deploy` sin advertencias.
- `docker`: build, release, cola, respaldo, restauración y alertas.
- `e2e`: Chromium, Firefox y WebKit a 1440 y 360 px, recorrido del estudiante y del panel institucional; axe con 0 violaciones en 18 pantallas.
- Carga local en PostgreSQL: 50 sesiones con p95 de 282 ms y 0 fallas.
- `pip-audit` sin vulnerabilidades; SBOM CycloneDX en `docs/release/sbom-runtime.cdx.json`.

## Limitaciones conocidas
- **Validación de usuarios pendiente** (ACA-03; el informe E4 la marca así).
- **200 sesiones simultáneas:** en una máquina local de 2 CPU, p95 de 1,64 s frente a la meta de 1,5 s, con 0 fallas. Hay que medirlo en la infraestructura que se contrate.
- **Licencia O*NET:** falta definir si el cálculo y las sugerencias cuentan como «extensión» del Mini-IP (puede requerir la Developer License).
- **Sin validación psicométrica en Chile** (SCI-03 bloqueado): el perfil no se presenta como diagnóstico.
- **Legal y comercial:** el aviso de privacidad, los términos y la DPIA son borradores sin revisión jurídica; falta definir la titularidad, el vehículo legal, el contrato y el anexo de tratamiento, y hacer un pentest.
- **Pendientes humanos de E4:** HH, actas, reflexiones, ensayo y aprobación cruzada del SRS.

Cambios completos: [`CHANGELOG.md`](https://github.com/ba-hc/orienta-proyecto/blob/v1.0.0/CHANGELOG.md).

## Cómo publicar la release

La sesión que preparó esta versión no tiene permiso para crear tags ni releases en GitHub, así que la coordinación lo hace una vez, sobre el commit de `main` que contiene este archivo:

```bash
git fetch origin && git tag -a v1.0.0 origin/main -m "Orienta v1.0.0"
git push origin v1.0.0
gh release create v1.0.0 --title "Orienta v1.0.0" --notes-file docs/release/notas_v1.0.0.md
```

Antes de crear el tag, confirma que los cuatro jobs de la CI (`verificar`, `sqlite`, `docker`, `e2e`) están en verde en ese commit.
