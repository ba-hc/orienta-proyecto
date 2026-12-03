# Orienta · Informe final E4

**Estado: borrador consolidado, no entrega final.** Este documento integra evidencia existente y marca los capítulos que dependen de otras issues o de insumos humanos. No declara validación con personas, aprobación docente ni cierre de E4.

Corte de referencia: `work/orienta-aca-jorge`, 03/12/2026. Producto E3: `e04eb2d`. Documentación H1: `e0c075a`. Paquete E2: `ba-hc/orienta-grupo9@a92f1fd`.

## Resumen ejecutivo

Orienta es una aplicación web académica para explorar intereses, ordenar prioridades y comparar dos ofertas de educación superior sin ranking ni recomendación automática. El problema de partida es acotado: estudiantes de 3.º y 4.º medio enfrentan una decisión con información dispersa y presión por elegir. La encuesta de E1 —muestra de conveniencia, no representativa— registró 82 de 156 respuestas (52,6 %) con alta identificación (4–5) con el miedo a equivocarse y 45 de 156 (28,8 %) con la frase «aún no sé qué carrera estudiar». Esos datos describen el problema, no validan la solución.

El producto construido es un monolito Django con autenticación, ficha original de 12 ítems, resumen de intereses, prioridades, catálogo UdeC 2027 de 91 ofertas y comparación factual de dos alternativas. No hay chat, pago, diagnóstico, ranking ni recomendación. Las respuestas se cifran con AES-256-GCM y el acceso se aísla por propietario. La demo usa datos sintéticos y un runtime local fuera de Git.

La verificación técnica disponible es local: 24 pruebas, 414/421 líneas (98,34 %) y 89/92 ramas (96,74 %); cuatro recorridos E2E en Chromium y Firefox; 50 usuarios virtuales durante 600 s con 30.000 operaciones, p95 de 697,2 ms y 0 fallos; 12 pantallas revisadas con axe sin violaciones automáticas; restauración medida en 0,496 s. Los 21 RNF tienen método, resultado y veredicto, pero varios quedan parciales: RNF-D01, RNF-S03, RNF-S05, RNF-U01, RNF-U02 y RNF-P01/P02 no se acreditan como operación real o validación humana.

Los límites principales son: no hay sesiones de uso con estudiantes externos; no hay TLS, cifrado integral, KMS ni retiro operativo de datos; no se probó PostgreSQL ni la instalación por un segundo integrante; RF-02 sigue sin instrumento autorizado; y las decisiones de licencia, visibilidad y marca UdeC están pendientes. Por eso el resultado es una **demo académica verificada en su alcance local**, no un test vocacional validado ni un servicio operativo.

## 1. Introducción

Este informe documenta el diseño, la construcción, la verificación y los límites de Orienta. Su propósito es entregar una base revisable para E4, no sustituir la defensa ni la revisión de cada área. El alcance se limita a un prototipo local con datos sintéticos; cualquier uso con personas reales requiere cerrar los gates de privacidad, consentimiento y operación.

El documento se apoya en el SRS E3, las mediciones de RNF, la suite de pruebas, el paquete E2 recuperado y la documentación H1. Cuando una afirmación depende de una fuente externa o de una ejecución histórica, se enlaza la evidencia y se indica su límite. Las secciones marcadas **Pendiente** no se completan por inferencia.

## 2. Problema y contexto

### 2.1 Problema

La decisión de continuar estudios superiores combina intereses personales, información académica, costos, ubicación y presión familiar. La información existe, pero está distribuida en portales, PDF y páginas institucionales con ciclos y definiciones distintas. El estudiante puede comparar nombres y duraciones, pero no siempre distingue un dato faltante de un valor cero ni entiende qué cambia entre dos alternativas.

Orienta no busca decidir por el estudiante. Busca que llegue a una conversación mejor informada: que reconozca lo que le interesa, declare prioridades, guarde alternativas y compare dos ofertas con fuentes visibles. La elección sigue siendo suya.

### 2.2 Afectados y contexto

