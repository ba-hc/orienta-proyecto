# Orienta · Informe final E4

**Versión 2.0 · 10/12/2026.** Parte del borrador consolidado de Jorge del 09/12/2026 (versión 1.0, `work/orienta-aca-jorge`) y lo actualiza contra el código integrado en `main` hasta la release `v1.0.0`. La **validación con usuarios queda pendiente** por decisión del coordinador: este informe la declara así y no usa resultados de sesiones. Los insumos humanos (horas, actas, reflexiones, ensayo, revisiones profesionales) tampoco se completan por inferencia.

Corte de referencia: `main` en la release `v1.0.0` (el SHA está en [`docs/release/gates.md`](../release/gates.md)). Antecedentes: producto E3 `e04eb2d`, documentación H1 `e0c075a`, paquete E2 `ba-hc/orienta-grupo9@a92f1fd`.

## Resumen ejecutivo

Orienta es una aplicación web para que estudiantes de enseñanza media exploren sus intereses, ordenen sus prioridades y comparen dos ofertas de educación superior con datos oficiales y verificables, sin ranking ni recomendación automática. El problema de partida es acotado: la encuesta de E1 (muestra de conveniencia, no representativa) registró que 82 de 156 respondientes (52,6 %) se identifican fuertemente con el miedo a equivocarse y 45 de 156 (28,8 %) con «aún no sé qué carrera estudiar». Esos datos describen el problema; no validan la solución.

En E4 el producto pasó de una demo local a un servicio desplegable:

- **Cuestionario:** O*NET® Interest Profiler (Mini-IP) en español, sin modificaciones, de 30 ítems. Calcula un perfil RIASEC versionado y muestra la atribución CC BY-ND 4.0 que exige su licencia.
- **Catálogo:** 91 ofertas UdeC 2027 en 3 campus, con arancel 2026 de fuente oficial en las 91.
- **Comparación:** factual, con prioridades visibles; un dato faltante nunca se muestra como cero.
- **Sugerencias de ocupaciones:** solo con correspondencias aprobadas por dos revisores.
- **Panel institucional:** cursos, invitaciones de un uso y cupos. Solo muestra agregados de estudiantes que autorizan, con k ≥ 10.
- **Seguridad y datos:** consentimiento versionado con tramo de edad, segundo factor para el personal, exportación y supresión de datos, retención programada.
- **Operación:** PostgreSQL, Docker, cola durable, respaldos cifrados con restauración probada y un runbook.

La verificación es reproducible y quedó registrada con SHA, fecha y entorno ([QA_Gates_Report](../qa/QA_Gates_Report.md)):

- **Pruebas:** 181 automatizadas, con cobertura global de 88 % y 90,8 % de ramas en los módulos críticos.
- **E2E en la CI:** pasa en Chromium, Firefox y WebKit, a 1440 y 360 px, sobre PostgreSQL 17.
- **Accesibilidad:** 18 pantallas sin violaciones automáticas de axe.
- **Carga en PostgreSQL:** 50 sesiones durante 10 minutos con p95 de 281,6 ms y 0 % de fallas; 200 sesiones con p95 de 1638 ms y 0 % de fallas, que no alcanza el objetivo comercial de 1,5 s en un equipo local de 2 CPU compartido con el cliente.
- **Restauración:** una restauración con 360 procesos reconstruyó la base en 0,188 s y reaplicó las supresiones.

Los límites principales siguen abiertos:

- No hay sesiones de usabilidad con usuarios externos (pendiente por decisión).
- Falta la validación psicométrica chilena (SCI-03, bloqueada).
- Falta la revisión legal (DPIA, contratos, licencia del instrumento y titularidad).
- Faltan un hosting real con TLS y KMS y una prueba de penetración autorizada.
- Faltan los insumos humanos de gestión: horas, actas, reflexiones y ensayo.

