# Guion de defensa E5 · 15 minutos + 10 de preguntas

Propuesta de preparación. Los tiempos se calibraron para 14:20 y dejan 40 segundos de holgura. La asignación de voces es una propuesta de trabajo: cada integrante debe confirmarla, estudiar el bloque completo y poder responder al menos una pregunta de otra área. La participación real se registra en el [acta de ensayo](Acta_Ensayo.md), no en este documento.

Reglas de la exposición: no mostrar credenciales, claves, correos, RUT ni consolas con datos privados; no afirmar validación con personas, operación institucional ni cifras que no estén en la evidencia; decir «no lo medimos» cuando corresponda.

## 1. Estructura y tiempos

| # | Intervalo | Voz propuesta | Bloque | Lámina |
| --- | --- | --- | --- | --- |
| 1 | 00:00–00:50 | Jorge | Problema, afectados y pregunta | 2 |
| 2 | 00:50–01:35 | Jorge | Alcance: qué es y qué no es | 3 |
| 3 | 01:35–02:25 | Benjamín | Requisitos y evolución E1→E4 | 4 |
| 4 | 02:25–03:10 | Benjamín | Tres soluciones y decisión | 5 |
| 5 | 03:10–04:10 | Mauro | Arquitectura y operación local | 6 |
| 6 | 04:10–04:55 | Mauro | Ciencias: 3FN/BCNF | 7 |
| 7 | 04:55–05:40 | Mauro | Ciencias: AES-256-GCM | 8 |
| 8 | 05:40–08:40 | Benjamín | Demo end-to-end y persistencia | 9 |
| 9 | 08:40–10:10 | Diego | Verificación, RNF y defectos | 10 |
| 10 | 10:10–11:00 | Lucas | Validación con usuarios: estado real | 11 |
| 11 | 11:00–12:00 | Lucas | Costos, riesgos y continuidad | 12 |
| 12 | 12:00–13:00 | Jorge | Ética, licencias y decisiones abiertas | 13 |
| 13 | 13:00–14:00 | Jorge | Conclusiones y aprendizaje | 14 |
| 14 | 14:00–14:20 | Todos | Cierre y paso a preguntas | 15 |

## 2. Bloques y contenido

### Bloque 1 · Problema y afectados (Jorge, 50 s)

«Orienta aborda una decisión acotada: un estudiante de 3.º o 4.º medio quiere explorar intereses y comparar dos ofertas de educación superior sin que un sistema decida por él. La información existe, pero está dispersa y mezcla ciclos, costos y definiciones. Nuestra encuesta E1 —muestra de conveniencia, no representativa— registró 82 de 156 respuestas con alta identificación con el miedo a equivocarse. Ese dato describe el problema; no valida la solución.

Los afectados directos son el estudiante, su apoderado y el orientador. El estudiante puede ser menor de edad, así que el diseño minimiza datos: alias, sin RUT por defecto, sesión corta y supresión propia. No prometemos reducir el abandono ni acertar una vocación: eso no se midió.»

### Bloque 2 · Alcance (Jorge, 45 s)

«El producto es un monolito Django con ficha original de 12 ítems, resumen de intereses, prioridades, catálogo UdeC 2027 de 91 ofertas y comparación factual de dos alternativas. No hay ranking, diagnóstico, chat de IA, pago ni recomendación automática. La comparación muestra duración, ubicación, prioridad y fuente; los faltantes se ven como faltantes, no como cero.

La ficha no es el Mini-IP ni RIASEC validado. Es un instrumento exploratorio, sin baremos chilenos. La licencia CC BY del texto es una propuesta, no una concesión formal. Esa distinción es parte del diseño, no una nota al pie.»

### Bloque 3 · Requisitos y evolución (Benjamín, 50 s)

«El SRS E3, base de este informe, parte de 17 RF y 21 RNF de E1, y agrega RF-18 de importación atómica y RF-19 de supresión propia. Los 11 Must originales se mantienen; RF-07 se divide en 07a y 07b sin perder trazabilidad. La matriz RF→regla→RNF→componente→prueba está versionada y marca lo que sigue parcial.

Dos brechas condicionan el cierre: RF-02 pedía un instrumento autorizado y hoy usamos una ficha original no validada; y la prueba versionada de RF-12/13 es incompleta. No presentamos esas brechas como resueltas. El congelamiento final depende de ACA-02 y de una decisión humana sobre RF-02.»

### Bloque 4 · Tres soluciones y decisión (Benjamín, 45 s)

«E2 comparó tres arquitecturas: monolito Django con estado propio, separación frontend/API/base y adquisición de un proveedor vocacional. La matriz ponderada dio 3,95, 3,60 y 2,20. Los pesos son juicios de ingeniería derivados de requisitos y restricciones, no mediciones de mercado.