| Actor | Interés | Influencia | Límite |
| --- | --- | --- | --- |
| Estudiante de 3.º/4.º medio | Explorar sin sentirse evaluado | Alta en su proceso | Puede ser menor de edad; requiere cuidado de datos |
| Apoderado/a | Conversar sobre costos y opciones | Media | No accede a la cuenta del estudiante |
| Orientador/a o docente | Acompañar la exploración | Media | No reemplaza una asesoría psicopedagógica |
| Equipo del proyecto | Construir y verificar | Alta en el producto | Cinco roles académicos, sin operación contratada |

El contexto incluye factores sociales (primera generación, presión familiar), económicos (arancel y empleabilidad con períodos distintos), éticos (menores, datos personales, no diagnóstico) y ambientales (infraestructura local de bajo consumo). El diseño responde a esos factores con minimización de datos, ausencia de ranking y exhibición de faltantes. No se afirma que la aplicación reduzca el abandono ni que mejore una decisión de carrera: esos efectos no se midieron.

### 2.3 Soluciones existentes y estado del arte

El antecedente E2 comparó tres alternativas: monolito Django con estado propio (ALT-1), frontend/backend/base separados (ALT-2) e integración con un proveedor vocacional (ALT-3). La matriz ponderada dio 3,95 / 3,60 / 2,20, con pesos derivados de requisitos y restricciones. Son juicios de ingeniería, no un benchmark. La revisión de fuentes públicas y de instrumentos se conserva en [Fuentes_Publicas](../E3/Fuentes_Publicas.md) y en el [dossier E2](../antecedentes/Dossier_E2_Completo.md).

La ficha de 12 ítems es original y exploratoria. No es el Mini-IP, no es RIASEC validado y no tiene baremos chilenos. La licencia CC BY 4.0 de su texto es una propuesta, no una concesión formal. Esta distinción es parte del diseño: evita presentar una exploración educativa como instrumento psicométrico.

## 3. Requisitos y diseño

### 3.1 Requisitos finales

El SRS E3 contiene 19 RF (los 17 de E1 más RF-18 de importación y RF-19 de supresión), 21 RNF, 10 reglas de negocio y 7 restricciones de diseño. El recorrido Must cubre acceso, ficha, resumen, prioridades, catálogo, ficha de oferta, guardado, par, comparación, recuperación y supresión. Should cubre reanudación y revisión; Could/Won't quedan fuera del corte.

Dos brechas condicionan el cierre:

- **RF-02:** E1 pide «presenta y registra ítems de instrumento autorizado» y una precondición de instrumento seleccionado legalmente. E3 usa una ficha original no validada. No se declara equivalencia ni cierre.
- **RF-12/13:** la implementación existe, pero la prueba versionada es incompleta; la trazabilidad los asocia a `test_RF04`. Una regresión estable sigue pendiente.

La matriz de requisitos y su estado están en [Matriz_Requisitos](../H1/Matriz_Requisitos.md); la trazabilidad RF→RB→RNF→componente→prueba, en [Trazabilidad_RF_RB](../E3/Trazabilidad_RF_RB.md).

### 3.2 Alternativas y decisión

Las tres alternativas se describen con el mismo nivel de detalle en el dossier E2. ALT-1 se eligió por menor complejidad operativa para cinco roles, estado propio y posibilidad de verificar el recorrido sin integrar un proveedor externo. ALT-3 se descartó por licencia, API, consentimiento y costo no verificados; ALT-2, por costo de integración y operación sin un equipo dedicado. La decisión es reconstruible desde la matriz, pero no prueba que sea la mejor en un mercado real.

### 3.3 Iteraciones y trade-offs

Se documentan tres iteraciones:

1. **Corrección de CSRF y `Referrer-Policy`:** un formulario legítimo devolvía 403 por `Origin: null`. Se pasó a `same-origin` y se conservaron las pruebas negativas. Trade-off: menos aislamiento de referrer, más compatibilidad con el flujo.
2. **Importación atómica del catálogo:** un lote corrupto podía dejar datos parciales. Se agregó validación completa, transacción y clave `URL+hash`. Trade-off: más costo de importación, menos riesgo de mezclar fuentes.
3. **Supresión propia:** RF-11 solo recuperaba; se agregó RF-19 con confirmación literal y `CASCADE`. Trade-off: una operación destructiva más, con confirmación explícita y evento sin identidad.