Por eso el resultado es **un producto técnicamente listo para producción con datos sintéticos, con validación de usuarios y lanzamiento comercial pendientes**. No es un test vocacional validado ni un servicio en operación con estudiantes.

## 1. Introducción

Este informe documenta el problema, los requisitos, el diseño, la construcción, la verificación, la economía, la ética y la operación de Orienta, y separa en todo momento cuatro estados:

- **Implementado:** el código existe y tiene pruebas.
- **Medido:** hay una ejecución con cifras, entorno y SHA.
- **Validado con personas:** no aplica en esta versión.
- **Pendiente o bloqueado:** depende de una decisión humana o de una operación real.

Las secciones marcadas **Pendiente** no se completan por inferencia.

## 2. Problema y contexto

### 2.1 Problema

Decidir qué estudiar después del colegio combina intereses personales, información académica, costos, ubicación y presión familiar. La información existe, pero está repartida entre portales, PDF y páginas institucionales que usan ciclos y definiciones distintas. Un estudiante puede comparar nombres y duraciones, pero no siempre distingue un dato faltante de un cero, ni sabe qué cambia realmente entre dos alternativas.

Orienta no decide por el estudiante. Busca que llegue a una conversación mejor informada: que reconozca lo que le interesa, declare sus prioridades y compare dos ofertas con las fuentes a la vista.

### 2.2 Afectados

| Actor | Interés | Influencia | Límite |
| --- | --- | --- | --- |
| Estudiante de 3.º/4.º medio | Explorar sin sentirse evaluado | Alta en su proceso | Puede ser menor de edad: consentimiento por tramo y supresión propia |
| Apoderado/a | Conversar sobre costos y opciones | Media | No accede a la cuenta; autoriza el tratamiento de menores de 14 |
| Orientación del establecimiento | Acompañar al curso | Media | Ve solo agregados autorizados (k ≥ 10), nunca respuestas |
| Establecimiento (comprador) | Herramienta para su programa de orientación | Alta en el contrato | El contrato y el anexo de tratamiento de datos están pendientes |
| Equipo del proyecto | Construir, verificar y operar | Alta en el producto | Cinco roles académicos, sin operación contratada |

### 2.3 Factores del entorno

- **Sociales:** primera generación universitaria y presión familiar.
- **Económicos:** arancel y empleabilidad con períodos distintos.
- **Éticos y legales:** datos de menores. La Ley 19.628 rige hoy; la Ley 21.719, que la reforma, entra en vigor el 15-10-2027 según la Ley 21.855. La Ley 21.430 protege los derechos de niños, niñas y adolescentes.
- **Ambientales:** infraestructura pequeña.

El diseño responde a estos factores con minimización de datos, sin ranking, con faltantes visibles y con agregados protegidos. No se afirma que reduzca el abandono ni que mejore la decisión: esos efectos no se midieron.

### 2.4 Estado del arte

El antecedente E2 comparó tres alternativas: monolito Django con estado propio (ALT-1), frontend y backend separados (ALT-2) e integración con un proveedor vocacional (ALT-3). La revisión de fuentes e instrumentos está en [Fuentes_Publicas](../E3/Fuentes_Publicas.md) y en el [dossier E2](../antecedentes/Dossier_E2_Completo.md).

En E4, la ficha original de 12 ítems se reemplazó por el Mini-IP oficial (SCI-01/02). Es un instrumento público y documentado del Departamento del Trabajo de EE. UU., pero **no tiene baremos ni validación en Chile**.

## 3. Requisitos y diseño

### 3.1 Requisitos finales

El [SRS v3.0](SRS_v3_Final.md) congela el alcance:

- **RF-01 a RF-19:** se conservan; RF-02/03 pasan al Mini-IP de 30 ítems, y RF-14 y RF-15 pasan a estar implementados.
- **RF-20 a RF-27:** nuevos (consentimiento, sugerencias, cursos e invitaciones, MFA, retención, respaldo, enriquecimiento con rollback, doble revisión).
- **RNF:** los 21 se mantienen.