Elegimos el monolito por menor costo operativo para cinco roles, estado propio y posibilidad de verificar el recorrido sin depender de un proveedor. La separación se descartó por integración y operación sin equipo dedicado; el proveedor, por licencia, API, consentimiento y costo no verificados. La decisión es reconstruible; no prueba que sea la mejor en un mercado real.»

### Bloque 5 · Arquitectura y operación (Mauro, 60 s)

«La arquitectura es un monolito Django con presentación HTML, dominio y persistencia en un solo despliegue. El navegador ejecuta HTML, CSS y JavaScript mínimo. La base local es SQLite; PostgreSQL es la base objetivo del diseño, pero no se probó. Un comando interno importa snapshots revisados.

El runtime vive fuera de Git, en `.runtime/`; las claves no se versionan. La demo corre en loopback con datos sintéticos. No hay TLS público, KMS ni entornos diferenciados. Esas son condiciones de ENG-01/ENG-02 y están declaradas como brecha, no como logro. La operación real exige TLS, cifrado integral, respaldo periódico y un responsable de incidentes.»

### Bloque 6 · 3FN/BCNF (Mauro, 45 s)

«La relación universal duplicaría fuente e identidad en cada respuesta. La descomposición separa Campus, Career, Source, Offer, Datum, Process, InterestResponse, Priority, SavedOffer, Comparison y AuditEvent. Bajo las dependencias declaradas, todo determinante no trivial es una superclave; por implicación, las relaciones cumplen BCNF y 3FN.

No afirmamos que una prueba automática demuestre normalización. Las pruebas observan consecuencias: unicidad, integridad referencial, rechazo de autocomparación y borrado en cascada sin perder catálogo. El razonamiento depende del dominio acotado y debe revisarse si cambia.»

### Bloque 7 · AES-256-GCM (Mauro, 45 s)

«Cada respuesta se cifra con AES-256-GCM. La clave es de 32 bytes, el nonce de 12 bytes es aleatorio y los datos asociados incluyen UUID del proceso, ítem y versión. Se almacena nonce, ciphertext y etiqueta. Cambiar contenido, etiqueta o contexto invalida la autenticación y falla cerrado.

La cota de colisión de nonce para 4.320 respuestas es aproximadamente 1,18 × 10^-22 por clave; no justifica reutilizar nonce ni operar indefinidamente con la misma clave. Las pruebas cubren manipulación de etiqueta, cambio de proceso o ítem, credencial incorrecta, caducidad y CSRF. Es evidencia reproducible; no es certificación criptográfica. El cifrado no cubre todo SQLite, prioridades ni respaldos, y no hay TLS público ni KMS.»

### Bloque 8 · Demo end-to-end (Benjamín, 180 s)

Aplicar el [guion de demo E3](../E3/Guion_Demo.md) y la [contingencia](Contingencia_Demo.md). Anunciar si el proceso está precargado. Secuencia mínima:

1. Entrar con alias sintético y mostrar proceso propio.
2. Abrir intereses y resumen; recordar que es exploración, no test validado.
3. Guardar una prioridad; las demás quedan sin definir.
4. Buscar dos códigos del catálogo 2027, revisar fuente y guardar.
5. Elegir exactamente dos ofertas distintas y comparar; mostrar duración, prioridad, fuente y faltantes.
6. Salir, retomar y comprobar persistencia.
7. Mostrar supresión de la cuenta propia; cancelar o confirmar, nunca borrar cuentas ajenas.

«La comparación no calcula ganador. Los faltantes no son cero. El catálogo viene de la publicación oficial 2027 y se conserva localmente para no depender de internet durante la demo.»

### Bloque 9 · Verificación y RNF (Diego, 90 s)

«La suite tiene 24 pruebas y cobertura de 414/421 líneas (98,34 %) y 89/92 ramas (96,74 %). Cuatro recorridos E2E pasan en Chromium y Firefox. Doce pantallas se revisaron con axe sin violaciones automáticas; eso no sustituye lector de pantalla ni revisión manual.

La carga usó 50 usuarios virtuales durante 600 segundos, 70 % lecturas y 30 % guardados, con 30.000 operaciones. El p95 fue 697,2 ms y no hubo fallos. Es una medición local sobre SQLite; no demuestra latencia escolar ni capacidad institucional. La restauración midió 0,496 s sobre un snapshot consistente; el RPO de 24 horas no está operativo.

Los 21 RNF tienen método, resultado y veredicto. Cumplen en el alcance local R02, R03, R04, S01, S02, S04, U03, C01, C02, M01, M02 y M03. Quedan parciales R01, D02, S05, U01 y P01/P02. No se acreditan D01, S03 y U02. No presentamos un parcial como cumplido.»