Los trade-offs se enuncian como costo→beneficio→restricción en [Respuesta_Docente_Iteraciones](../E3/Respuesta_Docente_Iteraciones.md). El efecto está verificado solo donde hay prueba; no se generaliza a toda la arquitectura.

### 3.4 Arquitectura

La arquitectura es un monolito Django con presentación HTML, dominio y persistencia en un solo despliegue. El navegador ejecuta HTML/CSS y JavaScript mínimo; la base local es SQLite y la base objetivo del diseño es PostgreSQL, aún no probada. Un comando interno importa snapshots revisados; los respaldos son privados y cifrados; no hay dependencia de un proveedor activo.

Los diagramas C4 L1/L2/L3, el modelo de datos y la secuencia de comparación están en [modelos E3](../modelos/) y [modelos E2](../antecedentes/modelos/). El despliegue actual es local; no hay entornos diferenciados ni rollback probado. Esa brecha corresponde a ENG-01 y se declara en la matriz R4 (C6).

## 4. Ciencias de la ingeniería y construcción

### 4.1 Normalización 3FN/BCNF

La relación universal duplicaría fuente e identidad en cada respuesta. Se descompone en Campus, Career, Source, Offer, Datum, Process, InterestResponse, Priority, SavedOffer, Comparison y AuditEvent. Bajo las dependencias declaradas, todo determinante no trivial es una superclave; por implicación, las relaciones cumplen BCNF y 3FN. No se afirma que una prueba automática demuestre normalización: es un razonamiento sobre el esquema y sus restricciones.

La descomposición sin pérdida se apoya en uniones por claves maestras; las restricciones `UNIQUE` impiden asociaciones y respuestas duplicadas, `CHECK` impide la autocomparación y `FK PROTECT` conserva fuentes y carreras referidas. Las pruebas `test_CI1_database_blocks_duplicates_and_self_comparison`, `test_RF18_catalogue_atomic_rejection_and_repeatable_import` y `test_RF19_own_confirmed_deletion_cascades` observan el efecto. El detalle y los límites están en [Ciencias_Ingenieria](../E3/Ciencias_Ingenieria.md).

### 4.2 Autenticidad e integridad

Cada respuesta se cifra con AES-256-GCM: `(C, T) = AES-256-GCM(K, N, M, A)`, con `K` de 32 bytes, `N` aleatorio de 12 bytes, `M` = respuesta 1..5 y `A` = `UUID:ítem:versión`. El almacenamiento es `N||C||T`. Cambiar `C`, `T` o `A` invalida la etiqueta y falla cerrado. La cota de colisión de nonce para 4.320 respuestas es aproximadamente `1,18 × 10^-22` por clave; no justifica reutilizar nonce ni operar indefinidamente con la misma clave.

Las pruebas cubren credencial válida/incorrecta/caducada, lectura y supresión ajena, nonces distintos, manipulación de etiqueta, cambio de UUID/ítem, contenido alterado y CSRF ausente. Son evidencia reproducible, no certificación criptográfica. El cifrado no cubre todo SQLite, prioridades ni respaldos; no hay TLS público ni KMS. El entorno admite solo datos de prueba.

### 4.3 Dimensionamiento

El escenario declara 8 cursos × 45 = 360 procesos y 50 sesiones (45 + 5 de margen). El 8 es un supuesto, no una matrícula observada. El catálogo tiene 91 códigos, 3 campus y 3 duraciones verificadas; arancel y empleabilidad sin período comprobable permanecen ausentes. La comparación recorre un conjunto fijo de tres dimensiones numéricas más ubicación: O(d) en tiempo y memoria, sin suma de conveniencia.

La carga de 50 VU/600 s generó 30.000 operaciones con 70/30 lectura/escritura. El p95 fue 697,2 ms y no hubo fallos. Es una medición local; no demuestra capacidad institucional ni comportamiento en PostgreSQL.

### 4.4 Construcción