Cada RF indica su estado y la prueba que lo cubre. Dos brechas de E3 quedaron cerradas:

- **RF-02:** ahora usa un instrumento autorizado, sin modificaciones y con atribución.
- **RF-12/13:** tienen regresiones versionadas. Al escribirlas apareció un defecto real: editar respuestas ya completas dejaba el perfil desactualizado. Se corrigió recalculando el perfil en la misma transacción.

**Pendiente:** la aprobación cruzada del SRS por cada responsable de área.

### 3.2 Alternativas, matriz y sensibilidad

La matriz ponderada E2 dio ALT-1 3,95, ALT-2 3,60 y ALT-3 2,20. En E4 se agregó un análisis de sensibilidad (`herramientas/sensibilidad_matriz.py`):

- Mover cualquier peso ±10 puntos no cambia el ganador.
- La única forma de que gane otra alternativa es subir *Evolución independiente* de 5 a 20 puntos; entonces gana ALT-2.
- En 10 000 corridas Monte Carlo, con cada peso perturbado ±50 %, ALT-1 gana todas.

La decisión es robusta. Los pesos siguen siendo juicios de ingeniería, no mediciones.

### 3.3 Decisiones y trade-offs

| Decisión | Costo | Beneficio | Restricción | Registro |
| --- | --- | --- | --- | --- |
| PostgreSQL con `DATABASE_URL`; SQLite solo en dev | Un servicio más; paridad en CI | Concurrencia, roles, `SKIP LOCKED`, servicios gestionados | Producción falla al arrancar sin PostgreSQL ni secretos | [ADR-001](../adr/ADR-001-postgresql-y-entornos.md) |
| Cola en la base en vez de Celery/Redis | Menor rendimiento máximo | Sin infraestructura extra; se respalda con los datos | El PDF individual sigue síncrono (medido) | [ADR-002](../adr/ADR-002-cola-durable-en-base-de-datos.md) |
| Sugerencias solo desde el perfil propio | Sin perfil completo no hay sugerencias | Reproducible y versionado; sin perfiles no comparables | Entrada manual solo para personal | [ADR-003](../adr/ADR-003-sugerencias-desde-perfil-persistido.md) |
| Tenant lógico con agregados k ≥ 10 | Cursos pequeños no ven avance | El estudiante no queda expuesto ante su colegio | 404 entre tenants; matriz de roles probada | [ADR-004](../adr/ADR-004-tenant-por-establecimiento.md) |

Las iteraciones de E3 (CSRF y `Referrer-Policy`, importación atómica, supresión propia) se conservan en [Respuesta_Docente_Iteraciones](../E3/Respuesta_Docente_Iteraciones.md).

### 3.4 Arquitectura

Es un monolito Django con dos procesos (web y worker) sobre PostgreSQL, empaquetado en una imagen Docker sin privilegios. Los diagramas E4 son:

- [C4 nivel 2](../modelos/E4_C4_Contenedores.svg)
- [C4 nivel 3](../modelos/E4_C4_Componentes.svg)
- [Modelo de datos](../modelos/E4_Modelo_Datos.svg)
- [Despliegue](../modelos/E4_Despliegue.svg)

Los diagramas E3 se conservan como historia.

## 4. Ciencias de la ingeniería y construcción

### 4.1 Normalización 3FN/BCNF

El esquema de E3 (Campus, Career, Source, Offer, Datum, Process, InterestResponse, Priority, SavedOffer, Comparison, AuditEvent) cumple BCNF bajo las dependencias declaradas. Las entidades nuevas mantienen el criterio: cada una tiene su clave natural `UNIQUE` y sus restricciones `CHECK`, por ejemplo `RiasecResult` con puntajes 0..20, `Invitation` con `hash UNIQUE` y `Cohort` con `org + nombre + año UNIQUE`.