### Bloque 10 · Validación con usuarios (Lucas, 50 s)

«El protocolo de validación define cinco tareas, consentimiento, análisis y una regla de decisión de 4/5 para RNF-U02. El CSV solo tiene encabezados: no se ejecutaron sesiones reales. Las encuestas E1 describen necesidades; no son usabilidad. Los tests, bots y evaluaciones de IA no son estudiantes.

Por eso la validación se declara pendiente, no «casi completa». Lo que sí existe es el diseño del estudio y el análisis que rechaza una planilla vacía. Ejecutarlo requiere personas, consentimiento y tiempo real; no se sustituye con datos sintéticos.»

### Bloque 11 · Costos, riesgos y continuidad (Lucas, 60 s)

«La línea base E1 era 400 HH más 100 HH de reserva, con caja máxima de CLP 100.000. No hay registro horario por integrante, así que no calculamos variación ni presentamos el tiempo del agente como HH humana.

La ejecución acreditada no tuvo desembolsos nuevos: no se contrató hosting, dominio, validación ni licencia. Eso no significa costo total cero; usa equipo, energía y accesos existentes. La valorización de E3 usa un rango de ingreso de egresados y 182 horas mensuales: CLP 13.736–16.484 por hora, CLP 5,49–6,59 millones para 400 HH. Es sensibilidad, no cotización.

Los riesgos principales son datos sin vigencia, validación ausente, datos de menores, SQLite bajo concurrencia, dependencia de fuentes y continuidad sin responsable. Cada uno tiene mitigación y residual. La operación permanente no está decidida.»

### Bloque 12 · Ética y decisiones abiertas (Jorge, 60 s)

«El sistema trata datos de estudiantes, potencialmente menores. El diseño minimiza: alias, sin RUT por defecto, aislamiento por propietario, cifrado de respuestas y supresión. Pero no hay TLS público, cifrado integral ni KMS. La demo no debe usarse con datos reales; cualquier piloto exige consentimiento, entorno cerrado y tratamiento de NNA.

Siguen abiertas las decisiones de visibilidad y licencia del repositorio, permiso de la marca UdeC, metadatos de documentos, exposición de un tercero en comentarios docentes y el instrumento autorizado para RF-02. El proyecto decidió no implementar ranking, diagnóstico, chat, pago ni recomendación. También decidió no inventar participantes, firmas, horas ni aprobaciones.»

### Bloque 13 · Conclusiones (Jorge, 60 s)

«El proyecto cumplió los objetivos técnicos de su alcance local: recorrido completo, persistencia, aislamiento por propietario, cifrado de respuestas, catálogo importable y comparación sin ganador. La verificación tiene cifras reproducibles y límites declarados. La recuperación E2 cerró una brecha documental: 79 activos inventariados, 76 coincidencias byte a byte y 51 enlaces locales sin errores.

No cumplió los objetivos que dependen de personas u operación real: validación con estudiantes, instrumento autorizado, TLS, PostgreSQL, segundo operador, licencia y marca. Presentarlos como cumplidos sería falso. La conclusión correcta es: demo académica verificada, validación pendiente.

Qué haríamos distinto: congelar requisitos y resolver RF-02 antes de construir la ficha; separar entornos desde el inicio; ejecutar validación en paralelo al desarrollo; y registrar horas y actas durante el semestre, no reconstruirlas después.»

### Bloque 14 · Cierre (Todos, 20 s)

«Dejamos el recorrido funcionando, la evidencia reproducible y los límites explícitos. Podemos mostrar el flujo y explicar por qué cambió. Gracias; quedamos atentos a las preguntas.»

## 3. Distribución de preguntas

Cada integrante responde al menos una pregunta de otra área. La primera respuesta puede apoyarse en el banco, pero no se lee textual.

| Área | Responsable principal | Apoyo |
| --- | --- | --- |
| Problema, contexto y stakeholders | Jorge | Benjamín |
| Requisitos, RF-02 y trazabilidad | Benjamín | Jorge |
| Alternativas, matriz y trade-offs | Benjamín | Jorge |
| Arquitectura, ciencias y seguridad | Mauro | Diego |
| Verificación, RNF y defectos | Diego | Mauro |
| Validación, costos y riesgos | Lucas | Jorge |
| Ética, licencias y continuidad | Jorge | Lucas |

## 4. Ensayo

1. Ensayar con cronómetro y las cinco voces.
2. Registrar duración por bloque, no solo total.
3. Probar la contingencia B al menos una vez.
4. Anotar preguntas que no se supieron responder y asignar dueño.
5. Completar el [acta](Acta_Ensayo.md) con fecha, participantes, incidencias y acuerdos.

Si el ensayo no se ejecuta, este guion queda como preparación y la defensa como no ensayada.