El código se organiza en `orienta/` (modelos, vistas, dominio, catálogo, middleware), `templates/`, `static/`, migraciones y `herramientas/`. La suite tiene 24 pruebas; el flujo se verificó con Playwright en Chromium y Firefox. No hay chat, pago, ranking ni recomendación. La ficha y el resumen muestran faltantes; no convierten un dato ausente en cero.

La construcción se aparta de la PoC E2 en persistencia y controles. La PoC es un antecedente sintético de 15 contratos HTTP/criptográficos y 23 contratos SQLite; no es el MVP. El paquete E2 recuperado permite leer el diseño, pero sus reportes son históricos y no se reejecutaron en ACA-01.

## 5. Verificación y validación

### 5.1 Pruebas y cobertura

| Comprobación | Resultado | Límite |
| --- | --- | --- |
| Suite Django | 24 tests, exit 0 | Solo el alcance versionado |
| Cobertura | 414/421 líneas (98,34 %), 89/92 ramas (96,74 %) | No mide calidad de casos ni validación |
| E2E Playwright | 4 recorridos PASS en Chromium y Firefox | Versiones y entorno locales |
| Accesibilidad automática | 12 pantallas, 0 violaciones axe | No sustituye revisión manual ni lector de pantalla |
| Carga | 50 VU, 600 s, 30.000 operaciones, p95 697,2 ms, 0 fallos | SQLite local, datos sintéticos |
| Restauración | RTO 0,496 s; snapshot 0,488 s | RPO 24 h no operativo |
| Seguridad funcional | CSRF, acceso cruzado, manipulación de etiqueta | No es auditoría exhaustiva |

La evidencia cruda está en [pruebas.log](../../evidencia/pruebas.log), [cobertura.json](../../evidencia/cobertura.json), [e2e.json](../../evidencia/e2e.json), [auditoria_web.json](../../evidencia/auditoria_web.json), [carga.json](../../evidencia/carga.json) y [restauracion.json](../../evidencia/restauracion.json).

### 5.2 RNF

Los 21 RNF se midieron con método, resultado y veredicto en [RNF_Mediciones](../E3/RNF_Mediciones.md). El resumen honesto es:

- **Cumplen en el alcance local:** R02, R03, R04, S01, S02, S04, U03, C01, C02, M01, M02 y M03, con las condiciones de cada fila.
- **Parciales:** R01 (sin p75/INP de campo), D02 (RTO local, RPO no operativo), S05 (supresión activa, sin estudio real), U01 (axe, sin revisión manual), P01/P02 (CI y runbook, sin segundo operador humano).
- **No acreditados:** D01 (disponibilidad mensual), S03 (TLS y cifrado integral) y U02 (validación con usuarios).

No se presenta un RNF parcial como cumplido. La distinción entre «medido en local» y «validado en operación» se mantiene en todo el informe.

### 5.3 Validación con usuarios

El protocolo de [Validación_Usuarios](../E3/Validacion_Usuarios.md) define cinco tareas, consentimiento, análisis y regla de decisión (4/5 para RNF-U02). El CSV solo tiene encabezados: **no se ejecutaron sesiones reales**. Las encuestas E1 no son usabilidad; los tests, bots y evaluaciones de IA no son estudiantes. Por eso la validación se declara **pendiente**, no «casi completa».

### 5.4 Defectos

[Defectos.csv](../E3/Defectos.csv) registra D01–D08. D01–D05 y D08 están cerrados con evidencia; D06 (uso externo) y D07 (TLS/cifrado integral) siguen abiertos. Ningún defecto abierto se oculta en el resumen ejecutivo.

## 6. Economía y ética

### 6.1 Costos

El presupuesto E1 estimó 400 HH + 100 HH de reserva, con una caja máxima de CLP 100.000. La ejecución acreditada no tiene desembolsos nuevos: no se contrató hosting, dominio, validación ni licencia. El costo de la recuperación E2 fue CLP 0 incremental; el paquete añade 5,3 MB al repositorio.

La valorización de E3 usa un rango de ingreso de egresados (CLP 2,5–3,0 millones/mes) convertido a 182 h/mes: CLP 13.736–16.484/h; para 400 HH, CLP 5.494.400–6.593.600. Es una sensibilidad, no una cotización. No hay HH reales por integrante, por lo que no se calcula variación. El detalle está en [Costos E4](gestion/Costos.md).