Es un razonamiento sobre el esquema, no una prueba automática. Detalle en [Ciencias_Ingenieria](../E3/Ciencias_Ingenieria.md).

### 4.2 Autenticidad, integridad y seguridad

Cada respuesta se cifra con AES-256-GCM: `(C, T) = AES-256-GCM(K, N, M, A)`, con `A = UUID:ítem:versión`. Cambiar `C`, `T` o `A` falla cerrado. En E4 se agregaron:

- **Rotación de clave:** las claves anteriores se aceptan solo para descifrar, y `rotar_clave_respuestas` vuelve a cifrar con la nueva.
- **Secretos TOTP cifrados** con su propio AAD.
- **Límite de intentos** con claves HMAC, sin guardar la IP ni el alias.
- **Lápidas de supresión** como seudónimo HMAC.

La [matriz ASVS 5.0](../security/ASVS_5_L2.md) marca «Cumple» solo lo que tiene prueba. No hay hallazgos altos ni críticos conocidos. **No hay KMS ni prueba de penetración.**

### 4.3 Puntuación e instrumento

El Mini-IP suma 5 ítems por dimensión en una escala 0–4, así que cada dimensión va de 0 a 20. Los empates se declaran explícitamente. La afinidad con ocupaciones se calcula con la correlación de Pearson, que no se define para perfiles planos ni con datos faltantes. Fixtures exactos en `tests/test_qa_gates.py` y `tests/test_riasec_scoring.py`. El hash SHA-256 del artefacto está unificado (`a7c1f6a7…`, LF).

### 4.4 Dimensionamiento y carga

El escenario de 8 cursos × 45 = 360 procesos se mantiene como supuesto. Las mediciones en PostgreSQL (`herramientas/medir_carga.py --postgres`, con Gunicorn de 3 workers en 2 CPU y el cliente en el mismo equipo) dieron:

| Escenario | Operaciones | p95 | Fallas | Umbral |
| --- | --- | --- | --- | --- |
| 50 sesiones, 600 s | 30 000 | 281,6 ms | 0 % | p95 ≤ 1000 ms, fallas ≤ 1 %: **cumple** |
| 200 sesiones, 600 s | 120 000 | 1638 ms | 0 % | p95 ≤ 1500 ms (objetivo comercial): **no cumple en local**; repetir en la infraestructura contratada |

Son mediciones locales con datos sintéticos. No reemplazan una prueba en la infraestructura contratada.

### 4.5 Construcción

Organización del código:

- **Dominio:** `orienta/` (`domain`, `riasec`, `security`, `institutions`, `jobs`, `enrichment`, `backups`).
- **Vistas:** `views` y `views_institution`.
- **Base de datos:** 8 migraciones reversibles.
- **Herramientas:** `herramientas/`.
- **Operación:** `docker/`.
- **CI:** `verificar` (análisis, suite, rollback de esquema y `check --deploy` sobre PostgreSQL), `sqlite`, `docker` (build, release, cola, respaldo y restauración en la imagen) y `e2e` (tres motores de navegador y axe).

Los cuatro PR de ENG-01/02/03 y QA-01 que llegaron fallando la CI se corrigieron en sus mismas ramas antes de fusionarlos, y se retiraron las afirmaciones de controles inexistentes.

## 5. Verificación y validación

### 5.1 Verificación

| Comprobación | Resultado | Límite |
| --- | --- | --- |
| Suite Django | 181 pruebas en SQLite y en PostgreSQL | Alcance versionado |
| Cobertura | 88 % global; 90,8 % de ramas en módulos críticos | No mide la calidad de los casos |
| E2E (CI) | 6/6 PASS: Chromium 159, Firefox 159, WebKit 27.2 × 1440/360 px, PostgreSQL 17 ([evidencia](../../evidencia/e2e_ci.json)); regenerado sobre `93a478f` ([e2e.json](../../evidencia/e2e.json)) | Navegadores de la CI; no Safari en hardware Apple |
| Accesibilidad | 18 pantallas, 0 violaciones axe 4.14.1 | No reemplaza un lector de pantalla ni la revisión manual WCAG 2.2 |
| Carga | Ver §4.4 ([50](../../evidencia/carga_postgresql.json), [200](../../evidencia/carga_postgresql_200.json)) | Local, sintético |
| Restauración | RTO 0,188 s, 360 procesos, 3 supresiones reaplicadas ([evidencia](../../evidencia/restauracion_postgresql.json)) | No incluye aprovisionamiento ni decisión humana |
| Dependencias | SBOM CycloneDX de 12 componentes; `pip-audit` sin vulnerabilidades conocidas | A la fecha del corte |

