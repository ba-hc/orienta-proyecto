# QA-01 · Regresiones, 21 RNF y gates de calidad

- **Versión:** 2 · 10-12-2026 · Issue QA-01 (#12) · PR #34
- **Versión 1:** borrador de @mauromg18 (`3b7dff1`). Marcaba como «APROBADO» la cobertura en CI con PostgreSQL, el E2E en Chromium/Firefox, axe, RTO/RPO, la instalación por un segundo integrante y el `check --deploy`, sin ninguna ejecución que lo respaldara (la CI de esa rama fallaba). Sus pruebas calculaban un puntaje ponderado DEMRE ajeno a Orienta. Esta versión reemplaza esas afirmaciones por mediciones con SHA, fecha y entorno.
- **Regla:** ninguna medición SQLite se reutiliza como PostgreSQL. Las mediciones de E3 (`evidencia/carga.json`, `e2e.json`) quedan como historia.

## 1. Gates técnicos

| Gate | Criterio | Resultado | Evidencia |
| --- | --- | --- | --- |
| Suite | Pruebas en SQLite y PostgreSQL | 179 pruebas en verde | CI `verificar` (PostgreSQL 17) y `sqlite` |
| Cobertura | ≥ 80 % global; ≥ 90 % de ramas críticas | 88 % global; **90,8 %** (236/260) de ramas en `domain`, `riasec`, `security`, `institutions`, `catalogue`, `enrichment` y `occupations` | [`evidencia/cobertura_e4.json`](../../evidencia/cobertura_e4.json) |
| Regresiones RF-08, RF-12a/b, RF-13 | Pruebas que ejercitan la aplicación | Cubiertas, más el fixture exacto del scoring | `tests/test_qa_gates.py` |
| E2E | Chromium, Firefox y Safari/WebKit, escritorio y móvil | **6/6 PASS**: Chromium 159, Firefox 159 y WebKit 27.2 a 1440 y 360 px, sobre PostgreSQL 17, en `32530c7` | [`evidencia/e2e_ci.json`](../../evidencia/e2e_ci.json) |
| E2E institucional | Panel de establecimiento completo en navegador | **3/3 PASS** en CI (Chromium, Firefox, WebKit) en `7c93924`: alta, invitación, TOTP, curso, enlace de un solo uso, alta del estudiante a 360 px, agregado oculto con k<10, reporte CSV por la cola, enlace firmado y baja | [`herramientas/e2e_institucional.py`](../../herramientas/e2e_institucional.py), [`evidencia/e2e_institucional_local.json`](../../evidencia/e2e_institucional_local.json) |
| Accesibilidad automática | 0 violaciones axe (WCAG 2.0/2.1/2.2 A y AA) | 18 pantallas, 0 violaciones, en CI y en local | `e2e_ci.json`, [`auditoria_web.json`](../../evidencia/auditoria_web.json) |
| Carga académica | 50 sesiones, 10 min, p95 ≤ 1 s, fallas < 1 % | **p95 281,6 ms**; 0/30 000 fallas; 0 HTTP 5xx | [`carga_postgresql.json`](../../evidencia/carga_postgresql.json) |
| Carga comercial | 200 sesiones, 10 min, p95 ≤ 1,5 s | **No cumple en local:** p95 1638 ms, p99 2413 ms; 0/120 000 fallas; 0 HTTP 5xx. El servidor, PostgreSQL y el cliente de carga (200 hilos) compartieron 2 CPU y el programa se atrasó (697 s de reloj para 600 s). Hay que repetirla en la infraestructura contratada antes de G5 | [`carga_postgresql_200.json`](../../evidencia/carga_postgresql_200.json) |
| Restauración | RTO ≤ 4 h con datos sintéticos | RTO de base 0,188 s; 360 procesos; supresiones reaplicadas | [`restauracion_postgresql.json`](../../evidencia/restauracion_postgresql.json) |
| Despliegue | `check --deploy` sin advertencias; imagen que se publica y restaura | En verde en cada push (`verificar`, `docker`) | `.github/workflows/ci.yml` |
| Dependencias | Sin vulnerabilidades conocidas | `pip-audit`: 0 en 11 paquetes de runtime | [`pip_audit.json`](../../evidencia/pip_audit.json) |

## 2. Matriz de los 21 RNF

Archivo fuente: [`traceability.csv`](traceability.csv). Columnas: umbral, entorno, SHA, fecha, evidencia, veredicto y brecha.

| Veredicto | RNF |
| --- | --- |
| **Cumple** (en el alcance medido) | R02, R03, R04, S01, S02, S04, U03, C01, C02, M01, M02, M03 |
| **Parcial** | R01 (sin datos de campo), D02 (sin operación real), S03 (sin KMS; TLS lo pone el proveedor), S05 (falta revisión legal), U01 (falta revisión manual), P01 y P02 (falta el segundo operador humano) |
| **Pendiente o no acreditado** | D01 (sin hosting), U02 (validación de usuarios pendiente por decisión) |

## 3. Defectos encontrados y cerrados por QA-01

| Defecto | Severidad | Detección | Estado |
| --- | --- | --- | --- |
| Catálogo, ficha, guardados y comparación sin contexto tras la integración de #26 | Alta (funciones invisibles) | Revisión plantilla↔vista | Cerrado, con pruebas de render |
| Perfil RIASEC desactualizado al editar respuestas completas | Alta (dato inconsistente) | Regresión RF-12 | Cerrado: recálculo transaccional |
| Período de arancel mayor que `varchar(35)` | Media | Carga en PostgreSQL | Cerrado: validación de largos |
| `FOR UPDATE` con outer join en `purgar_datos` | Media | Suite en PostgreSQL | Cerrado |
| CLS 0,20 a 360 px por cambio de fuente | Media (RNF-R01) | Auditoría de laboratorio | Cerrado: precarga y `font-display: optional`; CLS de laboratorio 0 |
| Criterio de la prueba de carga desactualizado (30 % de «fallas» falsas) | Baja (medición) | Primera corrida en PostgreSQL | Cerrado y repetido |

## 4. Revisión manual WCAG 2.2 AA

**Pendiente.** No se registra como hecha una revisión con lector de pantalla (NVDA o VoiceOver) que no ocurrió. Lo verificado automáticamente:

- 0 violaciones axe.
- Enlace «Saltar al contenido» como primer foco.
- Sin desbordes de página a 360 px.
- Controles con etiqueta.

## 5. Brechas para el gate comercial

- Safari nativo en iOS/macOS: se probó el motor WebKit de Playwright, no un dispositivo Apple.
- Carga sobre la infraestructura contratada: las mediciones son locales, con el cliente en la misma máquina.
- SLO mensual en una ventana real (D01).
- Validación de usuarios (U02) y revisión manual de accesibilidad (U01).