### 6.2 Ética, legalidad y responsabilidad

El sistema trata datos de estudiantes, potencialmente menores. El diseño responde con minimización (sin RUT por defecto), alias, sesión de 30 min, aislamiento por propietario, cifrado de respuestas y supresión. Pero el cifrado no cubre todo el almacenamiento, no hay TLS público ni KMS, y la demo no debe usarse con datos reales.

Las decisiones pendientes son explícitas: visibilidad y licencia del repositorio; permiso de la marca UdeC; metadatos de documentos; exposición de un tercero en comentarios docentes; instrumento autorizado para RF-02; y tratamiento de datos de menores. El proyecto decidió **no** implementar ranking, diagnóstico, chat IA, pago ni recomendación automática. También decidió no inventar participantes, firmas, horas ni aprobaciones.

La declaración de IA de E3 se conserva; la de E4 está en [Declaracion_IA_E4](Declaracion_IA_E4.md). La responsabilidad académica de revisar, comprender y defender el material sigue en el equipo.

## 7. Operación y continuidad

La operación actual es una demo local: runtime fuera de Git, claves en `.runtime/`, SQLite, Gunicorn en loopback y datos sintéticos. El runbook de H1 permite inicializar, migrar, importar el catálogo y levantar el servicio. La restauración se midió con un snapshot consistente y verificación de integridad; el RTO local fue 0,496 s.

Lo que falta para operar:

- Entornos diferenciados y PostgreSQL probado (ENG-01).
- TLS, cifrado integral, KMS y política de retención (ENG-02).
- Monitoreo, alertas, respaldos periódicos y responsable de incidentes.
- Purga de respaldos y retiro operativo de datos.
- Instalación por un segundo integrante y runbook validado por esa persona.
- Deuda técnica con dueño y esfuerzo estimado.

No hay un responsable aceptado para el período siguiente. Por eso la continuidad se declara **parcial**: existe un plan local y un mecanismo de restauración, no una operación institucional.

## 8. Conclusiones

El proyecto cumplió los objetivos técnicos de su alcance local: recorrido completo, persistencia, aislamiento por propietario, cifrado de respuestas, catálogo importable y comparación sin ganador. La verificación tiene cifras reproducibles y límites declarados. La recuperación E2 cerró una brecha documental concreta: 79 activos inventariados, 76 coincidencias byte a byte y 51 enlaces locales sin errores.

No cumplió los objetivos que dependen de personas o de operación real: validación con estudiantes, instrumento autorizado, TLS/cifrado integral, PostgreSQL, segundo operador, licencia y marca. Presentar esos puntos como cumplidos sería falso. La conclusión correcta es **demo académica verificada, validación pendiente**.

Qué se haría distinto: congelar requisitos y resolver RF-02 antes de construir la ficha; separar entornos desde el inicio; executar la validación con usuarios en paralelo al desarrollo, no al final; y registrar horas y actas durante el semestre, no reconstruirlas después. Estas son lecciones de ingeniería, no una justificación retroactiva.

## Anexo A · Siete artefactos

| # | Artefacto | Ubicación | Estado |
| --- | --- | --- | --- |
| 1 | Caso y stakeholders | [SRS E3 §2](../E3/SRS_IEEE830_E3.md), [encuestas](../E3/Encuestas_Reanalisis.md) | Sólido con límite muestral |
| 2 | Requisitos priorizados | [SRS E3 §3–4](../E3/SRS_IEEE830_E3.md), [matriz H1](../H1/Matriz_Requisitos.md) | Parcial por RF-02 |
| 3 | Modelos y cálculos | [Ciencias](../E3/Ciencias_Ingenieria.md), [modelos](../modelos/) | Sólido con límites |
| 4 | Tres soluciones | [Dossier E2 §3](../antecedentes/Dossier_E2_Completo.md) | Sólido como diseño |
| 5 | Matriz ponderada | [CSV](../antecedentes/Matriz_Decision_E2.csv), [XLSX](../antecedentes/Matriz_Decision_E2.xlsx) | Sólido como juicio |
| 6 | Riesgos | [Matriz E4](gestion/Matriz_Riesgos.md) | Parcial por HH/operación |
| 7 | Trade-offs | [Iteraciones](../E3/Respuesta_Docente_Iteraciones.md) | Parcial por efecto no medido |