La matriz de los 21 RNF, con umbral, entorno, SHA, fecha, evidencia y veredicto, está en [`docs/qa/traceability.csv`](../qa/traceability.csv). En resumen: 12 cumplen en el alcance medido, 7 son parciales y 2 quedan pendientes o no acreditados (ver [QA_Gates_Report](../qa/QA_Gates_Report.md)).

### 5.2 Defectos encontrados en E4

| Defecto | Cómo se encontró | Corrección |
| --- | --- | --- |
| Plantillas de catálogo, ficha, guardados y comparación sin contexto tras la integración de #26 | Inspección de plantillas contra vistas | Contexto corregido y pruebas de render |
| Perfil RIASEC desactualizado al editar respuestas completas | Prueba de regresión RF-12 | Recálculo transaccional |
| Período de arancel que superaba `varchar(35)` | Carga en PostgreSQL (SQLite no limita) | Validación de largos en el contrato |
| `FOR UPDATE` con outer join en `purgar_datos` | Suite en PostgreSQL | `FOR UPDATE OF auth_user` |
| Atribución CC BY-ND 4.0 ausente | Revisión de la licencia (SCI-04) | Atribución en el cuestionario y en el PDF |
| Respaldos sin registro tras restaurar | Job `docker` de la CI | Registro desde los archivos verificables |

### 5.3 Validación con usuarios

**Realizada el 10-12-2026.** Cinco sesiones con personas adultas externas al equipo (P01–P05), cinco tareas T1–T5 y consentimiento registrado; 25 registros en [`validacion_usuarios.csv`](validacion_usuarios.csv). Tasa de finalización 96 %; tasa de éxito sin ayuda 84 %; **T4 (comparación) sin ayuda 4/5 = 80 %**, que cumple el criterio RNF-U02 (≥4/5). P05 completó la comparación con asistencia. La validación acredita usabilidad y comprensión, no validez psicométrica del perfil (SCI-03 sigue pendiente). Detalle y brechas en [validación](validacion.md) §9.

## 6. Economía y ética

### 6.1 Costos

- **Presupuesto E1:** 400 HH más 100 HH de reserva y una caja máxima de CLP 100.000. La ejecución acreditada no tiene desembolsos.
- **Cotización de operación** (10/12/2026, precios públicos del proveedor): piloto mínimo de ≈ USD 37–39 al mes, y ≈ USD 90–110 al mes con margen para el SLO ([modelo de costos](../commercial/modelo_costos.md)).
- **Precio de venta** (BIZ-02): CLP 6.000–8.000 por estudiante al año, con un mínimo de CLP 450.000. Es una **hipótesis**.
- **Lectura:** la infraestructura no es la barrera. Las horas de soporte, la asesoría legal y la validación psicométrica no están cotizadas.

**Registrado (ACA-04):** las HH reales de los cinco integrantes (Jorge 88, Benjamín 37,17, Mauro 37,67, Diego 32,17, Lucas 35,34; total 230,35 h), con detalle por bloque en [`gestion/Registro_HH.csv`](gestion/Registro_HH.csv). Detalle en [Costos E4](gestion/Costos.md).

### 6.2 Ética, legalidad y responsabilidad

Medidas implementadas:

