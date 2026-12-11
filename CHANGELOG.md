# Cambios

## Sin publicar

### Seguridad
- El segundo factor (TOTP) del personal ahora limita los intentos: 5 fallos en 15 minutos o 100 en 30 días bloquean al usuario (NIST SP 800-63B §5.2.2). Antes, quien conociera la contraseña podía adivinar el código en unas 2 horas. Encontrado en el análisis criptográfico del informe E4.

### Documentación y medición
- Informe final E4 v3.0 con la estructura del enunciado y los 12 criterios de R4: resumen ejecutivo, 8 capítulos, 42 tablas, 9 figuras y anexos (ABET, bitácora, riesgos, instrumentos, manuales, gestión, IA).
- `herramientas/demanda_cpu.py`: demanda de CPU por operación con la ley de utilización (50 y 200 sesiones).
- `herramientas/figuras_informe.py`: figuras de sensibilidad, latencias, análisis operacional y secuencia UML; sensibilidad a las notas de la matriz.
- `herramientas/exportar_informe.py`: exportación del informe a DOCX y PDF con índice, figuras y tablas.
- Modelo de costos: la web del piloto pasa a 1 CPU (≈ USD 55–57 al mes) según la demanda medida.
- Defensa E5 actualizada al estado final: 29 diapositivas (17 de exposición y 12 de respaldo) con el guion en las notas, guion de 18 bloques que suma 14:05, banco de 45 preguntas y plantilla de acta con los tiempos nuevos. `herramientas/verificar_e5.py` valida la estructura nueva.

## v1.0.1 · 10-12-2026

Segunda release. Incorpora las duraciones de carrera, la consulta a O*NET y el cierre de la Fase 0 (release, merge y verificación) con su paquete de ejecución. La validación de usuarios y el lanzamiento comercial siguen pendientes (ver [gates](docs/release/gates.md)).

### Datos (DATA-01, #5)
- Duración nominal publicada en 89 de 91 ofertas UdeC 2027 (antes 3/91), leída de las fichas oficiales de admisión UdeC el 10-12-2026 (extracto curado `data/extracto_duraciones_udec_2026.txt`, con SHA-256 por fila). En Artes Visuales y Astronomía la ficha declara etapas intermedias y se registra el total hasta el título profesional. Quedan sin dato explícito Traducción/Interpretación (13058: la ficha da totales distintos según el título) e Ingeniería Civil Primer Año Común (13068: la ficha no declara duración); el faltante no se convierte en cero.
- Cotejo de duraciones (88 filas) y aranceles (92 filas) contra la ficha oficial y el Decreto U. de C. 2025-158; la diferencia 92/91 se explica por 4 filas del decreto sin oferta 2027.
- Extracto de duraciones incluido en la imagen Docker.

### Licencia y consulta O*NET (BIZ-01, #19)
- Borrador de consulta a O*NET sobre la licencia aplicable al Mini-IP (LI-1), enviada el 10-12-2026; registro en `docs/release/ejecucion/registro_envio_onet.md`.

### Release y verificación (REL-01, #21)
- Tag `v1.0.0` y release de GitHub sobre `a883e19`; PR #41 mergeado (`93a478f`).
- Verificación en seco: 180 filas válidas, 89/91 duración, 91/91 arancel; lote `1` no revertido.
- Gates G0–G5 con evaluación y decisión registrada.

### Evidencia (#28, SCI-04)
- E2E (6/6) y auditoría web (18 pantallas, 0 violaciones axe 4.14.1) regenerados sobre `93a478f`; `PROD01_Cierre.md` con PR, SHA, revisor y HH.

### Paquete de ejecución
- `docs/release/ejecucion/`: CHECKLIST, cotejos, revisiones y 17 archivos de evidencia; los registros HH y reflexiones individuales de Jorge, con plantillas para los demás integrantes.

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