## Anexo B · Matriz R4

La trazabilidad de los 12 criterios, con pesos y brechas, está en [Matriz_R4](Matriz_R4.md). No se asigna nota.

## Anexo C · Correspondencia ABET F.2

La redacción exacta del anexo F.2 debe cotejarse con el enunciado del curso. Esta tabla usa los siete resultados de ABET como referencia y declara la evidencia local; no sustituye esa cotejación.

| Resultado | Evidencia | Estado |
| --- | --- | --- |
| 1. Identificar, formular y resolver problemas complejos de ingeniería | SRS, problema, requisitos, recorrido y comparación | Parcial: falta validación externa |
| 2. Aplicar diseño de ingeniería con restricciones | Tres alternativas, matriz, restricciones RC-01..07 | Sólido como diseño |
| 3. Comunicar eficazmente | Informe, guion, dossier y defensa preparada | Pendiente de ensayo y revisión |
| 4. Reconocer responsabilidades éticas y profesionales | Exposición, licencias, decisiones pendientes | Parcial: faltan decisiones humanas |
| 5. Funcionar en equipo | Roles, issues y plantillas | Pendiente de actas y HH |
| 6. Desarrollar y conducir experimentación | Pruebas, RNF, carga, restauración | Parcial: local, sin operación |
| 7. Adquirir y aplicar conocimiento nuevo | Bitácora, ciencias, iteraciones | Pendiente de reflexión individual |

## Anexo D · Declaración de IA

Ver [Declaracion_IA_E4](Declaracion_IA_E4.md). La declaración E3 se conserva como registro histórico.

## Anexo E · Referencias

- [SRS E3](../E3/SRS_IEEE830_E3.md), [Trazabilidad](../E3/Trazabilidad_RF_RB.md), [RNF](../E3/RNF_Mediciones.md), [Ciencias](../E3/Ciencias_Ingenieria.md).
- [Validación](../E3/Validacion_Usuarios.md), [Defectos](../E3/Defectos.csv), [Costos y riesgos E3](../E3/Costos_Riesgos_Plan.md).
- [Paquete E2](../antecedentes/README.md), [inventario](../antecedentes/INVENTARIO.csv), [procedencia](../antecedentes/PROCEDENCIA_E2.md).
- [Documentación H1](../H1/README.md), [Matriz de requisitos](../H1/Matriz_Requisitos.md), [Exposición y licencias](../H1/Exposicion_y_Licencias.md).
- [Rúbricas del curso](../fuentes/Rubricas_Proyecto_Semestral.pdf), [enunciado](../fuentes/Enunciado_Proyecto_Semestral.pdf), [SRS E1](../fuentes/SRS_E1_original.pdf).
- Django 5.2: <https://docs.djangoproject.com/en/5.2/topics/auth/passwords/>, <https://docs.djangoproject.com/en/5.2/ref/csrf/>.
- `cryptography` AESGCM: <https://cryptography.io/en/latest/hazmat/primitives/aead/#cryptography.hazmat.primitives.ciphers.aead.AESGCM>.
- NIST SP 800-38D: <https://csrc.nist.gov/pubs/sp/800/38/d/final>.
- WCAG 2.1/2.2: <https://www.w3.org/TR/WCAG21/>, <https://www.w3.org/TR/WCAG22/>.

## Anexo F · Estado de evidencia

| Categoría | Qué significa | Dónde |
| --- | --- | --- |
| Implementado | El código existe y el flujo se ejecuta | `orienta/`, `templates/`, migraciones |
| Medido | Hay una ejecución local con cifras | `evidencia/*.json`, `evidencia/*.log` |
| Validado con personas | Sesiones reales, consentimiento y análisis | No acreditado |
| Pendiente / bloqueado | Depende de decisión humana u operación | Matriz R4 y gestión E4 |

Este anexo evita que un lector confunda «medido en local» con «validado en uso real».