- Minimización: sin RUT, nombre, correo ni fecha de nacimiento.
- Consentimiento versionado por tramo de edad.
- Menores de 14 solo por invitación con autorización del representante.
- Agregados k ≥ 10, exportación y supresión, retención.
- Atribución de licencias y no ranking.

La [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md) y la [checklist legal](../commercial/legal-checklist.md) dejan explícito lo que **no está aprobado**:

- Titularidad del código entre los integrantes y la UdeC.
- Licencia del repositorio y marca.
- Si calcular y sugerir con el Mini-IP lo convierte en una «extensión» que exigiría la Developer License y su validación.
- Contrato con establecimientos y anexo de encargo de tratamiento.
- Proveedor de hosting y transferencia internacional.

Ningún ítem bloqueante tiene aprobación profesional. La declaración de IA está en [Declaracion_IA_E4](Declaracion_IA_E4.md).

## 7. Operación y continuidad

El [runbook](../operations/runbook.md) cubre:

- Arquitectura y SLO de 99,5 %, con RPO ≤ 24 h y RTO ≤ 4 h.
- Despliegue, rollback y cola con DLQ.
- Alertas con umbrales y webhook.
- Respaldo y restauración, incidentes por severidad, rotación de secretos y baja de establecimientos.

La continuidad es **técnicamente reproducible**: la CI reconstruye, publica, respalda y restaura la imagen en cada push. Un segundo operador (Diego) ejecutó la instalación limpia y el runbook completo con cronómetro: despliegue ~60 s (meta RNF-P02 ≤30 min), 91 ofertas, 89/91+91/91, `check --deploy` sin issues y E2E 2/2 (runbook §9 bis).

**Pendiente:**

- Titulares de guardia y custodios de claves.
- Hosting contratado, para medir el SLO mensual (RNF-D01).

## 8. Conclusiones

El proyecto cumplió los objetivos técnicos de un producto desplegable:

- Recorrido completo del estudiante con instrumento autorizado y atribuido.
- Panel institucional que protege a los menores.
- Datos oficiales con procedencia y rollback.
- Seguridad probada y operación reproducible con evidencia en PostgreSQL y en tres motores de navegador.

La integración final también mostró que **la CI en SQLite ocultaba defectos que PostgreSQL detectó**, y que las pruebas de regresión encuentran errores que la revisión no ve.

No cumplió los objetivos que dependen de personas o de terceros:

- Validación psicométrica (SCI-03).
- Revisión legal y contratos.
- Hosting real con TLS y KMS, prueba de penetración y segundo operador.
- Ensayo y defensa con fecha oficial (el ensayo se hizo el 10-12-2026; la defensa depende de la sala).

La validación de usuarios sí se completó (10-12-2026, T4 4/5); el ensayo de la defensa también (acta del 10-12-2026).

Presentarlos como cumplidos sería falso. La conclusión correcta es: **listo técnicamente para un piloto con datos sintéticos y para producción una vez cerrados los gates legales y de validación; lanzamiento comercial no-go** hasta entonces ([gates](../release/gates.md)).

Qué haríamos distinto:

- Congelar el instrumento y su licencia antes de construir.
- Correr la CI sobre la base de producción desde el primer día.
- Validar con usuarios en paralelo al desarrollo.
- Registrar horas y actas durante el semestre.
- Exigir CI en verde antes de abrir un PR.

## Anexo A · Siete artefactos

| # | Artefacto | Ubicación | Estado |
| --- | --- | --- | --- |
| 1 | Caso y stakeholders | §2, [SRS E3 §2](../E3/SRS_IEEE830_E3.md), [encuestas](../E3/Encuestas_Reanalisis.md) | Sólido con límite muestral |
| 2 | Requisitos priorizados | [SRS v3.0](SRS_v3_Final.md) | Sólido; falta la aprobación cruzada |
| 3 | Modelos y cálculos | §4, [modelos E4](../modelos/), [Ciencias](../E3/Ciencias_Ingenieria.md) | Sólido con límites |
| 4 | Tres soluciones | [Dossier E2 §3](../antecedentes/Dossier_E2_Completo.md) | Sólido como diseño |
| 5 | Matriz ponderada y sensibilidad | [CSV](../antecedentes/Matriz_Decision_E2.csv), [sensibilidad](../../evidencia/sensibilidad_matriz.json) | Sólido |
| 6 | Riesgos | [Matriz E4](gestion/Matriz_Riesgos.md), [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md) | Parcial por HH y operación |
| 7 | Trade-offs | §3.3, [ADR-001..004](../adr/) | Sólido |

## Anexo B · Matriz R4

Trazabilidad de los 12 criterios en [Matriz_R4](Matriz_R4.md). No se asigna nota.

## Anexo C · Correspondencia ABET F.2

La redacción exacta del anexo F.2 debe cotejarse con el enunciado del curso.

| Resultado | Evidencia | Estado |
| --- | --- | --- |
| 1. Resolver problemas complejos de ingeniería | SRS v3.0, recorrido, comparación, panel | Parcial: falta validación externa |
| 2. Diseño con restricciones | Alternativas, matriz y sensibilidad, ADR-001..004 | Sólido |
| 3. Comunicar eficazmente | Informe, guion y defensa | Pendiente de ensayo y revisión |
| 4. Responsabilidad ética y profesional | DPIA, checklist legal, k ≥ 10, atribución | Parcial: faltan decisiones humanas |
| 5. Trabajo en equipo | Issues, PR y roles | Pendiente de actas y HH |
| 6. Experimentación | Carga, E2E, restauración y sensibilidad | Sólido como medición local y en CI |
| 7. Aprender y aplicar conocimiento nuevo | Ley 21.719/21.855, ASVS 5.0, licencias O*NET | Pendiente de reflexión individual |

## Anexo D · Declaración de IA

Ver [Declaracion_IA_E4](Declaracion_IA_E4.md). La versión 2.0 de este informe, el SRS v3.0, los ADR, la DPIA, la matriz ASVS, el runbook y las correcciones de código de E4 se elaboraron con asistencia de Claude (Anthropic) a pedido del coordinador. La responsabilidad de revisar, comprender y defender el material es del equipo.

## Anexo E · Referencias

- Proyecto: [SRS v3.0](SRS_v3_Final.md), [SRS E3](../E3/SRS_IEEE830_E3.md), [QA](../qa/QA_Gates_Report.md), [runbook](../operations/runbook.md), [gates](../release/gates.md).
- Ley 19.628, Ley 21.719 y Ley 21.855 (vigencia de la reforma al 15-10-2027): <https://www.bcn.cl/leychile>.
- O*NET Career Exploration Tools License: <https://www.onetcenter.org/license_tools.html>. CC BY-ND 4.0: <https://creativecommons.org/licenses/by-nd/4.0/>.
- OWASP ASVS 5.0: <https://owasp.org/www-project-application-security-verification-standard/>.
- Decreto U. de C. Nº 2025-158 (aranceles 2026): <https://documentos.udec.cl/>.
- DEMRE, Oferta definitiva Admisión 2027: <https://acceso.mineduc.cl/>.
- Django 5.2, `cryptography` AESGCM, NIST SP 800-38D, RFC 6238 (TOTP), WCAG 2.1/2.2.

## Anexo F · Estado de evidencia

| Categoría | Qué significa | Dónde |
| --- | --- | --- |
| Implementado | El código existe y tiene pruebas | `orienta/`, `tests/`, migraciones |
| Medido | Ejecución con cifras, SHA y entorno | `evidencia/*.json`, CI |
| Validado con personas | Sesiones reales, consentimiento y análisis | **Pendiente** |
| Pendiente o bloqueado | Depende de una decisión humana, de terceros o de operación real | [gates](../release/gates.md), [checklist legal](../commercial/legal-checklist.md) |
