<!-- portada -->

# Orienta · Informe final del proyecto (E4)

**Exploración de intereses y comparación de ofertas de educación superior con datos verificables**

| | |
| --- | --- |
| Asignatura | Proyecto Informático · Ingeniería Civil Informática · DIICC · Universidad de Concepción |
| Equipo | Grupo 9 |
| Integrantes y rol principal | Jorge Alejandro Slimming Lagos (jefe de proyecto) · Benjamín Alonso Henríquez Cid (líder técnico) · Diego Alejandro Gutiérrez Mendoza (líder de calidad) · Mauro Sebastián Muñoz González (líder de datos y seguridad) · Lucas Daniel Morales Oyanedel (líder de operación) |
| Versión del informe | 3.0 · 10 de diciembre de 2026 |
| Sistema evaluado | Release `v1.0.1`, commit `6270530` de `main` en `github.com/ba-hc/orienta-proyecto` |
| Estado de la validación de uso | Pendiente por decisión del coordinador (§5.4) |
<!-- /portada -->

<!-- salto -->

# Resumen ejecutivo

**El problema.** Elegir qué estudiar al salir del colegio mezcla intereses personales, costos, distancia y presión familiar. La información existe, pero está repartida entre sitios y documentos que usan años y definiciones distintas. En la encuesta que el equipo aplicó en mayo de 2026 a 156 estudiantes de 3.º y 4.º medio, 82 (52,6 %) se identificaron fuertemente con el miedo a equivocarse al elegir carrera y 43 (27,6 %) con la sensación de decidir «a ciegas». La muestra no representa a todo Chile, pero muestra que el problema existe en el grupo al que apunta el proyecto. A escala nacional, 22,1 % de quienes entraron a la educación superior en 2025 no siguió en el mismo programa al año siguiente; esa cifra tiene muchas causas y no se atribuye a la orientación.

**La solución.** Orienta es una aplicación web en la que el estudiante, con un alias y sin entregar nombre, RUT ni correo:

1. responde un cuestionario de intereses de 30 preguntas publicado por el Departamento del Trabajo de Estados Unidos (O*NET Mini Interest Profiler, en español y sin modificaciones);
2. ve su perfil de intereses en seis dimensiones, con la advertencia de que no es un diagnóstico;
3. declara qué le importa (ubicación, duración, arancel);
4. compara dos carreras de la Universidad de Concepción con el arancel 2026 oficial y la duración publicada, viendo de dónde sale cada dato y qué falta.

Orienta no elige por el estudiante: no ordena carreras ni entrega porcentajes de compatibilidad. Un colegio puede invitar a sus cursos y ver solo cuántos estudiantes avanzan, y solo si al menos diez lo autorizaron; nunca ve respuestas ni nombres.

**Resultados verificados.** Todas las cifras siguientes se midieron sobre la versión entregada y se pueden repetir con los comandos del Anexo F:

| Qué se comprobó | Resultado |
| --- | --- |
| Funcionamiento completo en navegadores | Recorrido del estudiante (de la creación de cuenta a la eliminación) y del colegio sin errores en Chrome, Firefox y Safari (motor WebKit), en pantalla de computador y de teléfono |
| Pruebas automáticas | 183 pruebas sin fallas; cubren el 88 % del código y el 90,7 % de las decisiones lógicas de los módulos críticos |
| Accesibilidad automática | 18 pantallas sin infracciones detectables por herramienta (WCAG 2.1/2.2 AA); falta la revisión con lector de pantalla |
| Velocidad con un curso completo (50 personas a la vez, 10 minutos) | 95 % de las acciones responde en menos de 0,28 s; 0 errores en 30 000 acciones |
| Velocidad con 200 personas a la vez | 95 % bajo 1,64 s, sin errores. **No alcanza** la meta de 1,5 s en el equipo de prueba (dos procesadores compartidos); §4.3 calcula qué servidor la alcanzaría |
| Datos de carreras | 91 de 91 ofertas con arancel 2026 oficial; 89 de 91 con duración oficial (las otras dos no publican una duración única) |
| Recuperación ante fallas | Base de 360 estudiantes restaurada desde respaldo cifrado en 0,19 s, sin que reaparezcan las cuentas eliminadas |

**Valor y costo.** Operar un piloto con un curso cuesta alrededor de USD 56 al mes en infraestructura (unos CLP 58 000). El presupuesto del semestre era de CLP 100 000 en gastos directos y se gastaron CLP 0, porque todo se ejecutó en equipos e integración continua gratuitos. Con el precio en estudio (CLP 450 000 mínimos al año por colegio), harían falta unos cuatro colegios para cubrir infraestructura y soporte, sin contar asesoría legal.

**Estado final.** El software está listo para operar con datos de prueba y su decisión técnica de publicación está aprobada (release `v1.0.1`). Antes de usarlo con estudiantes reales o venderlo faltan cinco cosas que no dependen del código:

- la validación de uso con personas externas, pendiente por decisión del coordinador;
- la revisión legal del aviso de privacidad y de los contratos;
- la respuesta de O*NET sobre la licencia del cuestionario;
- un servidor con cifrado de tráfico y una prueba de penetración;
- la validación del cuestionario en población chilena.

Este informe declara cada una de estas brechas donde corresponde y no presenta como cumplido nada que no se haya medido.

<!-- salto -->
<!-- indice -->
<!-- salto -->

# 1. Introducción

## 1.1 Contexto

Proyecto Informático [2] pide conducir un problema real hasta una solución construida, operativa y defendida ante terceros, y evalúa con el mismo peso el sistema y el proceso de diseño que llevó a él. Este informe es el registro autosuficiente de ese proceso para Orienta: debe permitir que un ingeniero que no participó reconstruya por qué el sistema es como es y asuma su operación.

El trabajo se desarrolló en cinco entregas. La línea base de requisitos se fijó en E1 (8 de octubre de 2026) [4]. La revisión preliminar de diseño fue E2 (26 de octubre), y en ella se eligió la arquitectura [5]. E3 (corte del 16 de noviembre) fue la revisión crítica, con el primer recorrido completo en ejecución. E4 cierra con la versión desplegable `v1.0.1` y el SRS v3.0 [6]. Los antecedentes E1–E3 se conservan sin reescribir en el repositorio (`docs/fuentes`, `docs/antecedentes`, `docs/E3`), y este informe los cita como historia, no como trabajo nuevo.

## 1.2 Escenario de aplicación

El escenario lo definió el equipo en E1 y se mantuvo constante; de él salen los umbrales de los requisitos no funcionales. La Tabla 1 lo resume con el origen de cada cifra.

| Componente | Definición | Fundamento de la cifra |
| --- | --- | --- |
| Dominio y actividad | Orientación vocacional en enseñanza media: explorar intereses, declarar prioridades y comparar ofertas de educación superior antes de postular | Taller de decisión vocacional del currículo de 3.º–4.º medio [7] |
| Organización usuaria | Establecimiento urbano de enseñanza media con 8 cursos de 3.º y 4.º medio, un orientador o una orientadora y un responsable de TI sin administración propia de nube | Supuesto del escenario; no corresponde a un colegio inspeccionado |
| Perfiles | Estudiante (usuario directo), orientación (usuario indirecto), administración del establecimiento (comprador), apoderado (persona afectada), operador de plataforma | §2.3 |
| Volumen de usuarios | 8 × 45 = 360 procesos; 45 + 5 = 50 sesiones simultáneas (un curso en sala con holgura) | 45 es el máximo reglamentario por curso (Decreto 8144, art. 8) [8] |
| Volumen de catálogo | 91 ofertas UdeC Admisión 2027 en 3 campus | Oferta definitiva DEMRE 2027, pp. 294–300 [9] |
| Tasa de operaciones | 1 acción por persona por segundo como cota superior (70 % lecturas, 30 % escrituras) | Supuesto conservador de E2; λ = 50 op/s con un curso |
| Condiciones de uso | Navegador en computador o teléfono (360 a 1440 px de ancho), red escolar o doméstica, sesiones de 45 minutos | Programas Conectividad para la Educación y Aulas Conectadas [10] como marco; sin medición de una red concreta |
| Recursos supuestos | Caja de CLP 100 000 por semestre; sin presupuesto de operación permanente; mantención posterior por definir | Decisión del equipo en E1 (RC-01) |

Table: Tabla 1. Escenario de aplicación y origen de cada cifra.

## 1.3 Objetivos

**Objetivo general.** Construir, verificar y dejar en condiciones de operar un sistema web que permita a un estudiante de 3.º o 4.º medio explorar sus intereses con un instrumento lícito, declarar sus prioridades y comparar dos ofertas de educación superior con datos oficiales, fuente visible y faltantes explícitos, sin que el sistema decida por él y protegiendo sus datos como los de un posible menor de edad.

Los objetivos específicos se formularon a partir del alcance de E1 (§1.2 del SRS v1.8) y se evalúan en §8.1:

- **OE1.** Ofrecer un recorrido completo y recuperable: cuenta por alias, cuestionario, perfil, prioridades, catálogo, guardados, comparación, informe y supresión.
- **OE2.** Usar un instrumento de intereses con licencia verificada, sin modificarlo y sin presentarlo como diagnóstico.
- **OE3.** Cargar el catálogo UdeC 2027 con procedencia por campo, sin convertir un dato faltante en cero.
- **OE4.** Proteger los datos personales con minimización, cifrado, control de acceso y derechos del titular, incluido el régimen de menores.
- **OE5.** Verificar cada requisito no funcional con método reproducible y validar el uso con personas del perfil.
- **OE6.** Dejar el sistema desplegable y operable por terceros: entornos, respaldo, monitoreo, manuales y costos.

## 1.4 Alcance final

**Incluye:**

- Cuenta por alias con consentimiento versionado y tramo de edad.
- Cuestionario O*NET Mini Interest Profiler (Mini-IP) de 30 ítems y perfil RIASEC versionado.
- Sugerencias de ocupaciones solo con correspondencias aprobadas por dos revisores.
- Prioridades, catálogo de 91 ofertas con arancel y duración oficiales, guardados y comparación factual de dos ofertas.
- Informe PDF, exportación de datos propios, supresión y retención.
- Panel para establecimientos: cursos, invitaciones de un uso, cupos y agregados con k ≥ 10.
- Operación: PostgreSQL, imagen Docker, cola durable, respaldos cifrados, monitoreo y runbook.

**Excluye:**

- Datos civiles (nombre, RUT, correo y fecha de nacimiento).
- Diagnóstico psicológico, ranking de carreras o de estudiantes y porcentaje de compatibilidad.
- Chat con IA generativa.
- Pago en línea y postulación oficial.
- Catálogo nacional.
- Aplicación móvil nativa.

Respecto de E1 cambiaron tres elementos del alcance, cada uno con su causa en §3.3:

- El panel institucional pasó de *Won't* a implementado, por el modelo de venta a establecimientos.
- La exportación pasó de *Could* a implementada, por el derecho de acceso y portabilidad.
- El instrumento quedó fijado en el Mini-IP oficial.

## 1.5 Convenciones de evidencia y estructura del documento

Cada afirmación del informe se clasifica en uno de cuatro estados, y ninguna sección mezcla los estados sin decirlo:

| Estado | Significado | Dónde se acredita |
| --- | --- | --- |
| Implementado | El código existe en `main` y tiene una prueba automática | `orienta/`, `tests/` |
| Medido | Hay una ejecución con cifras, entorno, commit y fecha | `evidencia/*.json`, integración continua |
| Validado con personas | Sesiones reales con personas externas, con consentimiento y análisis | §5.4 |
| Pendiente o bloqueado | Depende de una decisión humana, de terceros o de una operación real | `docs/release/gates.md` |

Table: Tabla 2. Estados de la evidencia usados en el informe.

Las rutas entre comillas invertidas son archivos del repositorio en el commit `6270530` y las referencias entre corchetes remiten a la lista de Referencias.

El capítulo 2 caracteriza el problema. El capítulo 3 documenta requisitos, restricciones, alternativas, iteraciones y arquitectura. El 4 desarrolla las ciencias aplicadas y la construcción, y el 5 la verificación y la validación. El 6 trata costos, riesgos y ética; el 7, la operación y la continuidad; el 8, las conclusiones. Los anexos contienen la correspondencia con la definición ABET, la bitácora de decisiones, los instrumentos, los manuales, la gestión del equipo y la declaración de uso de IA.

# 2. El problema y su contexto

## 2.1 Formulación del problema

Un segmento de estudiantes de 3.º y 4.º medio decide qué estudiar con miedo a equivocarse y con información que no logra convertir en una comparación clara entre alternativas concretas. El síntoma observable es la inseguridad y la sensación de decidir sin fundamentos. El equipo no atribuye esa inseguridad a una sola causa. Identificó tres factores que contribuyen y que un sistema puede abordar:

- **Información dispersa e incompatible.** La oferta está en el PDF de DEMRE, los aranceles en un decreto universitario, las duraciones en páginas de admisión y la empleabilidad en otros portales. Cada fuente usa un año distinto (oferta 2027, arancel 2026, empleabilidad por cohorte), y comparar cifras de años o unidades distintos lleva a conclusiones falsas.
- **Criterios personales implícitos.** El estudiante rara vez escribe qué le importa (distancia, duración, costo), así que no puede contrastar dos opciones contra sus propios criterios.
- **Autoconocimiento difuso.** Los intereses se mencionan pero no se exploran con un instrumento estructurado y con sus límites explícitos.

El problema se descompone en cinco componentes que delimitan lo que el software puede apoyar:

1. Evidencia personal: intereses explorados con límites interpretativos.
2. Criterios propios: prioridades declaradas.
3. Información académica con procedencia y vigencia.
4. Comparación de dos ofertas que reconoce los datos faltantes.
5. Continuidad: conservar el estado para revisar la decisión.

No resolver el problema tiene consecuencias personales y económicas. Un cambio de carrera cuesta tiempo y arancel, y la decisión se toma con una presión que el estudiante declara alta. El proyecto no estima cuánto de ese costo evitaría Orienta: no hay evidencia causal para hacerlo.

## 2.2 Evidencia y magnitud

La Tabla 3 reúne la evidencia con su límite de interpretación. La encuesta propia de E1 caracteriza al grupo objetivo. Las fuentes públicas dan la magnitud nacional del fenómeno vecino (la no continuidad en el primer año), pero no prueban la causa.

| ID | Evidencia y cálculo | Fuente | Qué permite y qué no |
| --- | --- | --- | --- |
| EV-01 | 82/156 = 52,6 % de estudiantes marcó 4–5 en «Tengo miedo de equivocarme al elegir carrera» | Encuesta propia, mayo 2026 (Anexo E) | Existe un subgrupo preocupado; no es prevalencia nacional (muestra de conveniencia) |
| EV-02 | 45/156 = 28,8 % marcó 4–5 en «Siento que aún no sé qué carrera quiero estudiar» | Ídem | La indecisión absoluta no es mayoritaria: el problema es comparar, más que elegir desde cero |
| EV-03 | 50/156 = 32,1 % tiene varias carreras en mente sin convencerse; 43/156 = 27,6 % siente que decide a ciegas | Ídem | Justifica guardar y contrastar opciones con fuentes visibles |
| EV-04 | 52/156 = 33,3 % está en desacuerdo con que el colegio le haya entregado herramientas suficientes; 66/156 = 42,3 % no ha hecho un test vocacional | Ídem | Hay espacio para una herramienta complementaria; no demuestra demanda de Orienta |
| EV-05 | 36 apoderados; 28/36 marcó 4–5 en que desearían una herramienta escolar más personalizada | Ídem | Percepción familiar, muestra pequeña |
| EV-06 | Retención de primer año, cohorte 2025: 77,9 %; el complemento (22,1 %) no siguió en el mismo programa | SIES, agosto 2026 [11] | Magnitud nacional de la no continuidad; tiene causas múltiples y no se atribuye a la orientación |
| EV-07 | 91 códigos UdeC en 3 campus para Admisión 2027 | DEMRE [9] | Tamaño exacto del catálogo del piloto |
| EV-08 | El arancel 2026 y la duración están en documentos distintos y con períodos distintos | Decreto U. de C. 2025-158 [12]; admision.udec.cl [13] | Acredita la dispersión de la información (riesgo R01 materializado) |

Table: Tabla 3. Evidencia del problema y límites de interpretación.

## 2.3 Partes interesadas

La Tabla 4 es el mapa de partes interesadas. Distingue usuarios directos, indirectos, personas afectadas y operadores, con su interés, su influencia sobre el éxito del sistema y el límite que el diseño les impone. La Figura 1 (C4 nivel 1) ubica a cada parte respecto del sistema y de los sistemas externos.

| Parte | Tipo | Tareas y contexto de uso | Alfabetización digital | Interés | Influencia | Límite impuesto por el diseño |
| --- | --- | --- | --- | --- | --- | --- |
| Estudiante de 3.º–4.º medio | Usuario directo | Explorar intereses, priorizar, comparar, retomar; en clase de 45 min o en casa, teléfono o PC | Básica a media (formularios y navegador) | Decidir con más claridad sin sentirse evaluado | Alta: si no le sirve, no lo usa | Solo ve su propio proceso; puede ser menor: tramo de edad y supresión propia |
| Orientación del establecimiento | Usuario indirecto | Acompañar a un curso y saber si avanza | Media; no administra infraestructura | Apoyar la conversación vocacional | Alta en la adopción escolar | Ve solo agregados de quienes autorizan, con k ≥ 10; nunca respuestas ni alias |
| Administración del establecimiento | Comprador | Crear cursos, emitir invitaciones, gestionar cupos | Media | Herramienta para su programa de orientación | Alta en el contrato | Mismos límites que orientación; segundo factor obligatorio |
| Apoderado/a | Persona afectada | Conversar costos y opciones; autorizar a menores de 14 | Variable | Que su hijo o hija decida informado | Media | No tiene cuenta; su autorización la registra el establecimiento en la invitación |
| Operador de plataforma | Operador | Desplegar, respaldar, dar de alta y baja establecimientos | Alta | Operar sin incidentes | Alta en la continuidad | No tiene vista de procesos; actúa por comandos auditados |
| Personal de revisión | Operador | Aprobar correspondencias carrera–ocupación | Alta | Sugerencias trazables | Media | Doble revisión independiente; segundo factor |
| Universidad de Concepción, DEMRE, O*NET | Fuentes externas | Publican oferta, aranceles, duración e instrumento | — | Uso correcto de su información | Alta: sus términos condicionan el producto | Atribución, período y fuente visibles; sin modificar el instrumento |

Table: Tabla 4. Mapa de partes interesadas.

![Figura 1. Diagrama de contexto (C4 nivel 1). Elipse: persona; azul oscuro: sistema construido; gris: sistema externo; línea discontinua: relación prevista que aún no opera.](figuras/F01_contexto.png){width=100%}

## 2.4 Estado del arte

La revisión cubrió plataformas públicas chilenas, productos comerciales e instrumentos de intereses. El objetivo no fue mostrar que las alternativas son malas, sino identificar qué cubren y qué necesidad queda sin resolver.

| Solución | Qué ofrece | Qué no resuelve para el escenario | Consecuencia para el diseño |
| --- | --- | --- | --- |
| MiFuturo (Mineduc/SIES) [14] | Buscador de carreras con empleabilidad e ingresos por cohorte | No conserva un proceso personal ni contrasta dos ofertas contra prioridades propias | Orienta no reconstruye sus estadísticas; las enlaza como fuente cuando tienen cohorte declarada |
| Acceso Mineduc / DEMRE [9] | Oferta oficial, vacantes, ponderaciones y reglas | No explora intereses ni compara | Fuente primaria del catálogo, importada con hash SHA-256 |
| EligeCarrera / recursos de orientación [15] | Información y recursos de exploración | No acompaña con estado persistente | Alternativa gratuita considerada en la validación |
| Vocation One (Edumetrics) [16] | Evaluación de intereses e informes para orientación | Licencia, costo e integración no públicos | Base de ALT-3 (integrar o adquirir), §3.5 |
| O*NET Interest Profiler / Mi Próximo Paso [17], [18] | Instrumento RIASEC público, versiones de 180, 60 y 30 ítems, en inglés y español, con informes psicométricos | No tiene baremos ni validación en Chile; adaptarlo exige otra licencia | Se adopta el Mini-IP sin modificaciones (iteración I4) y se declara el límite |

Table: Tabla 5. Estado del arte y consecuencia para el diseño.

El marco teórico del perfil es el modelo hexagonal de intereses vocacionales de Holland [19] (Realista, Investigador, Artístico, Social, Emprendedor, Convencional). El Mini-IP es la versión de 30 ítems, cinco por dimensión, derivada del Short Form de 60 ítems [17], [20]. En la literatura chilena, el estudio del instrumento TIPOV con 568 estudiantes de 14 establecimientos muestra que los instrumentos para adolescentes chilenos requieren evidencia psicométrica local [21]. Por esa razón Orienta presenta el perfil como exploración y no como diagnóstico, y deja la validación chilena como trabajo bloqueado (SCI-03).

La brecha que el proyecto aborda es una hipótesis acotada: reunir en un solo recorrido, personal y recuperable, los intereses explorados, las prioridades declaradas y la comparación transparente de dos ofertas con fuente y período. Las plataformas existentes cubren partes de ese recorrido. Que la integración tenga utilidad para el estudiante es justamente lo que debe probar la validación de uso (§5.4).

## 2.5 Factores del entorno y su efecto en el diseño

La rúbrica pide mostrar cómo cada factor influyó en el diseño. La Tabla 6 vincula cada factor con una decisión concreta y con la sección donde se verifica.

| Factor | Consideración | Decisión de diseño que produjo | Verificación |
| --- | --- | --- | --- |
| Salud pública y bienestar | La decisión vocacional genera angustia declarada (EV-01); un resultado presentado como veredicto puede aumentarla o inducir una elección | Sin ranking ni porcentaje de compatibilidad; aviso de «no es diagnóstico»; empates explícitos en el perfil; la orientación humana se complementa, no se reemplaza | RF-03, RF-17 excluido; `test_prod02` verifica que no existe ranking |
| Seguridad | Los usuarios pueden ser menores; un acceso indebido expone su proceso ante terceros | Cifrado por respuesta, 404 ante recursos ajenos, segundo factor para el personal, límite de intentos, agregados k ≥ 10 | §4.2, §5.3 (RNF-S01 a S05) |
| Sociales | Brechas de conectividad, dispositivos y apoyo familiar; primera generación universitaria | Diseño móvil desde 360 px, sin descargas, sin dependencia de red externa durante el uso, lenguaje en español chileno | RNF-U03, RNF-C01 |
| Culturales | El instrumento es de origen estadounidense; los nombres de ocupaciones y los baremos no son chilenos | Uso sin modificar y sin normas; sugerencias solo con correspondencias revisadas por dos personas; validación local bloqueada y declarada | §4.4, SCI-03 |
| Globales y legales | Tratamiento de datos de menores (Ley 19.628, reforma de la Ley 21.719 con vigencia diferida al 15-10-2027 por la Ley 21.855; Ley 21.430); licencias internacionales (CC BY-ND 4.0) | Minimización, consentimiento por tramo, autorización del representante para menores de 14, DPIA, atribución visible | §6.5 |
| Ambientales | El cómputo consume energía; servicios encendidos sin uso son desperdicio | Monolito de un proceso web y un worker, sin modelos de IA ni entrenamiento; dimensionamiento medido para no sobredimensionar (§4.3) | §4.3 |
| Económicos | Los colegios tienen presupuestos acotados; el equipo no tiene financiamiento de operación | Arquitectura de bajo costo (≈ USD 56 al mes un piloto), cola en la base de datos en vez de un broker, precio por estudiante como hipótesis a validar | §6.2, §6.3 |

Table: Tabla 6. Factores del entorno y decisiones de diseño que produjeron.

# 3. Requisitos, restricciones y diseño

## 3.1 Requisitos funcionales finales

La especificación final es el SRS v3.0 (`docs/E4/SRS_v3_Final.md`), que congela el alcance construido. La Tabla 7 presenta los requisitos funcionales con su prioridad MoSCoW, su criterio de aceptación resumido (formato Dado/Cuando/Entonces en el SRS), su estado en `main` y, cuando corresponde, el cambio respecto de E1 y su causa.

| ID | Requisito | Prioridad | Aceptación resumida | Estado | Cambio respecto de E1 y causa |
| --- | --- | --- | --- | --- | --- |
| RF-01 | Crear y acceder al proceso propio | M | Alias nuevo, tramo ≥ 14 y aviso aceptado ⇒ proceso propio; credencial incorrecta ⇒ sin acceso | Implementado | Se agregó consentimiento y tramo (RF-20) por la DPIA |
| RF-02 | Registrar respuestas versionadas | M | 30 ítems Mini-IP (0–4) cifrados por ítem y versión; parciales reanudables; inválidos no se guardan | Implementado | De ficha propia de 12 ítems a Mini-IP oficial (iteración I4) |
| RF-03 | Mostrar perfil RIASEC con límites | M | Seis puntajes 0–20, empates explícitos y aviso de no diagnóstico; con faltantes no hay perfil | Implementado | Promedios 1–5 de la ficha propia → sumas 0–20 del Mini-IP (I4) |
| RF-04 | Registrar prioridad por dimensión | M | Ubicación, duración, arancel, empleabilidad; vacío = sin definir | Implementado | — |
| RF-05 | Filtrar catálogo UdeC 2027 | M | Por campus, código o nombre | Implementado | — |
| RF-06 | Mostrar ficha y procedencia | M | Fuente, fecha, período y faltantes; ausencia ≠ 0 | Implementado | Arancel 91/91 y duración 89/91 cargados en E4 |
| RF-07a/b | Incorporar y retirar guardados | M | Idempotente; retira solo lo propio | Implementado | E3 separó RF-07 en dos por observación docente C3 |
| RF-08 | Seleccionar par distinto | M | Selección incompleta o repetida se rechaza y conserva el par anterior | Implementado | — |
| RF-09/10 | Comparación factual y faltantes | M | Diferencias solo homologables (unidad, período, ciclo); sin ganador | Implementado | — |
| RF-11 | Recuperar estado propio | M | Salir y volver; ID ajeno ⇒ 404 | Implementado | — |
| RF-12a/b | Editar prioridad y recalcular | S | Un nivel por dimensión; el perfil se recalcula en la misma transacción al editar respuestas | Implementado | E3 separó RF-12; E4 corrigió el recálculo (defecto D-02) |
| RF-13 | Mostrar avance | S | Respuestas, prioridades, guardados, comparación e informe | Implementado | — |
| RF-14 | Exportar resumen propio | S | PDF versionado y JSON con todos los datos propios | Implementado | Could → Should: derecho de acceso y portabilidad (Ley 21.719) |
| RF-15 | Panel institucional | S | Agregados de quienes autorizan, k ≥ 10; sin respuestas, alias ni ranking | Implementado | Won't → Should: modelo de venta a establecimientos (BIZ-02) |
| RF-16 | Chat con IA | W | — | Excluido | — |
| RF-17 | Ranking global | W | — | Excluido (verificado) | — |
| RF-18 | Importar catálogo controlado | M | En seco por defecto, atómico, idempotente | Implementado | Nuevo en E3 (observación C3) |
| RF-19 | Suprimir cuenta y proceso | M | Confirmación literal; la lápida se reaplica tras restaurar | Implementado | Nuevo en E3; lápidas en E4 |
| RF-20 | Consentimiento y tramo de edad | M | Aviso versionado; menor de 14 solo con invitación que registra autorización del representante | Implementado | Nuevo en E4 (DPIA, régimen de NNA) |
| RF-21 | Sugerencias de ocupaciones | S | Desde el perfil propio; solo correspondencias con doble revisión; perfil plano o incompleto sin afinidad | Implementado, sin datos O*NET cargados | Nuevo en E4 (iteración I6) |
| RF-22 | Cursos, invitaciones y cupos | S | Invitación de un uso con caducidad; cupo agotado ⇒ rechazo sin consumirla | Implementado | Nuevo en E4 (PROD-02) |
| RF-23 | Segundo factor del personal | M | TOTP obligatorio para personal y roles institucionales | Implementado | Nuevo en E4 (ASVS V6) |
| RF-24 | Retención | S | Supresión de cuentas inactivas tras el plazo configurado | Implementado (plazo provisional) | Nuevo en E4 |
| RF-25 | Respaldo y restauración | S | Cifrado y verificado; la restauración reaplica supresiones | Implementado | Nuevo en E4 (RNF-D02) |
| RF-26 | Enriquecimiento con rollback | S | Lote atómico, revertible al estado exacto anterior | Implementado | Nuevo en E4 (DATA-01) |
| RF-27 | Doble revisión de correspondencias | S | Dos revisores distintos del autor; un rechazo bloquea | Implementado | Nuevo en E4 (DATA-02) |

Table: Tabla 7. Requisitos funcionales finales.

El MVP comprometido en E1 (RF-01 a RF-11) está completo. De los 27 requisitos, 25 están implementados con prueba y 2 (RF-16 y RF-17) están excluidos por diseño, con una prueba que verifica que el ranking no existe.

## 3.2 Requisitos no funcionales finales

Los 21 requisitos no funcionales de E1 se mantienen. Sus umbrales se derivaron del escenario en E3, a partir de la observación docente C4. Los resultados medidos y el veredicto de cada uno están en §5.3.

| Categoría | ID | Umbral | Origen del umbral |
| --- | --- | --- | --- |
| Rendimiento y capacidad | R01 | LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 (p75) | Core Web Vitals [45] |
| | R02 | p95 ≤ 1000 ms con 50 sesiones durante 10 min | Presupuesto de 1 s por acción repetida en una clase de 45 + 5 |
| | R03 | 360 procesos y catálogo 2027 completo | 8 × 45 (escenario) y 91 ofertas (DEMRE) |
| | R04 | Fallas ≤ 1 % con 50 sesiones | Una falla cada 100 acciones como máximo tolerable en clase |
| Disponibilidad y continuidad | D01 | ≥ 99 % en la ventana del piloto (SLO comercial 99,5 % mensual) | Ventana publicada; 3,6 h de presupuesto de error en 30 días |
| | D02 | RPO ≤ 24 h; RTO ≤ 4 h | Recuperar dentro de la misma jornada escolar |
| Seguridad y privacidad | S01 | Autenticación en el 100 % de las rutas privadas | Aislamiento del proceso de un posible menor |
| | S02 | 0 accesos cruzados (entre cuentas y entre establecimientos) | Ídem |
| | S03 | TLS en el 100 % del tráfico y repositorios cifrados antes de datos reales | Ley 19.628/21.719; catálogo del curso |
| | S04 | 0 secretos versionados o en logs | Minimización |
| | S05 | Finalidad, acceso, retención y supresión operativos | Derechos del titular |
| Usabilidad y accesibilidad | U01 | WCAG 2.1 AA aplicables (2.2 analizado) | Catálogo de restricciones del curso; WCAG [36] |
| | U02 | ≥ 80 % de participantes compara sin ayuda (4/5) | Catálogo de restricciones del curso |
| | U03 | Español chileno; recorrido completo de 360 a 1440 px | Dispositivos heterogéneos |
| Compatibilidad e interoperabilidad | C01 | Recorrido completo en ≥ 2 familias de navegadores | Evitar dependencia de un navegador escolar |
| | C02 | URL, fecha, unidad y período en el 100 % de los datos externos | Comparación homologable |
| Mantenibilidad | M01 | 100 % de reglas críticas con prueba; ≥ 80 % de ramas críticas (meta E4: ≥ 90 %) | Riesgo concentrado en 7 módulos |
| | M02 | Integración con análisis, formato y pruebas obligatorios | Cinco personas integrando |
| | M03 | Errores con fecha, tipo y correlación, sin datos personales | Depurar sin exponer |
| Portabilidad | P01 | Instalación reproducible por un segundo integrante | Continuidad |
| | P02 | Despliegue ≤ 30 min y rollback probado | Bloque de preparación antes de una clase |

Table: Tabla 8. Requisitos no funcionales y origen de sus umbrales (el prefijo RNF- se omite).

## 3.3 Evolución de la especificación

La especificación tuvo tres versiones. Cada cambio de la Tabla 9 tiene un disparador documentado, de modo que la evolución se puede reconstruir desde el control de cambios del SRS y el historial del repositorio.

| Versión y fecha | Cambio | Disparador |
| --- | --- | --- |
| 1.8 · 08-10-2026 (E1) | Línea base: 17 RF, 21 RNF, 7 restricciones, MVP RF-01 a RF-11 | Formulación del problema y encuesta de mayo |
| 2.0 · 16-11-2026 (E3) | RF-07 y RF-12 se dividen en acciones atómicas; se agregan RF-18 (importación) y RF-19 (supresión) | Observación docente C3 sobre el escrito |
| 2.0 | Umbrales de R04, D01, M01 y P02 derivados del escenario | Observación docente C4 |
| 2.0 | «5 guardados» y «ventana 22 × 12» pasan de hechos a supuestos de dimensionamiento | Observación docente C2 |
| 2.0 | Costos: tarifa uniforme con fuente pública en lugar de tarifas por rol sin fuente | Observación docente C7 |
| 3.0 · 10-12-2026 (E4) | RF-02/03 pasan al Mini-IP oficial de 30 ítems | Riesgo R14 y licencia del instrumento (I4) |
| 3.0 | RF-14 Could → Should; RF-15 Won't → Should | Derecho de portabilidad; modelo de venta B2B |
| 3.0 | Se agregan RF-20 a RF-27 | DPIA (ENG-02), operación (ENG-03), panel (PROD-02), datos (DATA-01/02) |
| 3.0 | Los RNF se miden sobre PostgreSQL; las mediciones SQLite de E3 no se reutilizan | Cambio de base de datos (I5) |
| Informe 3.0 (este documento) | Se fija la numeración de restricciones de E1 como canónica y se agregan RC-08 y RC-09 (Tabla 10) | E3 había renumerado RC-05 a RC-07 y el SRS v3.0 citaba «RC-05 (instrumento)» por error |

Table: Tabla 9. Evolución de la especificación y sus disparadores.

## 3.4 Registro final de restricciones

El enunciado exige al menos seis restricciones, entre ellas costo, calendario y consideraciones legales. La Tabla 10 es el registro final: para cada restricción da su métrica, el valor medido al cierre y la alternativa que descartó.

| ID | Restricción | Métrica de verificación | Estado al cierre | Alternativa descartada por esta restricción |
| --- | --- | --- | --- | --- |
| RC-01 | **Costo:** gasto directo ≤ CLP 100 000 en el semestre; costo de operación explícito antes de contratar | Suma ejecutada ≤ 100 000; cotización con fuente | Cumple: CLP 0 ejecutado; operación cotizada en ≈ USD 56/mes (§6.2) | Producto vocacional con licencia de pago (ALT-3); broker de mensajería administrado |
| RC-02 | **Calendario:** MVP en S13, E3 en S14, E4 en S17 y E5 en S17–18 | Must cerrados y demo en E5 | MVP completo; E3 con una semana de atraso (corte S15); validación de uso no ejecutada en el plazo | Microservicios y recomendador con aprendizaje automático antes del MVP |
| RC-03 | **Legal:** datos mínimos, consentimiento aplicable, licencias de instrumentos y datos | DPIA, inventario, matriz de licencias y controles antes de datos reales | Controles implementados y probados; revisión profesional pendiente (gate G3) | Recolectar RUT o fecha de nacimiento; adaptar el instrumento sin licencia de desarrollador; mostrar respuestas a la institución |
| RC-04 | **Usabilidad:** completar la comparación sin entrenamiento | ≥ 80 % de participantes (4/5) en T4 sin ayuda | Pendiente: estudio diseñado, no ejecutado en esta entrega | Flujos que exigen mediación del orientador |
| RC-05 | **Accesibilidad y estándares:** WCAG 2.1 AA como piso; C4 para arquitectura | 0 violaciones automáticas; revisión manual | 0 violaciones en 18 pantallas; revisión manual pendiente | Interfaz controlada solo por color, arrastre o ratón |
| RC-06 | **Mantenibilidad:** módulos comprensibles por otro integrante | 100 % de reglas críticas con prueba; ≥ 90 % de ramas críticas; CI obligatoria | 90,7 % de ramas críticas; CI obligatoria en `main` | Microservicios sin capacidad de operación del equipo (ALT-2) |
| RC-07 | **Interoperabilidad:** preservar referencia y ciclo de los datos externos | 100 % de datos publicados con fuente, unidad y período | Cumple en 180 datos (91 aranceles y 89 duraciones) | Extracción automática opaca sin control de vigencia; mezclar arancel 2026 con etiqueta 2027 |
| RC-08 | **Sustentabilidad:** continuidad acotada a recursos supuestos (agregada en E3) | Rol de mantención identificado; costo de operación dentro del presupuesto supuesto | Plan de continuidad con responsable propuesto (§7.5); costo acotado | Servicio permanente dependiente de cómputo pagado sin responsable |
| RC-09 | **Seguridad:** proporcional a datos de posibles menores (agregada en E4) | Cifrado en tránsito y reposo, control por rol, auditoría sin identidad | Cifrado de respuestas y respaldos, roles probados, TLS forzado en producción; sin KMS | Base o esquema por establecimiento sin capacidad de operarlos; claves en el repositorio |

Table: Tabla 10. Registro final de restricciones.

## 3.5 Espacio de soluciones

En E2 se describieron tres alternativas sustantivamente distintas al mismo nivel de detalle: difieren en arquitectura, tecnología y modelo de operación, y una de ellas es integrar o adquirir en vez de construir. Las tres cubren el mismo alcance funcional.

| Dimensión | ALT-1 · Monolito integrado | ALT-2 · Cliente y API separados | ALT-3 · Integrar un proveedor |
| --- | --- | --- | --- |
| Arquitectura | Monolito modular: interfaz HTML del servidor y dominio en una aplicación | Interfaz SPA separada de una API de dominio con contrato OpenAPI | Capa propia de proceso, catálogo y comparación; evaluación de intereses delegada a un tercero |
| Tecnología | Django + PostgreSQL + HTML/CSS | React + FastAPI + PostgreSQL | Django + PostgreSQL + servicio comercial (Vocation One de referencia) |
| Operación | Una aplicación y una base | Dos artefactos y una base; versiones coordinadas | Aplicación, base y disponibilidad del proveedor |
| Límite de los datos | Todo en infraestructura controlada | Igual, con sesión, CORS y contrato que diseñar | El tercero recibe lo que el contrato permita; requiere acuerdo de tratamiento |
| Esfuerzo central (rango) | 400 HH (400) | 460 HH (440–480) | 400 HH (360–440) más integración incierta |
| Caja estimada | ≤ CLP 100 000 | CLP 100 000–130 000 | CLP 100 000 + licencia L no cotizada |
| Incertidumbre dominante | Liberación conjunta; cierre del instrumento | Integración extremo a extremo y consumo de holgura | Licencia, interfaz, transferencia de datos y control contractual |

Table: Tabla 11. Alternativas de solución descritas al mismo nivel.

## 3.6 Matriz de decisión y análisis de sensibilidad

**Criterios y pesos.** Cada criterio de la matriz se deriva de un requisito o de una restricción. Su peso refleja cuánto compromete al MVP fallar en ese criterio. Los pesos se justifican así:

- **Cobertura del recorrido (COV), 25 %:** es la razón de ser del MVP; sin recorrido no hay producto.
- **Calendario y constructibilidad (CAL), 20 %:** cinco personas en un semestre necesitan holgura para verificar.
- **Costo (CST) y Privacidad (PRI), 15 % cada uno:** el primero es un techo duro de caja; el segundo protege el historial de posibles menores.
- **Explicabilidad (EXP) y Operación inicial (OPS), 10 % cada uno:** condicionan la confianza y el traspaso, pero se pueden mejorar tras el MVP.
- **Evolución independiente (EVO), 5 %:** es un beneficio futuro real, menos urgente que entregar el piloto.

La escala va de 1 a 5:

- 1: incumple o no es verificable.
- 3: viable con costo o incertidumbre.
- 4: adecuado con evidencia o con una estimación explícita.
- 5: ventaja estructural fuerte.

| Criterio (origen) | Peso | ALT-1 | ALT-2 | ALT-3 | Fundamento de las notas que difieren |
| --- | ---: | ---: | ---: | ---: | --- |
| COV · Cobertura del recorrido Must (RF-01…11) | 25 % | 4 | 4 | 2 | ALT-3 no acredita cobertura ni exportación del proveedor |
| CAL · Calendario y constructibilidad (RC-02, RC-06) | 20 % | 4 | 3 | 2 | ALT-2 consume 60 HH de las 100 de holgura; ALT-3 depende de plazos de terceros |
| CST · Costo y control de caja (RC-01) | 15 % | 4 | 3 | 1 | ALT-2 puede exceder el techo; ALT-3 tiene licencia sin cotizar (no verificable) |
| PRI · Privacidad y control de datos (RC-03, RNF-S) | 15 % | 4 | 4 | 2 | En ALT-3, tratamiento, región y contrato del tercero sin verificar |
| EXP · Explicabilidad y procedencia (RF-06/09/10) | 10 % | 4 | 4 | 3 | Las razones de un resultado del proveedor dependen de su acceso |
| OPS · Operación inicial (RNF-P01/P02, D02) | 10 % | 4 | 3 | 4 | ALT-2 coordina dos artefactos; ALT-3 delega la mantención del test |
| EVO · Evolución independiente (RNF-M) | 5 % | 3 | 5 | 3 | ALT-2 libera cliente y API por separado |
| **Puntaje ponderado** | 100 % | **3,95** | **3,60** | **2,20** | S(a) = Σ (pesoᵢ × notaᵢₐ) |

Table: Tabla 12. Matriz de decisión ponderada (E2), vigente al cierre.

**Análisis de sensibilidad.** Se ejecutaron cuatro análisis, reproducibles con `herramientas/sensibilidad_matriz.py` y `herramientas/figuras_informe.py` (evidencia en `evidencia/sensibilidad_matriz.json` y `evidencia/sensibilidad_puntajes.json`):

1. **Un peso a la vez, ±10 puntos** (renormalizando el resto): ALT-1 gana en las 14 variaciones.
2. **Umbral de cambio:** al barrer cada peso en todo su rango 0–100 %, solo EVO cambia el ganador. Si solo varía EVO con peso w y los otros seis se reescalan desde su suma de 0,95, la diferencia es S₁ − S₂ = 0,4737 (1 − w) − 2w, que se anula en **w = 19,15 %** (Figura 2a). Es decir, ALT-2 ganaría si el equipo valorara la evolución independiente casi cuatro veces más que hoy.
3. **Monte Carlo sobre pesos:** en 10 000 corridas, cada peso se perturba de forma independiente con un factor uniforme entre 0,5 y 1,5 (semilla 20261210). ALT-1 gana las 10 000, con un margen mínimo de 0,13 puntos.
4. **Monte Carlo sobre notas** (nuevo en este informe): en 10 000 corridas, cada una de las 21 notas cambia en −1, 0 o +1 con igual probabilidad, acotada a 1–5 (semilla 20261211). ALT-1 gana el **78,2 %** de las corridas, ALT-2 el 21,8 % y ALT-3 nunca. El margen medio es de 0,37 puntos (percentil 5: −0,45).

![Figura 2. Sensibilidad de la decisión. a) Puntaje de cada alternativa al variar solo el peso de «Evolución independiente»; el empate con ALT-2 ocurre en 19,15 %. b) Margen de ALT-1 sobre la siguiente alternativa en 10 000 corridas con pesos inciertos (±50 %) y con notas inciertas (±1).](figuras/F07_sensibilidad.png){width=100%}

**Lectura de ingeniería.** La decisión es robusta frente a la incertidumbre de los **pesos**, pero no frente a la de las **notas**. Una revisión simultánea de dos juicios basta para invertirla: si CAL baja de 4 a 3 en ALT-1 y sube de 3 a 4 en ALT-2, queda 3,75 contra 3,80. Por eso la nota de calendario de ALT-1 se contrastó con evidencia en E3 y E4: el MVP se completó con 100 HH de holgura planificada sin agregar artefactos de despliegue, lo que sostiene el 4 de ALT-1. El 21,8 % de corridas favorables a ALT-2 corresponde, sobre todo, a escenarios donde mejoran sus notas de calendario y operación. Ese escenario se volvería real si apareciera un segundo cliente (por ejemplo, una aplicación móvil) que consumiera la API.

**Descarte de cada alternativa.** ALT-2 se descarta porque su ventaja (liberar cliente y API por separado) no compensa 60 HH adicionales ni un segundo artefacto que operar en el semestre. Se reabriría si aparece un segundo cliente. ALT-3 se descarta por factibilidad no demostrada de costo, transferencia de datos y exportación, no por inferioridad técnica. Con información contractual favorable sus notas podrían subir a [4,4,4,4,4,4,3] y empatar en 3,95, pero eso exige evidencia externa que no existe.

## 3.7 Iteraciones del diseño

Una iteración es un cambio de diseño motivado por evidencia, no un avance de construcción. El proyecto registra siete; las cinco primeras se detallan con los cuatro elementos que exige el enunciado:

1. el disparador;
2. las alternativas del momento;
3. la decisión y su criterio;
4. el efecto verificado.

La Tabla 13 resume las siete y el Anexo C las ubica en la bitácora fechada.

**I1 · Del almacenamiento en un bloque JSON al modelo relacional integrado (E3, noviembre).**

1. *Disparador:* la prueba de concepto de E2 guardaba guardados y comparación en un único JSON cifrado por proceso. La observación docente C3 pidió requisitos propios de importación y supresión, y con ese esquema no se podía verificar ninguno de los dos ni impedir duplicados.
2. *Alternativas:* conservar el JSON y validar en la aplicación; modelo relacional normalizado; separar en microservicios.
3. *Decisión:* modelo relacional en Django con claves, UNIQUE, CHECK y transacciones (§4.1). Los microservicios se descartaron por RC-06.
4. *Efecto verificado:* un lote repetido no duplica ofertas, un lote con un duplicado se rechaza completo, la autocomparación falla en la base y la supresión elimina las dependencias del titular sin tocar el catálogo (`test_CI1_database_blocks_duplicates_and_self_comparison`, `test_RF18_catalogue_atomic_rejection_and_repeatable_import`, `test_RF19_own_confirmed_deletion_cascades`).

**I2 · Procedencia por campo y faltantes seguros (E3 → E4).**

1. *Disparador:* riesgo R01 materializado. Las páginas públicas mezclan oferta 2027, arancel 2026 e indicadores sin cohorte, y algunas devolvían 403 a la descarga automática.
2. *Alternativas:* rellenar con estimaciones; etiquetar todo como 2027; publicar solo campos con fuente y período verificables y marcar los faltantes.
3. *Decisión:* cada dato (`Datum`) lleva fuente, unidad y período; un faltante se muestra como «sin dato» y la comparación resta solo valores homologables.
4. *Efecto verificado:* en E3 había 3 duraciones y 0 aranceles. En E4 hay 91/91 aranceles del Decreto U. de C. 2025-158 y 89/91 duraciones de las fichas oficiales, cargados por lotes revertibles (RF-26). Las pruebas `test_data01` verifican la ejecución en seco, la idempotencia, el rechazo total y el rollback exacto. El costo asumido es T2 (§3.8).

**I3 · Formularios y CSRF con política *same-origin* (E3).**

1. *Disparador:* la suite del servidor pasaba, pero la prueba de extremo a extremo en Chromium recibía 403 al crear la cuenta. El POST llegaba con `Origin: null` por la política `Referrer-Policy: no-referrer`.
2. *Alternativas:* desactivar la verificación CSRF o aceptar el origen nulo; conservar la verificación y cambiar la política a `same-origin`.
3. *Decisión:* `same-origin`, sin tocar el middleware CSRF.
4. *Efecto verificado:* el alta pasó de 403 a 302 y el recorrido completo pasó en dos navegadores; una prueba negativa confirma 403 sin token.

**I4 · De la ficha propia de 12 ítems al Mini-IP oficial (E4).**

1. *Disparador:* riesgo R14 (presentar una ficha propia como medición de intereses) y la condición de E1 de usar un instrumento «jurídicamente utilizable». La ficha de 12 ítems no tenía evidencia psicométrica.
2. *Alternativas:* mantener la ficha propia; usar el Short Form de 60 ítems; usar el Mini-IP de 30 ítems; adquirir un instrumento comercial.
3. *Decisión:* Mini-IP en español, sin modificaciones, bajo CC BY-ND 4.0, con atribución visible y versión registrada (`ONET-MINI-IP-ES-V1`). El Short Form de 60 ítems tiene la misma licencia pero duplica el tiempo de respuesta; el Mini-IP fue diseñado para sesiones breves en dispositivos móviles [17], lo que calza con una clase de 45 minutos y con el uso en teléfono. El instrumento comercial se descartó por licencia y costo no públicos.
4. *Efecto verificado:* puntuación con fixtures exactos (`test_riasec_scoring`), un único hash SHA-256 del instrumento en código y documentos (`a7c1f6a7…`), atribución en la pantalla y en el PDF (`test_prod03`) y recorrido E2E con los 30 ítems. Queda un residuo: falta validación chilena y O*NET debe confirmar si calcular y sugerir constituye una «extensión» (consulta enviada el 10-12-2026).

**I5 · De SQLite a PostgreSQL, con la CI sobre la base de producción (E4).**

1. *Disparador:* el riesgo R04 (un solo escritor en SQLite), la necesidad de `SELECT … FOR UPDATE SKIP LOCKED` para una cola durable y la venta a varios establecimientos.
2. *Alternativas:* mantener SQLite con respaldos; PostgreSQL con configuración por entorno; un archivo de configuración por entorno (ADR-001).
3. *Decisión:* PostgreSQL 17 vía `DATABASE_URL`, con SQLite solo en desarrollo. Producción no arranca sin PostgreSQL ni secretos. La CI obligatoria corre la suite, el rollback de esquema y `check --deploy` sobre PostgreSQL.
4. *Efecto verificado:* la CI sobre PostgreSQL detectó dos defectos que SQLite ocultaba: un período de arancel que excedía `varchar(35)` y un `FOR UPDATE` sobre un *outer join* (Tabla 27). Con 50 sesiones, el p95 medido es de 281,6 ms en PostgreSQL. En E3 se habían medido 697,2 ms en SQLite con la misma herramienta y otro equipo, así que la mejora es indicativa y no estrictamente comparable.

| ID | Etapa | Disparador (evidencia) | Decisión | Efecto verificado |
| --- | --- | --- | --- | --- |
| I1 | E3 | Observación docente C3; esquema JSON no verificable | Modelo relacional con restricciones | 3 pruebas de integridad y supresión |
| I2 | E3–E4 | Riesgo R01 materializado (períodos mezclados, 403) | Procedencia por dato; faltante ≠ 0 | Aranceles 91/91 y duraciones 89/91; rollback probado |
| I3 | E3 | E2E 403 en Chromium | `Referrer-Policy: same-origin` | 403 → 302; E2E y prueba negativa |
| I4 | E4 | Riesgo R14; instrumento sin evidencia | Mini-IP oficial sin modificar | Puntuación exacta; hash único; atribución |
| I5 | E4 | Riesgo R04; cola durable; multi-establecimiento | PostgreSQL y CI sobre PostgreSQL | 2 defectos detectados; p95 281,6 ms |
| I6 | E4 | Entrada manual de puntajes admitía perfiles de otros instrumentos; perfil desactualizado al editar (D-02) | Sugerencias solo desde el perfil persistido; recálculo transaccional (ADR-003) | Mismo perfil ⇒ mismo orden (`test_prod03`, `test_data02`); regresión RF-12b |
| I7 | E4 | Carga de 200 sesiones no cumplió 1,5 s; demanda de CPU medida (§4.3) | Instancia web de 1 vCPU en vez de 0,5 para el piloto; 3 instancias para 200 sesiones | Cota de rendimiento predicha (202 op/s) contrastada con la saturación medida (168–172 op/s) |

Table: Tabla 13. Resumen de iteraciones del diseño.

## 3.8 Intercambios asumidos

Cada intercambio está formulado en la forma exigida y ligado a una restricción concreta.

| ID | Intercambio | Costo aceptado y por qué es aceptable |
| --- | --- | --- |
| T1 | Se sacrificó **la liberación independiente de interfaz y API** para obtener **un solo artefacto que construir, probar y desplegar**, en razón de **RC-02 (calendario) y RC-06 (mantenibilidad por cinco personas)** | Si aparece un segundo cliente habrá que extraer una API; la separación interna en módulos (Figura 4) acota ese costo |
| T2 | Se sacrificó **la completitud numérica del catálogo** para obtener **comparaciones homologables y verificables**, en razón de **RC-07 (interoperabilidad)** | Dos ofertas quedan sin duración y no se muestra empleabilidad sin cohorte; es preferible a una comparación falsa |
| T3 | Se sacrificó **el rendimiento máximo de un broker de mensajería** para obtener **una cola sin infraestructura adicional y respaldada con los datos**, en razón de **RC-01 (costo) y RC-06** | El volumen esperado (decenas de trabajos al día) cabe con holgura; la interfaz `enqueue`/`handler` permite migrar sin tocar los handlers |
| T4 | Se sacrificó **la visibilidad del avance en cursos con menos de 10 estudiantes que autorizan** para obtener **que ningún estudiante sea identificable ante su colegio**, en razón de **RC-03 (régimen de NNA)** | El panel lo explica en pantalla; es la condición para vender a colegios sin exponer a menores |
| T5 | Se sacrificó **un porcentaje de compatibilidad atractivo** para obtener **agencia del estudiante y no afirmar validez donde no la hay**, en razón de **RC-03 y las reglas RB-01/RB-09** | El producto parece menos «mágico»; la validación de uso dirá si la comparación sin ganador se entiende |
| T6 | Se sacrificó **adaptar los ítems al contexto chileno** para obtener **uso lícito sin licencia de desarrollador**, en razón de **RC-03 (licencia CC BY-ND 4.0)** | Algunos ítems pueden sonar ajenos; la adaptación exige licencia y validación (SCI-03) |
| T7 | Se sacrificó **el autorregistro de menores de 14 años** para obtener **una base de licitud verificable (autorización del representante)**, en razón de **RC-03 (Leyes 19.628/21.719 y 21.430)** | Un menor de 14 solo entra por invitación de su establecimiento |
| T8 | Se sacrificó **el costo mínimo de infraestructura (instancia de USD 7)** para obtener **holgura de CPU (ρ ≤ 0,6) con un curso conectado**, en razón de **RNF-R02 dentro de RC-01** | Unos USD 18 más al mes, dentro del presupuesto supuesto (§4.3, §6.2) |

Table: Tabla 14. Intercambios asumidos.

## 3.9 Arquitectura final

**Estilo y justificación.** Orienta es un monolito modular Django con dos procesos sobre la misma imagen: `web` (Gunicorn) y `worker` (cola durable). Usa PostgreSQL 17 como única fuente de verdad. La selección tecnológica se liga a los requisitos críticos así:

- **Django** aporta autenticación con PBKDF2, CSRF, ORM sin SQL dinámico y migraciones reversibles, que cubren RNF-S01/S02/M01 sin código propio de seguridad básica.
- **PostgreSQL** aporta concurrencia real, `SKIP LOCKED` para la cola y servicios gestionados con cifrado en reposo (RNF-S03, D02).
- **Un solo artefacto** cumple RC-06 y RNF-P02.
- **La interfaz HTML del servidor** no requiere JavaScript para el recorrido. Eso simplifica la accesibilidad (RNF-U01) y la política CSP sin código en línea.

La Figura 3 (C4 nivel 2 [37]) muestra los contenedores y la Figura 4 (C4 nivel 3) los componentes de la aplicación y sus responsabilidades. La Figura 5 presenta el modelo de datos en dos partes, la Figura 6 el despliegue de referencia y la Figura 7 la secuencia del flujo crítico. Las decisiones que dieron forma a esta arquitectura están registradas como ADR [38], del ADR-001 al ADR-004 (`docs/adr/`), y se resumen en el Anexo C.

![Figura 3. C4 nivel 2: contenedores. Rectángulo azul oscuro: contenedor desplegable de Orienta; rectángulo claro: almacenamiento o servicio de apoyo; elipse: persona. Las flechas indican dependencia y protocolo.](../modelos/E4_C4_Contenedores.png){width=100%}

![Figura 4. C4 nivel 3: componentes de la aplicación Django agrupados en capa HTTP, dominio y datos/operación. Cada caja es un módulo de `orienta/` con su responsabilidad; todos persisten a través de `models.py`.](../modelos/E4_C4_Componentes.png){width=100%}

| Componente | Responsabilidad | Requisitos que realiza |
| --- | --- | --- |
| `views.py` | Recorrido del estudiante, privacidad, MFA, sugerencias | RF-01 a RF-14, RF-19 a RF-21, RF-23 |
| `views_institution.py` | Panel, cursos, invitaciones y reportes firmados | RF-15, RF-22 |
| `middleware.py` | CSP, COOP/CORP, `Permissions-Policy`, correlación de errores | RNF-S04, RNF-M03 |
| `domain.py` | Cifrado de respuestas con rotación de clave; comparación factual | RF-02, RF-09/10, RNF-S03 |
| `riasec.py` | Ítems Mini-IP, puntuación versionada, afinidad de Pearson | RF-02, RF-03, RF-21 |
| `security.py` | Límite de intentos HMAC, TOTP, lápidas, enlaces firmados, filtro de PII en logs | RF-19, RF-23, RNF-S01/S04 |
| `institutions.py` | Invitaciones, cupos, agregados con supresión, baja | RF-15, RF-22 |
| `occupations.py` | Correspondencias carrera–ocupación y doble revisión | RF-21, RF-27 |
| `catalogue.py`, `enrichment.py` | Importación atómica y lotes revertibles | RF-18, RF-26, RNF-C02 |
| `jobs.py`, `operations.py`, `backups.py` | Cola durable, sondas, métricas, respaldo y restauración | RF-25, RNF-D02, RNF-M03 |
| `report_pdf.py` | Informe PDF versionado con atribución | RF-14 |

Table: Tabla 15. Componentes, responsabilidades y requisitos que realizan.

![Figura 5a. Modelo de datos (parte a): proceso del estudiante y establecimientos. Notación pata de gallo: el extremo con tres puntas es «muchos», la barra es «uno»; trazo grueso, relación 1:1.](figuras/F04a_modelo_datos_proceso.png){width=100%}

![Figura 5b. Modelo de datos (parte b): catálogo público y ocupaciones. Las cajas grises remiten a entidades de la otra parte. Las entidades de operación (Job, WorkerHeartbeat, BackupRecord, ThrottleBucket, DeletionTombstone, AuditEvent) no tienen relaciones y se describen en la Tabla 16.](figuras/F04b_modelo_datos_catalogo.png){width=100%}

![Figura 6. Despliegue de referencia. La imagen versionada por la CI se ejecuta como contenedores `web` y `worker` en un host o PaaS (región por definir, BIZ-01). La base es PostgreSQL 17 gestionada, el estado (lápidas y respaldos) vive en un volumen y los respaldos se copian fuera del proveedor.](../modelos/E4_Despliegue.png){width=100%}

![Figura 7. Diagrama de secuencia UML del flujo crítico: alta, cuestionario con cifrado y recálculo del perfil en una sola transacción, y comparación factual. Los marcos rojos son transacciones atómicas; las flechas discontinuas, respuestas.](figuras/F06_secuencia.png){width=100%}

# 4. Ciencias aplicadas y construcción

E1 comprometió dos aplicaciones de matemática y ciencias de la ingeniería:

- **CI-1:** modelo formal de datos y normalización.
- **CI-2:** criptografía aplicada.

E4 agrega una tercera, **CI-3:** dimensionamiento de capacidad con leyes operacionales de teoría de colas, contrastado con mediciones. Las tres se desarrollan con formulación, supuestos, procedimiento, resultados, efecto verificado y límites. La §4.4 resume dos aplicaciones complementarias más breves.

## 4.1 CI-1 · Modelo formal de datos y normalización

**Formulación.** Sea la relación universal U(código, ciclo, carrera, campus, URL, fecha, hash, dimensión, valor, unidad, período, proceso, titular, ítem, respuesta, prioridad, oferta guardada, …). En U, corregir la URL de una fuente obliga a modificar todas las filas que la repiten (anomalía de actualización). Tampoco se puede registrar una fuente sin inventar una respuesta (anomalía de inserción), y borrar el último guardado de un estudiante podría borrar información del catálogo (anomalía de borrado). El objetivo es una descomposición en la que cada dependencia funcional no trivial X → Y tenga a X como superclave, es decir, en forma normal de Boyce-Codd (BCNF) [30], sin pérdida de información y preservando las dependencias.

**Supuestos.** Las dependencias declaradas son las del dominio acotado al catálogo UdeC:

- Una oferta se identifica por (código, ciclo).
- Un dato del catálogo, por (oferta, dimensión).
- Una respuesta, por (proceso, ítem).
- El nombre de carrera es único dentro del catálogo. Si se incorporara otra universidad, la clave pasaría a ser (institución, código de carrera).

**Procedimiento.** Se descompuso U por dependencias, se verificó para cada relación que todo determinante no trivial es superclave y se comprobó la unión sin pérdida. Cada par de relaciones que se une comparte la clave de una de ellas; por ejemplo, Offer ∩ Source = {source_id} y source_id → Source. La Tabla 16 resume las 33 entidades del esquema final (32 del dominio más `User`).

| Relación | Clave candidata | Dependencia no trivial principal | Restricción que la materializa |
| --- | --- | --- | --- |
| Campus, Career | id; nombre | id → nombre, región | PK |
| Source | id; (url, sha256) | id → url, título, fecha, sha256 | UNIQUE(url, sha256) |
| Offer | id; (code, cycle) | id → carrera, campus, fuente, página, activa | UNIQUE(code, cycle); FK PROTECT |
| Datum | id; (offer, dimension) | (offer, dimension) → value, unit, period, source | UNIQUE(offer, dimension); `value` admite NULL |
| User | id; username (alias) | id → alias, hash de contraseña | UNIQUE(username) |
| ConsentRecord | id; (user, notice_version) | (user, notice_version) → tramo, base, fechas | UNIQUE |
| Process | UUID; owner | UUID → owner, versiones, fechas | O2O CASCADE |
| InterestResponse | id; (process, item) | (process, item) → valor cifrado | UNIQUE |
| RiasecResult | id; process | process → R, I, A, S, E, C, versiones | O2O; CHECK 0 ≤ puntaje ≤ 20 |
| Priority | id; (process, dimension) | (process, dimension) → nivel | UNIQUE; CHECK 1 ≤ nivel ≤ 3 |
| SavedOffer | id; (process, offer) | — (relación de asociación) | UNIQUE |
| Comparison | id; process | process → oferta A, oferta B | O2O; CHECK A ≠ B |
| Organization | id; slug | id → nombre, cupos, activa | UNIQUE(slug) |
| Membership | id; (user, organization) | (user, organization) → rol | UNIQUE |
| Cohort | id; (organization, name, year) | — | UNIQUE |
| Invitation | id; token_hash | token_hash → org, curso, rol, caducidad, uso, autorización | UNIQUE; CHECK estudiante ⇒ curso |
| Enrollment | id; user | user → curso, autoriza compartir | O2O |
| Ocupaciones (6 relaciones) | (release, code), (occupation, dimension), (career, occupation), (mapping, reviewer)… | Cada atributo depende de su clave compuesta | UNIQUE por relación; FK PROTECT |
| TOTPDevice | id; user | user → secreto cifrado, último contador | O2O |
| Job | id; idempotency_key | clave → tipo, payload, estado, intentos | UNIQUE |
| ThrottleBucket, DeletionTombstone, AuditEvent, WorkerHeartbeat, BackupRecord, DataBatch | id | id → atributos propios; sin relaciones | PK (registros de operación) |

Table: Tabla 16. Relaciones, claves candidatas y dependencias del esquema final.

**Resultado.** Bajo las dependencias declaradas, todas las relaciones están en BCNF y, por lo tanto, en 3FN. Todas las dependencias quedan dentro de una sola relación, de modo que se preservan.

**Efecto verificado sobre el sistema.** Las restricciones del esquema convierten las reglas de negocio en garantías de la base, que se cumplen aunque la aplicación tenga un error:

- Guardar dos veces la misma oferta no duplica.
- Un lote de catálogo con un código repetido se rechaza completo.
- Comparar una oferta consigo misma falla en la base.
- Suprimir a un titular elimina en cascada su proceso sin tocar el catálogo, porque las FK del catálogo son PROTECT.

Lo prueban `test_CI1_database_blocks_duplicates_and_self_comparison`, `test_RF18_catalogue_atomic_rejection_and_repeatable_import` y `test_RF19_own_confirmed_deletion_cascades`. La CI ejerce además, en cada push, la migración completa hacia atrás (`migrate orienta zero`) y hacia adelante sobre PostgreSQL 17.

**Límites.** El razonamiento depende de las dependencias declaradas; no es una prueba automática de normalización. El valor cifrado es atómico para el modelo lógico, pero no se puede consultar con SQL, lo que es intencional. `DataBatch.previous` guarda un JSON con el estado anterior de un lote: se acepta como desnormalización deliberada, porque su única finalidad es revertir el lote exacto.

## 4.2 CI-2 · Criptografía aplicada

**Formulación y modelo de amenazas.** Los bienes protegidos son:

- las respuestas al cuestionario;
- las credenciales;
- el segundo factor del personal;
- la identidad de las cuentas suprimidas;
- los respaldos.

El modelo considera cinco adversarios: un usuario sin sesión, otro titular que conoce un UUID ajeno, alguien que obtiene una copia de la base o de un respaldo sin las claves, alguien que conoce la contraseña de una cuenta del personal, y un atacante de fuerza bruta contra el inicio de sesión. Queda fuera de la garantía un administrador que controla a la vez la aplicación y sus claves; ese caso se mitiga con mínimo privilegio y dos custodios de claves (§7.1).

| Bien / amenaza | Mecanismo | Garantía y fundamento | Verificación |
| --- | --- | --- | --- |
| Respuestas en la base o en un respaldo | AES-256-GCM [27] por respuesta: (C, T) = GCM(K, N, m, A), con N de 96 bits aleatorio y A = `proceso:ítem:versión`; se almacena N‖C‖T | Confidencialidad e integridad. Alterar C, T o A hace fallar la etiqueta y el sistema falla cerrado (503, sin resultado). La AAD impide trasplantar una respuesta válida a otro proceso o ítem | Prueba de manipulación de etiqueta y de cambio de AAD; tras restaurar, 50/50 muestras descifradas |
| Reutilización de nonce | Nonce aleatorio de 96 bits | Para n cifrados con una clave, P(colisión) ≈ n(n−1)/2⁹⁷. Con 360 × 30 = 10 800 respuestas: ≈ 7,4 × 10⁻²². NIST limita a 2³² cifrados por clave con nonce aleatorio [27] | Prueba: el mismo mensaje cifrado dos veces da textos distintos |
| Clave comprometida o vencida | Rotación: claves anteriores solo descifran; `rotar_clave_respuestas` vuelve a cifrar | Ventana de exposición acotada; procedimiento en el runbook | `KeyRotationTests` |
| Contraseñas | PBKDF2-SHA256 de Django con 1 000 000 iteraciones y sal; mínimo 12 caracteres y lista de contraseñas comunes | El servidor no guarda la contraseña; adivinar fuera de línea cuesta 10⁶ evaluaciones de HMAC por intento | Pruebas de autenticación válida, inválida y caducada |
| Fuerza bruta al iniciar sesión | Límite persistente: 8 fallos por alias y 40 por IP en 15 minutos | Claves de conteo = HMAC-SHA256 [29] con clave derivada; no se guarda ni la IP ni el alias | `ThrottleTests` |
| Segundo factor del personal | TOTP (RFC 6238 [28]): HMAC-SHA1, 6 dígitos, paso de 30 s, tolerancia ±1 paso, sin reutilización del contador | Un intento al azar acierta con p = 3/10⁶ | Vector de referencia del RFC; prueba de no reutilización |
| Identidad de cuentas suprimidas | Lápida = HMAC-SHA256 del identificador con clave derivada | Permite reaplicar la supresión tras restaurar sin conservar el identificador en claro | `test_deletions_are_reapplied_after_restoring_an_old_backup` |
| Enlaces de descarga | Firma con marca de tiempo (HMAC), 15 minutos, ligada al establecimiento | No se puede reutilizar ni transferir a otro tenant | `test_export_goes_through_queue_and_signed_link_is_tenant_bound` |

Table: Tabla 17. Modelo de amenazas, mecanismos criptográficos y su verificación.

**Procedimiento y hallazgo.** El análisis cuantitativo de la Tabla 17 se hizo bien por bien. Al calcular la resistencia del segundo factor apareció un defecto: la vista `/seguridad/mfa/` no limitaba los intentos. Con p = 3 × 10⁻⁶ por intento, quien conoce la contraseña de una cuenta del personal necesita en promedio 1/p ≈ 333 000 intentos. A 50 solicitudes por segundo eso son unas **1,9 horas**.

**Efecto verificado.** Se corrigió en el commit `f087491`: cinco fallos en 15 minutos o cien en 30 días bloquean al usuario, conforme a NIST SP 800-63B §5.2.2 [43]. Con ese límite, la probabilidad de acertar en 30 días es a lo más 1 − (1 − 3 × 10⁻⁶)¹⁰⁰ ≈ **3,0 × 10⁻⁴**, y en un año (≈ 1 217 intentos) ≈ 3,7 × 10⁻³. Además, cada bloqueo queda registrado como evento auditable. Las pruebas `test_mfa_verification_is_rate_limited` y `test_mfa_failures_reset_after_success_and_expire` comprueban que, tras cinco fallos, incluso el código correcto recibe 429.

**Límites.** Las claves viven en variables de entorno o secretos montados, no en un KMS ni en un HSM (hallazgo SEC-01). El cifrado de tráfico lo termina el proveedor, que aún no se elige. El cifrado por respuesta no cifra toda la base: prioridades y comparaciones dependen del cifrado en reposo del proveedor. Nada de esto se ha sometido a una prueba de penetración independiente. La autoevaluación por capítulos de OWASP ASVS 5.0 [35] (`docs/security/ASVS_5_L2.md`) da 8 capítulos cumplidos, 5 parciales y 4 que no aplican, sin hallazgos altos ni críticos conocidos; no reemplaza una auditoría.

## 4.3 CI-3 · Dimensionamiento de capacidad con leyes operacionales

**Formulación.** La pregunta de ingeniería es qué capacidad de cómputo necesita el escenario (50 sesiones, un curso) y el objetivo comercial (200 sesiones), y por qué la carga de 200 sesiones no cumplió 1,5 s. Se usan las leyes operacionales de redes de colas [31]–[33], que relacionan magnitudes medibles sin suponer distribuciones:

- Ley de utilización: Uₖ = X · Dₖ, donde X es el rendimiento (op/s) y Dₖ la demanda de servicio del recurso k por operación.
- Ley de Little: N̄ = X · R̄.
- Cota asintótica de un sistema cerrado: X(N) ≤ mín(N / (R₀ + Z), C / D_CPU), donde N son las sesiones, Z el tiempo entre acciones de cada sesión (aquí 1 s por diseño de la prueba), C los procesadores y D_CPU la demanda total de CPU por operación.

**Supuestos.** El recurso cuello de botella es la CPU, y la demanda por operación no depende de la carga; la segunda parte se contrasta abajo. La mezcla de la prueba es de 70 % lecturas y 30 % escrituras, una acción por sesión por segundo, con datos sintéticos, 360 procesos y 91 ofertas. El equipo de prueba tiene 2 CPU compartidas por Gunicorn, PostgreSQL y el generador de carga, con HTTP por loopback y sin TLS.

**Procedimiento.** `herramientas/demanda_cpu.py` ejecuta la prueba de carga y muestrea `/proc` cada segundo. Suma el tiempo de CPU de tres grupos de procesos (servidor, base y cliente) en una ventana estable que descarta 15 s en cada borde, y divide la tasa de CPU por el rendimiento medido. Se corrió con 50 y con 200 sesiones en el commit `6270530` (evidencia `evidencia/demanda_cpu_50.json` y `evidencia/demanda_cpu_200.json`).

| Medición (ventana estable) | 50 sesiones | 200 sesiones |
| --- | ---: | ---: |
| Rendimiento X (op/s) | 49,9 | 168,5 |
| Utilización de CPU: servidor / base / cliente | 0,360 / 0,082 / 0,052 | 1,280 / 0,349 / 0,193 |
| Utilización total sobre 2 CPU | 24,7 % | 91,1 % |
| Demanda por operación: servidor / base / cliente (ms de CPU) | 7,21 / 1,64 / 1,05 | 7,60 / 2,07 / 1,14 |
| Demanda total D_CPU (ms) | 9,89 | 10,81 |
| Cota de rendimiento predicha, C / D_CPU (op/s) | 202 | 185 |
| Latencia p50 / p95 (ms) | 171 / 328 | 872 / 1 524 |

Table: Tabla 18. Demanda de CPU por operación medida con la ley de utilización.

**Resultados y contraste.** Con la demanda medida a baja carga (9,89 ms de CPU por operación), la cota predice que el equipo de 2 CPU no puede superar **202 op/s** y que el codo de saturación está cerca de N* = 202 × 1 s ≈ 202 sesiones. Las dos pruebas de 200 sesiones midieron **172,1 op/s** (600 s) y **168,5 op/s** (180 s), con la CPU al 91 %. Esto confirma que la CPU es el cuello de botella y que la cota sobrestima la capacidad en un 15–17 %. La diferencia tiene dos causas medidas y una hipótesis:

- La demanda por operación crece un 9 % con la contención (de 9,89 a 10,81 ms); con la demanda de saturación, la cota es 185 op/s y el error baja al 9 %.
- La utilización no llega al 100 %.
- Hipótesis no medida: el bloqueo global del intérprete de Python dentro de cada proceso de Gunicorn y los cambios de contexto.

La ley de Little explica la latencia observada. Con 200 sesiones hay N̄ = 172,1 × 0,821 ≈ **141** solicitudes en el sistema, el triple de los 48 hilos disponibles (3 procesos × 16), y el resto espera en cola. Con 50 sesiones, N̄ = 50,0 × 0,155 ≈ 7,7, muy por debajo de los 24 hilos. La Figura 8 muestra las distribuciones de latencia y la Figura 9 las cotas junto a los puntos medidos.

![Figura 8. Distribución acumulada del tiempo de respuesta en las pruebas de 10 minutos sobre PostgreSQL (commit `bf9d61d`). Con 50 sesiones, el 95 % de las acciones responde en 282 ms; con 200 sesiones, en 1 638 ms.](figuras/F08_latencias.png){width=100%}

![Figura 9. Análisis operacional: rendimiento X en función de las sesiones N. La recta discontinua es la cota por demanda (cada sesión emite a lo más una acción por segundo); las horizontales son la cota de CPU C/D_CPU con la demanda medida a baja carga y en saturación. Los puntos naranjos son las mediciones.](figuras/F09_analisis_operacional.png){width=100%}

**Efecto sobre el sistema: dimensionamiento del despliegue (iteración I7).** La demanda de servicio sin el cliente es de 7,2–7,6 ms de CPU por operación en la web y de 1,6–2,1 ms en la base. Para dejar holgura frente a ráfagas (inicio simultáneo de una clase) y a la incertidumbre de ejecutar en otro procesador, se fija una utilización objetivo ρ ≤ 0,6.

| Escenario | λ (op/s) | CPU requerida en la web (λ · D) | Instancia web resultante | ρ resultante |
| --- | ---: | ---: | --- | ---: |
| Piloto: 1 curso, 50 sesiones | 50 | 0,36–0,38 vCPU | Instancia de 1 vCPU (la de 0,5 vCPU queda en ρ ≈ 0,76 > 0,6 y se descarta) | 0,38 |
| Objetivo comercial: 200 sesiones | 200 | 1,44–1,52 vCPU | 3 instancias de 1 vCPU (2,5 vCPU como mínimo con ρ ≤ 0,6) | 0,51 |
| Base de datos, 200 sesiones | 200 | 0,33–0,41 vCPU | Verificar la CPU asignada al plan gestionado antes de contratar | — |

Table: Tabla 19. Dimensionamiento derivado de la demanda medida.

Con esto, el modelo de costos de `docs/commercial/modelo_costos.md`, que suponía una instancia web de 0,5 vCPU, pasa a ≈ USD 56 al mes para el piloto (§6.2). El incumplimiento de 200 sesiones en el equipo local queda explicado: no es un defecto del código, sino 2 CPU compartidas con el generador de carga. La predicción es que 3 instancias de 1 vCPU con el cliente en otra máquina cumplen el objetivo. **Esa predicción no está verificada**: requiere la infraestructura contratada y está en el plan de mejoras (M-04).

**Límites.** Las demandas se midieron en un procesador que no será el de producción, y la escala de un vCPU de un PaaS puede diferir; por eso se usa ρ ≤ 0,6 y se pide repetir la medición en el proveedor. A 50 sesiones, la latencia (≈ 155 ms de media) está dominada por tiempo que no es CPU: con 7,2 ms de CPU por operación, el resto es espera de E/S, de red local o de planificación. Esa espera no la explica el modelo y queda como deuda técnica (TD-05).

## 4.4 Aplicaciones complementarias

**Puntuación del perfil y afinidad.** Cada dimensión RIASEC suma cinco ítems en escala 0–4, de modo que va de 0 a 20. Los empates se informan como grupos y no se rompen arbitrariamente. La afinidad entre el perfil del estudiante p y el de una ocupación o se calcula con la correlación de Pearson r(p, o) = cov(p, o) / (σₚ σₒ), igual que en el informe de vinculación de perfiles de O*NET [22]. La correlación no está definida si σₚ = 0 (perfil plano). En ese caso el sistema no calcula afinidad y lo explica, en vez de devolver un número sin sentido. Tampoco se calcula con perfiles incompletos. Las pruebas usan fixtures con resultados exactos (`test_riasec_scoring`, `test_qa_gates`).

**Privacidad estadística en los agregados.** Un agregado con pocos estudiantes permite reidentificar a alguien. El panel aplica un umbral k = 10 de estudiantes que autorizaron compartir, en el espíritu del k-anonimato [34], más **supresión complementaria**: si una celda se oculta y su valor se podría despejar restando del total, se oculta también la siguiente más pequeña. `test_small_groups_are_suppressed` y `test_only_authorized_students_count_and_small_cells_are_hidden` lo verifican. El E2E institucional comprueba en tres navegadores que un curso con un solo estudiante muestra «menos de 10». El costo es el intercambio T4.

## 4.5 Estructura de la implementación

El código de la aplicación son 5 491 líneas de Python en `orienta/` (21 módulos y 12 comandos de gestión), 28 plantillas HTML y 8 migraciones reversibles. Las pruebas suman 3 192 líneas en `tests/` (183 casos al cierre de este informe). Las herramientas de `herramientas/` cubren importación, carga, auditoría, E2E, respaldo, sensibilidad y exportación de documentos. La Tabla 15 (§3.9) asigna responsabilidades por componente. Las reglas de dependencia son tres:

- Las vistas no acceden a la base sin pasar por funciones de dominio en las operaciones críticas (cifrado, comparación, invitaciones).
- Ningún módulo de dominio importa vistas.
- Los comandos de gestión reutilizan las mismas funciones de dominio que las vistas, de modo que un operador no tiene un camino distinto al del usuario.

## 4.6 Tecnologías

| Tecnología | Versión | Uso | Justificación ligada a requisitos | Licencia |
| --- | --- | --- | --- | --- |
| Python | 3.13 | Lenguaje | Dominado por el equipo (restricción de constructibilidad) | PSF |
| Django | 5.2.18 (LTS) | Framework web | Autenticación, CSRF, ORM, migraciones; soporte extendido hasta 2028 | BSD-3 |
| PostgreSQL | 17 | Base de datos | Concurrencia, `SKIP LOCKED`, servicios gestionados (ADR-001) | PostgreSQL |
| psycopg | 3.3.10 | Controlador | Soporte nativo de PostgreSQL 17 | LGPL-3.0 (enlace dinámico) |
| Gunicorn | 27.0.1 | Servidor WSGI | Procesos y hilos configurables (dimensionados en §4.3) | MIT |
| WhiteNoise | 6.12.0 | Estáticos | Sin servidor adicional de archivos | MIT |
| cryptography | 50.0.2 | AES-GCM | Implementación auditada; sin criptografía propia | Apache-2.0 / BSD |
| Docker | — | Imagen sin privilegios | Despliegue reproducible (RNF-P01/P02) | Apache-2.0 |
| GitHub Actions | — | CI | Cuatro trabajos, uno obligatorio | Servicio |
| Playwright, axe-core | 1.65.2, 4.14.1 | E2E y accesibilidad (solo desarrollo) | Tres motores de navegador; WCAG automatizado | Apache-2.0, MPL-2.0 |

Table: Tabla 20. Tecnologías, justificación y licencias.

## 4.7 Despliegue reproducible y entornos

La configuración se gobierna con `DJANGO_ENV`. En `staging` y `prod` el proceso **no arranca** sin `DJANGO_SECRET_KEY` (≥ 50 caracteres), `ORIENTA_PAYLOAD_KEY` (32 bytes), `DJANGO_ALLOWED_HOSTS` y una `DATABASE_URL` de PostgreSQL. Esa falla cerrada está probada en `tests/test_entornos.py`.

| Entorno | Base | Seguridad | Trabajos en cola | Uso |
| --- | --- | --- | --- | --- |
| `dev` | SQLite (o PostgreSQL si se define) | Claves locales en `.runtime/` fuera de Git | Se ejecutan en la misma petición | Desarrollo y demo local |
| `ci` | PostgreSQL 17 (servicio de la CI) | Claves efímeras | Worker en el job `docker` | Integración continua |
| `staging` / `prod` | PostgreSQL gestionado | HTTPS obligatorio, HSTS de 1 año, cookies `__Host-` seguras, CSP sin código en línea | Contenedor `worker` | Piloto y producción |

Table: Tabla 21. Entornos diferenciados.

La imagen Docker usa Python 3.13 slim, corre como usuario sin privilegios (UID 10001) y expone un `HEALTHCHECK`. Tiene cuatro modos: `web`, `worker`, `migrate` y `release`; este último migra e importa el catálogo de forma idempotente. `docker-compose.yml` levanta base, web y worker. La CI ejecuta en cada push cuatro trabajos:

- **`verificar`** (obligatorio en `main`): análisis estático, formato, suite con cobertura ≥ 80 % sobre PostgreSQL 17, `makemigrations --check`, migración completa hacia atrás y adelante, importación doble del catálogo y `check --deploy` sin advertencias.
- **`sqlite`:** la suite sobre SQLite.
- **`docker`:** construye la imagen, publica, encola, procesa, respalda, restaura y revisa alertas.
- **`e2e`:** recorridos del estudiante y del establecimiento en tres motores de navegador, más axe.

El manual de instalación está en el Anexo F.

# 5. Verificación y validación

## 5.1 Estrategia de pruebas

La estrategia combina niveles de prueba según el riesgo que cubre cada uno. Las pruebas automáticas corren en cada push y el trabajo `verificar` es obligatorio para integrar en `main`. Las mediciones de carga y de restauración se ejecutan antes de cada release.

| Nivel | Qué verifica | Herramienta | Cuándo | Riesgo que cubre |
| --- | --- | --- | --- | --- |
| Unidad de dominio | Puntuación Mini-IP con fixtures exactos, afinidad, cifrado y descifrado, comparación homologable | `unittest` de Django | Cada push (`verificar`, `sqlite`) | Resultado incorrecto mostrado al estudiante |
| Integración (vista + base) | Recorrido por vistas, transacciones, restricciones de la base, matriz de roles con pruebas negativas | `TestCase` de Django sobre PostgreSQL 17 | Cada push | Acceso cruzado, datos corruptos |
| Esquema | Migraciones sin pendientes; migración completa hacia atrás y adelante | `makemigrations --check`, `migrate orienta zero` | Cada push | Despliegue o rollback imposible |
| Extremo a extremo | Recorrido completo del estudiante (14 pasos) y del establecimiento (11 pasos) | Playwright: Chromium, Firefox y WebKit, a 1440 y 360 px | Cada push (`e2e`) | Defectos de integración invisibles al backend (como I3) |
| Accesibilidad | Reglas WCAG 2.0/2.1/2.2 A y AA automatizables, teclado y desborde | axe-core 4.14.1 en 18 pantallas | Cada push | Exclusión de usuarios con discapacidad |
| Rendimiento | Latencia y fallas con 50 y 200 sesiones; demanda de CPU | `medir_carga.py`, `demanda_cpu.py` | Antes de cada release | RNF-R02/R04 y dimensionamiento |
| Continuidad | Respaldo cifrado, restauración y reaplicación de supresiones | Job `docker`; `simulacro_restauracion_pg.py` | Cada push y antes de cada release | Pérdida de datos o reaparición de cuentas suprimidas |
| Seguridad | Pruebas negativas de acceso, CSRF, intentos, MFA, cabeceras; dependencias | Suite, `check --deploy`, `pip-audit`, SBOM | Cada push y cada release | Vulnerabilidades conocidas y regresiones |
| Calidad estática | Estilo y errores comunes | Ruff (análisis y formato) | Cada push | Mantenibilidad (RNF-M02) |

Table: Tabla 22. Estrategia de pruebas por nivel.

## 5.2 Ejecución y cobertura

Al cierre de este informe (commit `f087491`), la suite tiene **183 pruebas y todas pasan**, tanto en SQLite como en PostgreSQL 17 en la CI. La cobertura medida con `coverage --branch` es la siguiente (evidencia `evidencia/cobertura_e4_final.json`):

| Medida | Resultado | Umbral |
| --- | ---: | ---: |
| Cobertura global (líneas y ramas) | 88,1 % | ≥ 80 % |
| Líneas ejecutadas | 2 528 / 2 804 (90,2 %) | — |
| Ramas ejecutadas | 618 / 766 (80,7 %) | — |
| Ramas de los 7 módulos críticos | 245 / 270 (90,7 %) | ≥ 90 % |

Table: Tabla 23. Cobertura de la suite.

Los módulos críticos son los que deciden qué ve o qué se guarda de un estudiante: `domain`, `riasec`, `security`, `institutions`, `catalogue`, `enrichment` y `occupations`. Todos superan el 90 % combinado de líneas y ramas; el más bajo es `occupations`, con 90,8 % y 45 de 52 ramas cubiertas.

Los comandos `respaldar` y `restaurar` tienen 0 % de cobertura unitaria, y `backups.py` un 53,8 %. Se ejercen de punta a punta en el job `docker` de la CI y en el simulacro de restauración, que no cuentan en esta métrica. Las 183 pruebas se distribuyen así:

- **`test_data02`:** 44 pruebas de correspondencias y doble revisión.
- **`test_workflow`:** 32 del recorrido del estudiante.
- **`test_privacy_security`:** 29 de privacidad y seguridad.
- **`test_prod02`:** 19 del panel institucional.
- **`test_operations`:** 16 de cola, respaldo y alertas.
- **`test_qa_gates`:** 11 de ramas críticas.
- **`test_prod03`:** 10 de sugerencias, licencia y atribución.
- **`test_entornos`:** 8 de configuración que falla cerrada.
- **`test_riasec_scoring`:** 7 de puntuación.
- **`test_data01`:** 7 de enriquecimiento con rollback.

En la CI de `main` (commit `6270530`), el recorrido del estudiante pasó 6/6: Chromium 159, Firefox 159 y WebKit 27.2, a 1440 y 360 px. El del establecimiento pasó 3/3: alta, invitación, TOTP, curso, enlace de un solo uso, alta del estudiante a 360 px, rechazo del enlace reutilizado, agregado oculto con k < 10, reporte por la cola, enlace firmado y baja.

## 5.3 Medición de los requisitos no funcionales

La Tabla 24 reporta cada requisito no funcional con su método, el resultado obtenido y el veredicto. La matriz completa, con entorno, SHA y fecha por fila, está en `docs/qa/traceability.csv`. Ninguna medición de SQLite se presenta como si fuera de PostgreSQL.

| RNF | Método | Resultado | Veredicto |
| --- | --- | --- | --- |
| R01 Web Vitals | Chromium sin interfaz, 18 pantallas × 2 anchos, n = 1 por ruta | LCP máx. 88 ms; CLS 0,000 (iteración de fuentes); INP y datos de campo sin muestra | Parcial |
| R02 p95 con 50 sesiones | `medir_carga.py`, PostgreSQL 16.15, 600 s, 30 000 operaciones | p95 = 281,6 ms (umbral 1000 ms) | Cumple (local) |
| R03 Capacidad | 360 procesos sintéticos y 91 ofertas | Cargados y restaurados | Cumple |
| R04 Fallas con 50 sesiones | Estado HTTP y contrato funcional por operación | 0 / 30 000 | Cumple (local) |
| D01 Disponibilidad | Monitor externo sobre `/health/ready/` | Sin hosting contratado | No acreditado |
| D02 RPO/RTO | Simulacro en PostgreSQL con 360 procesos; job `docker` en cada push | RTO de base 0,188 s; RPO depende del respaldo diario programado (alerta a las 26 h) | Parcial |
| S01 Autenticación | Prueba sobre todas las rutas privadas; expiración de sesión | 100 % redirige a `/acceso/`; MFA con límite de intentos | Cumple |
| S02 Accesos cruzados | Pruebas negativas por vista, entre cuentas y entre establecimientos | 0 accesos; 404 sin confirmar existencia | Cumple (falta pentest) |
| S03 TLS y cifrado | `check --deploy`; pruebas de cifrado y de respaldo | HTTPS y HSTS forzados en prod; respuestas y respaldos AES-GCM; TLS del proveedor por elegir; sin KMS | Parcial |
| S04 Secretos y logs | Falla cerrada sin secretos; filtro de PII; revisión de Git | 0 secretos versionados; logs sin correo, RUT, UUID, consultas ni tokens de invitación | Cumple |
| S05 Derechos y retención | Pruebas de exportación, supresión, retención y reaplicación | Implementados y probados; plazo de retención y revisión legal pendientes | Parcial |
| U01 WCAG 2.1 AA | axe 4.14.1, 18 pantallas, teclado y enlace para saltar al contenido | 0 violaciones automáticas; sin lector de pantalla | Parcial |
| U02 Comparación sin ayuda | Protocolo de 5 tareas con personas externas (§5.4) | No ejecutado en esta entrega | Pendiente |
| U03 Idioma y anchos | E2E a 360 y 1440 px | 6/6 sin desborde horizontal | Cumple |
| C01 Dos familias de navegadores | E2E en tres motores | Chromium, Firefox y WebKit | Cumple |
| C02 Procedencia | Contrato de datos y pruebas de `test_data01` | 180/180 datos con URL, fecha, unidad y período | Cumple |
| M01 Reglas y ramas críticas | `coverage --branch` | 90,7 % de ramas críticas | Cumple |
| M02 Integración controlada | Regla de protección de `main` | `verificar` obligatorio | Cumple |
| M03 Errores trazables | Prueba de correlación y filtro | `X-Request-ID` de 32 caracteres; logs sin PII | Cumple |
| P01 Instalación por un tercero | CI reproduce la instalación limpia | Falta que la repita un segundo integrante | Parcial |
| P02 Despliegue ≤ 30 min y rollback | CI: build, release, respaldo, restauración; `migrate orienta zero` | Automatizado; falta cronometraje humano | Parcial |
| Objetivo comercial: 200 sesiones | `medir_carga.py`, 600 s, 120 000 operaciones | p95 = 1 638 ms (meta 1 500 ms), 0 fallas | No cumple en local (§4.3) |

Table: Tabla 24. Medición de los requisitos no funcionales.

**Resumen:** 12 cumplen en el alcance medido, 7 son parciales, 1 no está acreditado (D01) y 1 está pendiente (U02). El objetivo comercial de 200 sesiones no se cumple en el equipo local y §4.3 explica por qué.

## 5.4 Validación con usuarios

El enunciado exige dos instancias de validación con usuarios representativos: una del concepto durante el diseño y otra de uso durante la construcción. Cada una debe tener instrumento, registro y análisis. La Tabla 25 resume el estado de cada una.

| Instancia | Diseño e instrumento | Participantes | Estado | Resultado y análisis |
| --- | --- | --- | --- | --- |
| 1 · Concepto y problema (E1, mayo de 2026) | Cuestionario con consentimiento como primera pregunta obligatoria; ítems en escala 1–5 sobre indecisión, miedo, información y herramientas recibidas; ítems de práctica actual (Anexo E) | 156 estudiantes de 3.º–4.º medio y 36 apoderados (muestra de conveniencia, 160 envíos) | Realizada y analizada | Confirma la existencia del problema en el grupo objetivo (EV-01 a EV-05). Cada señal se tradujo en una decisión de diseño (Tabla B.1 del SRS E1); por ejemplo, el miedo a equivocarse (52,6 %) llevó a comparar sin ganador (RF-09/10). No valida la solución |
| 1b · Propuesta para establecimientos (BIZ-02) | Formulario con consentimiento a orientadores, jefaturas técnicas y directivos | 10 respuestas (4 orientadores, 3 jefaturas UTP, 3 sostenedores o directivos) | Realizada; microdatos fuera del repositorio | 10/10 declaran interés en evaluarla, 6/10 con disposición condicionada a contratar, 7/10 prefieren el rango de CLP 6 000–8 000 por estudiante. Es una señal de interés, no de compra |
| 2 · Uso del prototipo | Protocolo de 5 tareas (T1 prioridades, T2 preferencias, T3 buscar y guardar, T4 comparar, T5 recuperar y administrar la cuenta). Adultos externos al equipo, consentimiento registrado, identificador anónimo. Se registran éxito, ayuda, tiempo, errores y comprensión. Regla de decisión: ≥ 4/5 completan T4 sin ayuda (RNF-U02) | Mínimo 5 | **Diseñada, no ejecutada en esta entrega** por decisión del coordinador del proyecto | Sin resultados. Los registros de sesiones que existan fuera de `main` no se analizan aquí; incorporarlos es una decisión pendiente del equipo (issue #15) |

Table: Tabla 25. Instancias de validación con usuarios y su estado.

**Análisis de la instancia 1.** En la muestra, la inseguridad se concentra más en elegir entre opciones que en no tener ninguna:

- El 52,6 % declara miedo a equivocarse.
- Solo el 28,8 % dice no saber qué estudiar.
- El 32,1 % tiene opciones que no lo convencen.

Esto orientó el producto hacia la comparación y no hacia la recomendación. Que el 42,3 % no haya hecho un test vocacional y que el 33,3 % no considere suficientes las herramientas del colegio sostienen incluir el cuestionario como punto de partida.

El método tiene límites. El muestreo es de conveniencia, se reportan proporciones de respuestas 4–5 sin inferencia poblacional, y la fuente es el apéndice desidentificado del informe E1 y no la exportación original.

**Consecuencia de la instancia 2 pendiente.** Sin la validación de uso no se puede afirmar que un estudiante complete la comparación sin ayuda ni que entienda los datos faltantes (RNF-U02 y RC-04). El riesgo R02 queda abierto. El sistema no se habilita para un piloto con estudiantes (gate G3) hasta ejecutar el estudio con el protocolo de `docs/E4/validacion.md`. Las pruebas automáticas, el E2E y la encuesta de E1 no reemplazan esta validación, y el informe no los presenta como tal.

## 5.5 Matriz de trazabilidad

La Tabla 26 traza cada requisito funcional a su componente, a la prueba que lo verifica y a su estado. Los requisitos no funcionales se trazan en la Tabla 24 y en `docs/qa/traceability.csv`. La trazabilidad desde la necesidad hasta el requisito está en §2.2 (EV-01 a EV-05) y en la tabla B.1 del SRS E1.

| Requisito | Necesidad (§2.2) | Componente | Prueba | Estado |
| --- | --- | --- | --- | --- |
| RF-01 Acceso propio | EV-04 (continuidad) | `views.account`, `security` | `test_workflow`, `test_privacy_security` | Implementado |
| RF-02 Respuestas versionadas | EV-02 | `riasec`, `domain` | `test_riasec_scoring`, `test_workflow` | Implementado |
| RF-03 Perfil con límites | EV-02, EV-04 | `riasec`, `views.interests` | `test_riasec_scoring`, `test_qa_gates` | Implementado |
| RF-04 Prioridades | EV-03 | `views.priorities` | `test_workflow` | Implementado |
| RF-05 Catálogo | EV-08 | `views.catalogue` | `test_workflow` | Implementado |
| RF-06 Ficha y procedencia | EV-03, EV-08 | `views.detail`, `Datum` | `test_workflow`, `test_data01` | Implementado |
| RF-07a/b Guardados | EV-03 | `views.saved` | `test_workflow` | Implementado |
| RF-08 Par distinto | EV-03 | `views.comparison`, CHECK | `test_qa_gates` | Implementado |
| RF-09/10 Comparación y faltantes | EV-01, EV-03 | `domain.compare` | `test_workflow`, `test_data01` | Implementado |
| RF-11 Recuperar estado | Continuidad | `views`, filtro por titular | `test_workflow`, `test_privacy_security` | Implementado |
| RF-12a/b Editar y recalcular | EV-03 | `views`, `domain.finalize_riasec_attempt` | `test_qa_gates` | Implementado |
| RF-13 Avance | Continuidad | `views.dashboard` | `test_qa_gates` | Implementado |
| RF-14 Exportar | Derecho de acceso | `report_pdf`, `views.export_my_data` | `test_prod03`, `test_privacy_security` | Implementado |
| RF-15 Panel institucional | BIZ-02 | `institutions`, `views_institution` | `test_prod02`, E2E institucional | Implementado |
| RF-17 Sin ranking | EV-01 | — (ausencia verificada) | `test_prod02` | Excluido |
| RF-18 Importar catálogo | EV-08 | `catalogue` | `test_workflow`, `test_operations` | Implementado |
| RF-19 Suprimir | Derecho de supresión | `views`, `security` (lápidas) | `test_workflow`, `test_privacy_security` | Implementado |
| RF-20 Consentimiento y tramo | DPIA | `views.account`, `ConsentRecord` | `test_privacy_security`, `test_prod02` | Implementado |
| RF-21 Sugerencias | EV-02 | `occupations`, `riasec` | `test_prod03`, `test_data02` | Implementado (sin datos O*NET) |
| RF-22 Cursos e invitaciones | BIZ-02 | `institutions` | `test_prod02` | Implementado |
| RF-23 Segundo factor | ASVS V6 | `security`, `views.mfa_*` | `test_privacy_security` (incluye límite de intentos) | Implementado |
| RF-24 Retención | DPIA | `purgar_datos`, `jobs` | `test_privacy_security` | Implementado |
| RF-25 Respaldo | RNF-D02 | `backups` | `test_operations`, job `docker` | Implementado |
| RF-26 Enriquecimiento con rollback | EV-08 | `enrichment` | `test_data01` | Implementado |
| RF-27 Doble revisión | Sugerencias trazables | `occupations` | `test_data02` | Implementado |

Table: Tabla 26. Matriz de trazabilidad requisito ↔ componente ↔ prueba ↔ estado.

## 5.6 Defectos y limitaciones declarados

**Defectos encontrados y corregidos.** La Tabla 27 registra los defectos con el mecanismo que los detectó. Ese mecanismo es la evidencia de que la estrategia de pruebas funciona: varios defectos no los habría detectado una sola capa de pruebas.

| ID | Etapa | Defecto | Cómo se detectó | Corrección |
| --- | --- | --- | --- | --- |
| D-01 | E3 | Alta de cuenta rechazada con 403 por `Origin: null` | E2E en Chromium | Iteración I3 |
| D-02 | E4 | Editar respuestas completas dejaba el perfil RIASEC desactualizado | Prueba de regresión de RF-12b | Recálculo en la misma transacción |
| D-03 | E4 | Catálogo, ficha, guardados y comparación sin contexto tras integrar una PR | Inspección de plantillas contra vistas | Contexto corregido y pruebas de render |
| D-04 | E4 | Período de arancel que excedía `varchar(35)` | Suite sobre PostgreSQL (SQLite no limita) | Validación de largos en el contrato de datos |
| D-05 | E4 | `FOR UPDATE` sobre un *outer join* en la purga | Suite sobre PostgreSQL | `FOR UPDATE OF` la tabla propia |
| D-06 | E4 | Atribución CC BY-ND 4.0 ausente | Revisión de la licencia (SCI-04) | Atribución en el cuestionario y en el PDF |
| D-07 | E4 | Respaldo restaurado sin registro: alerta «respaldo vencido» falsa | Job `docker` de la CI | Registro desde los archivos verificables |
| D-08 | E4 | `pg_dump` 17 contra servidor 16 | Job `docker` de la CI | Versiones alineadas en PostgreSQL 17 |
| D-09 | E4 | El filtro de logs borraba el identificador de correlación | Prueba del filtro | Expresión que exige guiones de UUID |
| D-10 | E4 | Desplazamiento de diseño (CLS 0,20) a 360 px por carga de fuentes | Auditoría web | Precarga y `font-display: optional`; CLS 0 |
| D-11 | E4 | Tokens de invitación visibles en logs | Revisión del filtro de PII | Redacción de rutas `/invitacion/` |
| D-12 | E4 | Segundo factor sin límite de intentos | Análisis cuantitativo CI-2 (§4.2) | Límite 5/15 min y 100/30 días (`f087491`) |
| D-13 | E4 | 30 % de falsas fallas en la prueba de carga | Revisión de la herramienta (defecto de la medición, no del producto) | Validación de la redirección correcta |

Table: Tabla 27. Defectos encontrados y corregidos.

**Limitaciones y defectos conocidos al cierre.**

| ID | Limitación | Impacto | Tratamiento |
| --- | --- | --- | --- |
| L-01 | Validación de uso no ejecutada | No se sabe si la comparación se entiende sin ayuda | Bloquea el piloto (G3); §5.4 |
| L-02 | 200 sesiones no cumple 1,5 s en local | Objetivo comercial sin acreditar | Dimensionamiento predicho (§4.3); verificar en el proveedor |
| L-03 | Sin datos O*NET de ocupaciones cargados | La página de sugerencias muestra «No hay sugerencias» | Cargar el snapshot y curar correspondencias (DATA-02) |
| L-04 | Sin KMS ni prueba de penetración | Riesgo residual medio ante una filtración de claves | Requisito previo a datos reales (G3) |
| L-05 | El tramo de edad es autodeclarado | Un menor de 14 podría declarar más edad | Mitigado con invitación institucional; riesgo residual medio (DPIA R7) |
| L-06 | Sin revisión con lector de pantalla; INP sin medir | Accesibilidad no acreditada en lo manual | Revisión con NVDA y Orca (M-08) |
| L-07 | 2 de 91 ofertas sin duración | Comparación incompleta en esas dos | Correcto por diseño: no publican una duración única |
| L-08 | Retención de 365 días provisional | Plazo no aprobado | Decisión legal (DP-6) |
| L-09 | Sin chequeo de contraseñas filtradas | Contraseñas débiles conocidas aceptadas si no están en la lista común | Mejora M-09 |
| L-10 | Perfil sin baremos ni validación chilena | No es un diagnóstico | Declarado en pantalla; SCI-03 bloqueado |
| L-11 | Latencia base de ≈ 150 ms no explicada por CPU | Margen de rendimiento desconocido | Deuda técnica TD-05 |

Table: Tabla 28. Limitaciones y defectos conocidos al cierre.

## 5.7 Juicio de ingeniería sobre la evidencia

La evidencia sostiene tres conclusiones:

1. El recorrido completo funciona en los tres motores de navegador de uso masivo y en pantallas de teléfono.
2. Las reglas que protegen al estudiante (aislamiento, agregados, supresión) se cumplen con pruebas negativas y no solo por diseño.
3. Con un curso conectado, el sistema responde con un margen de 3,5 veces sobre su umbral de latencia.

También sostiene que la estrategia por capas detecta lo que una capa sola no ve: D-01 solo apareció en el navegador, D-04 y D-05 solo en PostgreSQL y D-12 solo en el análisis cuantitativo.

La evidencia **no** sostiene que el producto sea útil o comprensible para los estudiantes, porque falta la validación de uso. Tampoco sostiene que soporte 200 sesiones en producción, ni que su seguridad resista a un atacante calificado. Esas tres afirmaciones son las condiciones de salida del gate G3, y el informe no las da por cumplidas.

# 6. Análisis económico e implicancias

## 6.1 Presupuesto estimado frente a ejecutado

El presupuesto de E1 tenía dos partes: horas-hombre valorizadas (costo de oportunidad, no dinero pagado) y una caja máxima de gasto directo de CLP 100 000 por semestre. La Tabla 29 compara lo estimado con lo ejecutado por ítem.

| Partida | Estimado E1 (CLP) | Ejecutado (CLP) | Desviación | Causa |
| --- | ---: | ---: | ---: | --- |
| Infraestructura y base de datos | 30 000 | 0 | −100 % | Desarrollo local e integración continua gratuita para repositorios públicos; no se contrató hosting |
| Dominio y DNS | 15 000 | 0 | −100 % | No se publicó un servicio |
| Materiales y validación con usuarios | 20 000 | 0 | −100 % | La instancia 1 (mayo) no registró gastos; la instancia 2 no se ejecutó |
| Contingencia y licencias | 35 000 | 0 | −100 % | Dependencias libres; el Mini-IP se usa gratis bajo CC BY-ND 4.0 |
| **Total de caja** | **100 000** | **0** | **−100 %** | |

Table: Tabla 29. Gasto directo estimado frente a ejecutado.

El ahorro de caja tiene contrapartida: lo que no se gastó corresponde en parte a lo que no se hizo (hosting real y validación de uso). No se declara costo económico total cero, porque se usaron equipos, energía y conectividad propios, y suscripciones previas a herramientas de IA cuyo costo no se puede asignar al proyecto sin respaldo.

**Horas-hombre por rol.** E1 planificó 400 HH (80 por integrante) más 100 HH de reserva y las valorizó en CLP 9 240 000 con tarifas por rol sin fuente. En E3, por observación docente, se reemplazaron por una tarifa uniforme de referencia: el ingreso de egresados de Informática publicado por Admisión UdeC (CLP 2,5–3,0 millones mensuales) [47], dividido por 182 h al mes (jornada de 42 h semanales [46]). El resultado es CLP 13 736–16 484 por hora.

| Rol | Integrante | Plan E1 (HH) | Registrado (HH) | Desviación | Valorización registrada (CLP) |
| --- | --- | ---: | ---: | ---: | ---: |
| Jefe de proyecto | Jorge Slimming | 80 | 88 (E1 18, E2 12, E3 8, E4/E5 50) | +8 (+10 %) | 1 208 768 – 1 450 592 |
| Líder técnico | Benjamín Henríquez | 80 | Sin registro | No calculable | — |
| Líder de calidad | Diego Gutiérrez | 80 | Sin registro | No calculable | — |
| Líder de datos y seguridad | Mauro Muñoz | 80 | Sin registro | No calculable | — |
| Líder de operación | Lucas Morales | 80 | Sin registro | No calculable | — |
| **Total** | | **400 (+100 de reserva)** | **88 registradas** | — | Plan valorizado: 5 494 400 – 6 593 600 |

Table: Tabla 30. Horas-hombre planificadas y registradas por rol.

**Desviaciones y explicación.** Solo un integrante registró horas con desglose (`docs/E4/gestion/Registro_HH_Jorge.csv`), y se excedió un 10 % sobre su plan, concentrado en el cierre de E4/E5 (50 h). Para los otros cuatro no hay registro y el informe no infiere horas desde el historial de commits, por dos razones:

- un commit no mide tiempo;
- parte del código y de la documentación se produjo con asistencia de IA (Anexo H), cuyo tiempo no es trabajo humano.

Es la principal falla de gestión del proyecto y se analiza en §8.2. La consecuencia es que la variación entre plan y ejecución solo se puede calcular para el 20 % del equipo.

## 6.2 Costo de operación proyectado

La cotización usa precios públicos de Render consultados el 10-12-2026 [41] y el dimensionamiento medido en §4.3, que corrigió la instancia web del modelo original. Los dólares se convierten al dólar observado de CLP 1 035,90 publicado en el Diario Oficial del 7-12-2026 [42]. El soporte se valoriza con el supuesto de E1 de 4 HH al mes y con la tarifa de referencia.

| Escenario | Componentes | USD/mes | CLP/mes | CLP/año |
| --- | --- | ---: | ---: | ---: |
| A · Académico o demo local | Equipo existente; sin servicio publicado | 0 | 0 | 0 |
| B · Piloto, 1 establecimiento, ≤ 50 sesiones simultáneas | Web 1 vCPU (25) + worker (7) + PostgreSQL 1 GB (19) + almacenamiento 5 GB (1,5) + cron (1–3) + dominio y TLS (≈ 1) | 54,5–56,5 | 56 500–58 500 | 678 000 – 702 000 |
| B + soporte | Infraestructura B + 4 HH/mes de soporte | — | 111 400 – 124 500 | 1 337 000 – 1 494 000 |
| C · 200 sesiones simultáneas (varios establecimientos) | 3 instancias web de 1 vCPU (75) + worker (7) + PostgreSQL con más CPU (sin cotizar; mínimo 19) + resto (≈ 5) | ≥ 106 | ≥ 109 800 | ≥ 1 318 000 |

Table: Tabla 31. Costo de operación proyectado por escenario.

El escenario B pasa de los USD 37–39 del modelo comercial original a ≈ USD 56 por la iteración I7 (intercambio T8). No están cotizados la asesoría legal, la validación psicométrica, la constitución de una sociedad ni la contabilidad. Son los costos que de verdad bloquean una conclusión económica cerrada (§6.3).

## 6.3 Análisis costo-beneficio

**Valor para los usuarios, en sus términos.**

- *Para el estudiante:* en una pantalla compara dos carreras con el arancel 2026 oficial y la duración publicada, ve de dónde sale cada dato y cuál falta, contra lo que declaró importante. Hoy eso exige cruzar a mano el PDF de DEMRE, un decreto universitario y las fichas de admisión, que usan años distintos. Está medido que la información existe y es correcta en el sistema: 91/91 aranceles y 89/91 duraciones con fuente, verificados contra los documentos oficiales. No está medido cuánto tiempo ahorra ni si mejora la decisión; eso corresponde a la validación de uso pendiente.
- *Para el orientador o la orientadora:* sabe cuántos estudiantes del curso avanzaron en cada etapa sin revisar respuestas individuales, lo que le permite acompañar sin vigilar.
- *Para el establecimiento:* obtiene una herramienta de orientación con protección de datos de menores ya resuelta en el diseño y con un costo anual previsible.

**Costo frente a valor.**

| Indicador | Cálculo | Resultado |
| --- | --- | --- |
| Costo de operación por estudiante (piloto de 8 cursos, 360 estudiantes) | (CLP 1 337 000 – 1 494 000 al año) / 360 | CLP 3 700 – 4 150 por estudiante al año |
| Precio en estudio (hipótesis BIZ-02) | Rango declarado por compradores potenciales (7/10) | CLP 6 000 – 8 000 por estudiante al año; mínimo CLP 450 000 por establecimiento |
| Margen bruto con 360 estudiantes a CLP 7 000 | 2 520 000 − (1 337 000 a 1 494 000) | CLP 1,03 – 1,18 millones al año por establecimiento |
| Punto de equilibrio con el contrato mínimo | (1 337 000 a 1 494 000) / 450 000 | 3,0 – 3,3 ⇒ **4 establecimientos** |
| Recuperación del esfuerzo de desarrollo | Plan valorizado (CLP 5,5 – 6,6 millones) / margen por establecimiento grande | ≈ 5 – 6 establecimientos-año |

Table: Tabla 32. Costo frente a valor con los supuestos declarados.

**Lectura.** La infraestructura no es la barrera económica: cuesta menos que el precio en estudio incluso con un solo curso. La viabilidad depende de tres incógnitas que el análisis no puede cerrar:

1. Que los establecimientos paguen el precio. Hay interés declarado (10/10) pero ninguna compra.
2. El costo de la asesoría legal y de cumplimiento, que no está cotizado.
3. Que el producto sea útil para los estudiantes, que es la validación de uso pendiente.

No se monetizan beneficios como menor deserción o ahorro de matrículas, porque no hay evidencia causal (EV-06).

## 6.4 Registro final de riesgos

La probabilidad (P) y el impacto (I) son juicios ordinales (A alto, M medio, B bajo). El registro completo, con su historia desde E1 y su condición de activación, está en el Anexo D.

| ID | Riesgo | P / I | Estado al cierre | Residual |
| --- | --- | --- | --- | --- |
| R01 | Catálogo con períodos mezclados o sin ciclo | A / A | Materializado y mitigado (I2): dato con período | Bajo |
| R02 | Sin validación de uso con personas externas | A / A | **Abierto**: estudio diseñado, no ejecutado | Alto |
| R03 | Datos de menores sin protocolo ni entorno cerrado | M / A | Mitigado en el código; revisión legal pendiente; G3 en NO-GO | Medio |
| R04 | SQLite no soporta la concurrencia | M / A | Cerrado por I5 (PostgreSQL) | Bajo |
| R05 | Formulario legítimo rechazado por CSRF | M / A | Materializado y corregido (I3) | Bajo (regresión) |
| R06 | Fuente oficial cambia o bloquea la descarga | A / M | Materializado (403); copia local con hash | Bajo |
| R07 | Contribución, horas o actas sin evidencia | M / A | **Materializado**: 4 de 5 sin registro de horas | Alto para la gestión |
| R08 | Entrega fuera de la semana de referencia | A / A | Materializado en E3 (una semana) | Medio |
| R09 | Nombre accesible distinto de la etiqueta visible | M / M | Corregido; revisión manual pendiente | Bajo |
| R10 | Sin responsable de continuidad | M / A | Plan con responsable propuesto (§7.5); sin aceptación formal | Medio |
| R11 | Exposición de marca o metadatos en el material recuperado | M / M | Reducido; licencia del repositorio sin decidir | Medio |
| R12 | Informe incompleto o sin revisión cruzada | A / A | Mitigado por este informe; revisión por área pendiente | Medio |
| R13 | La demo falla en la defensa | M / A | E2E en tres navegadores en cada push; ensayo pendiente | Medio |
| R14 | Presentar una ficha propia como instrumento validado | M / A | Cerrado por I4 (Mini-IP oficial, sin diagnóstico) | Bajo |
| R15 | Capacidad insuficiente con varios establecimientos | M / A | Nuevo en E4: medido y dimensionado (§4.3) | Medio hasta medir en el proveedor |
| R16 | O*NET considera «extensión» el cálculo y las sugerencias | M / A | Nuevo en E4: consulta enviada el 10-12-2026 | Medio |
| R17 | El equipo no domina código generado con asistencia de IA | M / A | Nuevo en E4: ADR, pruebas y documentación por módulo; preparación de la defensa | Medio |

Table: Tabla 33. Registro final de riesgos.

## 6.5 Implicancias éticas y legales

**Datos personales.** La normativa de referencia es la Ley 19.628 [23], vigente, y su reforma por la Ley 21.719 [24]. La Ley 21.855 [25] postergó la vigencia de la reforma al 15-10-2027. Como un piloto en 2027 alcanzaría esa fecha, el diseño se ajustó desde ya a la ley reformada, incluido su régimen para niños, niñas y adolescentes, en concordancia con la Ley 21.430 [26]. La Tabla 34 responde los siete aspectos que exige el enunciado.

| Aspecto (enunciado §5.3) | Respuesta de Orienta |
| --- | --- |
| 1. Datos tratados y finalidad | Alias y hash de contraseña (recuperar el proceso); tramo de edad y versión del aviso (acreditar el consentimiento); respuestas y perfil (mostrarle su perfil); prioridades, guardados y comparación (comparar ofertas); eventos técnicos sin identidad (seguridad). Inventario completo en la DPIA |
| 2. Base de licitud y consentimiento | Consentimiento informado con aviso versionado (`AVISO-2026-12-v1`). Desde 14 años, autorregistro con tramo declarado; menores de 14, solo por invitación del establecimiento que registra la autorización del representante. La institución ve agregados solo si el estudiante lo autoriza, y puede revocarlo |
| 3. Datos que se decidió no recolectar | Nombre, RUT, correo, fecha de nacimiento, género, colegio de origen, datos de salud y ubicación. Ninguno es necesario para comparar dos ofertas; el tramo de edad reemplaza a la fecha de nacimiento |
| 4. Medidas de seguridad | Cifrado AES-256-GCM por respuesta y de respaldos; HTTPS y HSTS en producción; 404 ante recursos ajenos; segundo factor con límite de intentos para el personal; registro de auditoría sin identidad (§4.2) |
| 5. Conservación y eliminación | Supresión inmediata a pedido; retención por inactividad configurable (365 días provisional); lápidas para que una cuenta eliminada no reaparezca al restaurar; respaldos por 30 días |
| 6. Derechos del titular | Acceso y portabilidad: exportación JSON y PDF. Rectificación: edición de respuestas y prioridades. Supresión: confirmación literal. Oposición: revocar el compartir con el establecimiento. Canal para el resto: correo del responsable, pendiente de identidad legal |
| 7. Datos sensibles y de NNA | No se tratan datos sensibles. Los NNA son el público principal: tramo de edad, autorización del representante, agregados k ≥ 10 y ningún acceso de la institución a respuestas o perfiles |

Table: Tabla 34. Tratamiento de datos personales según el enunciado.

**Sesgo, exclusión, accesibilidad y dependencia.**

- *Sesgo:* el perfil proviene de un instrumento sin baremos chilenos. Los inventarios de intereses pueden mostrar diferencias de puntaje entre grupos que no se evaluaron en población chilena, así que usar el perfil para ordenar o filtrar carreras podría reproducir estereotipos. Por eso el sistema no ordena carreras por perfil, no infiere preferencias por género (que tampoco recolecta) y solo sugiere ocupaciones con correspondencias revisadas por dos personas.
- *Exclusión:* quien no tiene dispositivo o conexión queda fuera. El diseño móvil desde 360 px y la ausencia de descargas reducen esa barrera, y el uso en sala con equipos del colegio la reduce más.
- *Accesibilidad:* WCAG 2.1 AA automatizado sin violaciones; la revisión manual está pendiente.
- *Dependencia:* el sistema no reemplaza a la orientación humana; lo dice en pantalla y no entrega veredictos.

**Fundamento profesional.** Las decisiones anteriores aplican los principios 1.2 (evitar daño), 1.4 (ser justo y no discriminar), 1.6 (respetar la privacidad) y 2.9 (diseñar sistemas robustamente seguros) del Código de Ética de la ACM [39].

**Lo que se decidió no hacer y por qué.**

- Ranking, porcentaje de compatibilidad, chat con IA generativa y recomendador automático: aparentan una autoridad que el instrumento no tiene (T5).
- Panel con respuestas individuales: expondría a menores ante su colegio (ADR-004).
- Adaptar los ítems: exige otra licencia y validar el instrumento (T6).
- Habilitar un piloto con estudiantes reales: los gates legales y de validación no están cerrados.

**Licenciamiento de terceros verificado.**

| Recurso | Licencia o condición | Cumplimiento |
| --- | --- | --- |
| O*NET Mini-IP (ítems en español) | CC BY-ND 4.0 [40]: copia sin modificaciones con atribución | Ítems literales, atribución en pantalla y PDF, hash único. Pendiente: confirmar si calcular y sugerir es una «extensión» (consulta del 10-12-2026) |
| Base de ocupaciones O*NET | CC BY 4.0 | Atribución con versión prevista al cargar el snapshot (aún no cargado) |
| Oferta DEMRE 2027 y Decreto U. de C. 2025-158 | Documentos públicos | Fuente, fecha y SHA-256 por dato; confirmar términos de reutilización (LI-3) |
| Django, asgiref, sqlparse, dj-database-url | BSD-3-Clause | Compatible con uso comercial |
| Gunicorn, WhiteNoise | MIT | Compatible |
| cryptography | Apache-2.0 o BSD-3-Clause | Compatible |
| psycopg | LGPL-3.0 | Uso por enlace dinámico sin modificar; compatible |
| Tipografías Roboto y Poppins | SIL Open Font License | Compatible; archivos de licencia en `docs/identidad/fuentes` |
| Playwright, axe-core, Ruff, coverage | Apache-2.0, MPL-2.0, MIT, Apache-2.0 | Solo desarrollo; no se distribuyen |
| Repositorio de Orienta | Sin licencia declarada (todos los derechos reservados, Ley 17.336 [44]) | Decisión de titularidad pendiente (PI-1, PI-3) |

Table: Tabla 35. Licenciamiento de terceros y su cumplimiento.

El inventario de dependencias de ejecución (SBOM CycloneDX, 12 componentes) está en `docs/release/sbom-runtime.cdx.json`, y `pip-audit` no reportó vulnerabilidades conocidas al corte.

**Responsabilidad asumida.** El equipo responde por que el sistema no se use con estudiantes reales mientras no se cumplan cuatro condiciones:

- la revisión legal de la DPIA, del aviso y del contrato con establecimientos;
- la elección de un proveedor con cifrado de tráfico y un análisis de transferencia internacional (Render no tiene región en Sudamérica);
- la prueba de penetración;
- la validación de uso.

Así lo registran los gates G3 y G4 de `docs/release/gates.md`, ambos en NO-GO.

# 7. Operación, mantención y continuidad

## 7.1 Plan de operación

El plan de operación es el runbook `docs/operations/runbook.md`, que se resume aquí. Los responsables se asignan según los roles del curso. **Son propuestas del equipo, pendientes de aceptación individual**: una celda sin aceptación no es un compromiso.

| Rol operativo | Responsabilidad | Titular propuesto (rol del curso) |
| --- | --- | --- |
| Operador de turno | Atender alertas de disponibilidad, cola y respaldos en ≤ 15 min en horario de uso | Lucas Morales (líder de operación) |
| Responsable técnico | Despliegues, rollback, incidentes de severidad 1 y 2 | Benjamín Henríquez (líder técnico) |
| Responsable de datos | Supresiones, incidentes con datos personales, contacto con establecimientos | Mauro Muñoz (líder de datos y seguridad) |
| Custodios de claves (dos personas) | `ORIENTA_PAYLOAD_KEY`, `ORIENTA_BACKUP_KEY`, credenciales de la base | Benjamín Henríquez y Mauro Muñoz |
| Verificación de releases | Correr la CI, la carga y el simulacro antes de cada release | Diego Gutiérrez (líder de calidad) |

Table: Tabla 36. Roles de operación y titulares propuestos.

**Objetivos de servicio.**

| Objetivo | Valor | Cómo se mide |
| --- | --- | --- |
| Disponibilidad | ≥ 99,5 % mensual (3,6 h de presupuesto de error en 30 días) | Monitor externo cada 60 s sobre `/health/ready/` |
| Latencia | p95 ≤ 1 s con 50 sesiones | `medir_carga.py` antes de cada release |
| RPO | ≤ 24 h | Respaldo diario cifrado y verificado; alerta si pasan más de 26 h |
| RTO | ≤ 4 h | Simulacro de restauración trimestral |

Si el presupuesto de error de un mes se agota, se congelan los cambios funcionales y se prioriza la confiabilidad.

**Monitoreo y alertas.** `revisar_alertas` corre cada 5 minutos y notifica a un webhook en cinco casos:

- servicio no listo;
- trabajos en la cola de errores;
- cola atascada más de 15 minutos;
- worker sin latido en 5 minutos;
- respaldo vencido.

`/ops/metrics` expone métricas en formato Prometheus detrás de un token, y desde esta versión cada bloqueo del segundo factor queda como evento `mfa_locked`.

**Respaldos.** `respaldar` hace `pg_dump`, cifra con AES-256-GCM y verifica que el archivo descifra. Corre a diario a las 03:00 y antes de cada despliegue, con copia fuera del proveedor. `restaurar` descifra, restaura en una sola transacción, migra y reaplica las supresiones registradas después del respaldo.

**Incidentes.** Hay tres severidades:

- **Severidad 1:** caída total o sospecha de acceso indebido a datos; respuesta inmediata.
- **Severidad 2:** función principal degradada; respuesta en ≤ 1 h.
- **Severidad 3:** defecto sin impacto en datos; respuesta el siguiente día hábil.

Cada incidente sigue cinco pasos: detectar, contener, comunicar a los establecimientos, corregir y escribir un postmortem sin culpables en un plazo de 5 días hábiles. Un incidente con datos personales se coordina con la asesoría legal según la norma vigente.

## 7.2 Deuda técnica declarada

El esfuerzo de cada ítem es una estimación del equipo con un margen de ±50 %.

| ID | Deuda | Consecuencia si no se paga | Esfuerzo (HH) |
| --- | --- | --- | ---: |
| TD-01 | Sin snapshot O*NET de ocupaciones ni correspondencias curadas | Sugerencias vacías en producción | 16–24 + revisión humana doble |
| TD-02 | Claves en variables de entorno, sin KMS | Una filtración del entorno expone las respuestas | 6–10 (una vez elegido el proveedor) |
| TD-03 | Sin prueba de penetración | Vulnerabilidades no detectadas por pruebas propias | Externo |
| TD-04 | Rendimiento con 200 sesiones sin verificar en el proveedor | Objetivo comercial sin acreditar | 8–12 |
| TD-05 | Latencia base de ≈ 150 ms no explicada por la CPU (§4.3) | Margen de rendimiento desconocido | 6–10 (perfilado de E/S y conexiones) |
| TD-06 | Ruta heredada de la ficha de 12 ítems (`ORIENTA-EXPLORA-1`) | Código que mantener sin usuarios | 4–6 |
| TD-07 | Dos motores de base en paridad (SQLite y PostgreSQL) | Doble costo de CI | 4 (decidir si se retira SQLite) |
| TD-08 | `backups.py` con 54 % de cobertura unitaria | Regresiones de respaldo detectadas tarde | 6 |
| TD-09 | Sin centralización de logs | Diagnóstico lento de incidentes | 8 |
| TD-10 | Inconsistencias documentales (numeración de restricciones; RNF-C02 desactualizado en la matriz) | Confusión de terceros | 2 |

Table: Tabla 37. Deuda técnica declarada.

## 7.3 Mejoras priorizadas

La prioridad sigue un criterio de bloqueo:

- **P1:** bloquea un piloto con estudiantes.
- **P2:** bloquea vender a más de un establecimiento.
- **P3:** mejora sin bloquear.

| ID | Mejora | Prioridad | Esfuerzo (HH) | Dependencia |
| --- | --- | --- | ---: | --- |
| M-01 | Ejecutar la validación de uso (5 participantes, protocolo T1–T5) y corregir lo observado | P1 | 20–30 | Decisión del equipo (#15) |
| M-02 | Revisión legal de DPIA, aviso, términos y contrato con anexo de tratamiento | P1 | Externo | Titularidad (PI-1) y vehículo legal (CT-1) |
| M-03 | Elegir proveedor y región; TLS, KMS (TD-02) y copia externa de respaldos | P1 | 12–20 | BIZ-01 |
| M-04 | Medir la demanda de CPU en el proveedor y verificar 200 sesiones con el cliente en otra máquina | P2 | 8–12 | M-03 |
| M-05 | Prueba de penetración y cierre de hallazgos altos y críticos | P1 | Externo | M-03 |
| M-06 | Cargar O*NET y curar correspondencias con doble revisión (TD-01) | P2 | 16–24 | Respuesta de O*NET (R16) |
| M-07 | Segundo operador instala desde cero y ejecuta el runbook con cronómetro (RNF-P01/P02) | P2 | 4–6 | — |
| M-08 | Revisión manual WCAG con NVDA y Orca; medir INP en campo | P2 | 8 | Piloto |
| M-09 | Chequeo de contraseñas filtradas (SEC-03) | P3 | 4 | — |
| M-10 | Perfilar la latencia base (TD-05) | P3 | 6–10 | — |

Table: Tabla 38. Mejoras priorizadas con esfuerzo estimado.

## 7.4 Documentación de traspaso

| Documento | Contenido | Ubicación |
| --- | --- | --- |
| Manual de instalación | Docker Compose con PostgreSQL y entorno local de desarrollo, paso a paso, con verificación | Anexo F.1; `README.md` |
| Manual de usuario: estudiante | Acceso, cuestionario, prioridades, catálogo, comparación, informe y supresión | Anexo F.2; `docs/E3/Guia_Estudiante.md` |
| Manual de usuario: establecimiento | Alta, cursos, invitaciones, panel y baja | Anexo F.3; `docs/commercial/onboarding_y_soporte.md` |
| Manual de operación | Despliegue, rollback, cola, alertas, respaldo, incidentes, rotación de secretos, retención y baja | `docs/operations/runbook.md` |
| Arquitectura y decisiones | C4, modelo de datos, ADR-001 a 004 | §3.9; `docs/adr/`; `docs/modelos/` |
| Licenciamiento | Terceros, SBOM y pendientes de titularidad | §6.5; `docs/commercial/legal-checklist.md` |
| Notas de versión | `v1.0.0` y `v1.0.1` | `docs/release/notas_v1.0.*.md`; releases de GitHub |

Table: Tabla 39. Documentación de traspaso.

## 7.5 Plan de continuidad

La continuidad después del semestre depende de una decisión que el código no puede tomar: quién es el titular del software y con qué figura legal se opera (PI-1, CT-1). El plan define tres caminos con su responsable y su costo.

| Camino | Condición | Responsable propuesto | Costo | Qué se hace con los datos |
| --- | --- | --- | --- | --- |
| Académico (archivo) | No hay acuerdo de titularidad ni compradores | Coordinación del proyecto | CLP 0 | No hay datos reales; el repositorio se archiva con su release |
| Piloto con 1–3 establecimientos | G3 en GO: legal, proveedor, pentest y validación de uso | Coordinación del proyecto como responsable técnico y del producto, más los titulares de la Tabla 36 | ≈ CLP 111 000–124 000 al mes por establecimiento con soporte (escenario B) | Retención según el contrato; supresión y baja con `dar_baja_institucion` al terminar |
| Comercial | G4 en GO: titularidad, vehículo legal y oferta validada | La persona jurídica que se constituya (CT-1) | Escenario C más legal y contabilidad (sin cotizar) | Según contrato y DPIA aprobada |

Table: Tabla 40. Plan de continuidad.

En los tres caminos, el retiro sigue el mismo procedimiento: baja de establecimientos en seco y luego aplicada, respaldo final cifrado conservado por 30 días, eliminación del volumen de estado y de las claves, y registro en la bitácora. Las claves se custodian por dos personas para que la salida de una no bloquee la restauración. El costo de mantener el sistema operable sin usuarios (camino académico) es cero, porque la CI de un repositorio público es gratuita y la release se puede reconstruir desde el tag.

# 8. Conclusiones y aprendizaje

## 8.1 Cumplimiento de objetivos

| Objetivo | Evidencia | Grado |
| --- | --- | --- |
| OE1 · Recorrido completo y recuperable | E2E 6/6 en tres motores y dos anchos; 25 RF implementados con prueba (§5.5) | Cumplido |
| OE2 · Instrumento lícito, sin diagnóstico | Mini-IP sin modificar con atribución y hash único (I4); aviso de no diagnóstico | Cumplido técnicamente; confirmación de O*NET y validación chilena pendientes |
| OE3 · Catálogo con procedencia | 91 ofertas; 180/180 datos con fuente, unidad y período; faltantes como «sin dato» | Cumplido |
| OE4 · Protección de datos | DPIA, minimización, cifrado, roles, supresión, k ≥ 10, límite de intentos del segundo factor (§4.2, §6.5) | Cumplido en el código; revisión legal pendiente |
| OE5 · Verificación y validación | 183 pruebas, 88,1 % de cobertura, 12 de 21 RNF cumplen y 7 parciales; validación de concepto realizada | **Parcialmente cumplido**: falta la validación de uso |
| OE6 · Operable por terceros | Docker, PostgreSQL, runbook, respaldo probado, costos y manuales | Cumplido; falta la ejecución por un segundo operador |

Table: Tabla 41. Cumplimiento de los objetivos específicos.

El objetivo general se cumple en su parte de construcción, verificación y operabilidad. No se cumple en la parte que exige demostrar que la solución es útil para sus usuarios. El informe no compensa esa falta con otras mediciones.

## 8.2 Análisis crítico del proceso de ingeniería

**Lo que funcionó.**

- **Separar lo medido de lo afirmado.** Desde E3 el equipo adoptó una regla: toda cifra lleva método, entorno y commit. Esa regla detectó y retiró afirmaciones falsas antes de integrarlas: cuatro PR de E4 declaraban como «aprobados» controles que no existían y no pasaban la CI.
- **Probar en la base de producción y en navegadores reales.** Tres defectos (D-01, D-04 y D-05) solo eran visibles en esas capas. Mover la CI a PostgreSQL (I5) fue la decisión de calidad más rentable del semestre.
- **Registrar decisiones como ADR, con alternativas y consecuencias.** Permitió revisar decisiones con evidencia: la cola en la base se mantuvo porque la medición mostró que el volumen esperado cabe con holgura.
- **Usar las ciencias de la ingeniería como herramienta y no como requisito formal.** El análisis criptográfico encontró un defecto real (D-12) y el operacional corrigió el costo de operación (I7).

**Lo que no funcionó.**

- **La validación de uso se postergó hasta quedar fuera de esta entrega.** El plan la ubicaba en S15–16, en paralelo a la construcción; se priorizó cerrar la construcción, y la instancia que más informaría sobre el valor del producto quedó pendiente.
- **La gestión no se registró mientras ocurría.** Solo uno de cinco integrantes registró horas, y las actas de E1 son reconstrucciones retrospectivas. Con eso, la desviación de esfuerzo no se puede calcular y la contribución individual se acredita solo por el repositorio.
- **El calendario se atrasó una semana en E3** y el cierre se concentró en los últimos días, con integraciones grandes y simultáneas.
- **La documentación acumuló inconsistencias** (numeración de restricciones, roles nombrados de forma distinta en distintos documentos) que hubo que reconciliar en este informe.
- **Una parte importante del código y de la documentación de E4 se produjo con asistencia de IA** (Anexo H). Eso aceleró la construcción, pero creó el riesgo R17: que el equipo no domine lo que defiende. Se mitiga con ADR, pruebas legibles y preparación de la defensa, y ese riesgo es responsabilidad del equipo.

## 8.3 Conocimiento y tecnología adquiridos de manera autónoma

| Conocimiento o tecnología | Cómo se adquirió | Evaluación de la estrategia |
| --- | --- | --- |
| Ley 21.719 y su postergación por la Ley 21.855; régimen de NNA | Lectura del texto en la Biblioteca del Congreso y contraste con la versión de E1 | Eficaz, pero frágil: la fecha de vigencia cambió durante el semestre (de 01-12-2026 a 15-10-2027), lo que obliga a revisar la norma en cada entrega y no darla por sabida |
| AES-GCM con datos asociados; TOTP | NIST SP 800-38D, RFC 6238 y documentación de `cryptography`; pruebas negativas (cambiar la AAD, reutilizar el código) | Muy eficaz: probar que el ataque falla enseñó más que probar que el cifrado funciona |
| OWASP ASVS 5.0 | Autoevaluación por capítulo contra el código | Eficaz para encontrar brechas; insuficiente como garantía sin auditoría externa |
| PostgreSQL: `SKIP LOCKED`, restauración, compatibilidad de versiones | Documentación y fallas reales de la CI (D-05, D-08) | Eficaz: los errores de la CI fueron el mejor material de estudio |
| Leyes operacionales de colas | Bibliografía clásica [31]–[33] y medición propia | Eficaz: el modelo se contrastó con datos y su error se cuantificó (15–17 %) |
| Licencias de contenido (CC BY-ND, Developer License de O*NET) | Lectura de las licencias y consulta formal a O*NET | Parcial: algunas preguntas solo las responde el titular |
| Pruebas en tres motores de navegador | Playwright y axe en la CI | Eficaz: hizo reproducible lo que antes era manual |

Table: Tabla 42. Conocimiento adquirido y evaluación de la estrategia de aprendizaje.

## 8.4 Qué haríamos distinto

1. **Validar con usuarios en S12–13, sobre el primer recorrido navegable**, aunque fuera parcial, y no dejarlo para el cierre. Una prueba con cinco personas cuesta menos de 30 HH y es la evidencia de mayor valor.
2. **Registrar horas y actas semanalmente**, con una plantilla de cinco minutos al cierre de cada reunión, rotando quién la escribe.
3. **Fijar el instrumento y su licencia antes de escribir el código de puntuación.** El cambio de la ficha propia al Mini-IP (I4) rehízo requisitos y pruebas.
4. **Correr la CI sobre la base de producción desde el primer commit.** Habría adelantado D-04 y D-05 en semanas.
5. **Exigir la CI en verde antes de abrir una PR y asignar un revisor por PR**, para que ninguna integración dependa de una sola persona al final.
6. **Mantener un único documento de identificadores** (RF, RNF, RC, roles) para que no diverjan entre entregas.

# Referencias

[1] ABET Engineering Accreditation Commission, *Criteria for Accrediting Engineering Programs, 2025–2026*, sección «Definitions: Engineering Design». Baltimore, MD, EE. UU.: ABET, 2024. [En línea]. Disponible: https://www.abet.org/accreditation/accreditation-criteria/criteria-for-accrediting-engineering-programs-2025-2026/

[2] DIICC, Universidad de Concepción, *Proyecto Informático: Guía del Proyecto Semestral*. Concepción, Chile, 2026.

[3] DIICC, Universidad de Concepción, *Proyecto Informático: Rúbricas del Proyecto Semestral*. Concepción, Chile, 2026.

[4] Grupo 9, *Orienta: especificación de requisitos IEEE 830, versión 1.8 (E1)*. Concepción, 8 oct. 2026. `docs/fuentes/SRS_E1_original.pdf`.

[5] Grupo 9, *Orienta: dossier completo E2 (revisión preliminar de diseño)*. Concepción, 26 oct. 2026. `docs/antecedentes/Dossier_E2_Completo.md`.

[6] Grupo 9, *Orienta: especificación de requisitos, versiones 2.0 (E3) y 3.0 (E4)*. Concepción, 16 nov. y 10 dic. 2026. `docs/E3/SRS_IEEE830_E3.md`, `docs/E4/SRS_v3_Final.md`.

[7] Ministerio de Educación de Chile, *Taller de Orientación: decisión vocacional y proyecto de vida*. Currículum Nacional. [En línea]. Disponible: https://www.curriculumnacional.cl/recursos/taller-orientacion-decision-vocacional-proyecto-vida

[8] Ministerio de Educación de Chile, *Decreto 8144*, art. 8. Biblioteca del Congreso Nacional, versión del 9 ene. 2006. [En línea]. Disponible: https://www.bcn.cl/leychile/Navegar?idNorma=19462

[9] Subsecretaría de Educación Superior, Sistema de Acceso, *Oferta definitiva de carreras, Admisión 2027*, pp. 294–300, 30 oct. 2026. [En línea]. Disponible: https://acceso.mineduc.cl/

[10] Ministerio de Educación de Chile, «Conectividad para la Educación» y «Aulas Conectadas». Ayuda Mineduc. [En línea]. Disponible: https://www.ayudamineduc.cl/

[11] Subsecretaría de Educación Superior, SIES, «Informe de retención de primer año, cohorte 2025», 31 ago. 2026. [En línea]. Disponible: https://educacionsuperior.mineduc.cl/

[12] Universidad de Concepción, *Decreto U. de C. N.º 2025-158: aranceles de carreras de pregrado 2026*. [En línea]. Disponible: https://documentos.udec.cl/

[13] Universidad de Concepción, «Admisión UdeC: fichas de carreras». [En línea]. Disponible: https://admision.udec.cl/ (consulta: 16 nov. y 10 dic. 2026).

[14] Ministerio de Educación de Chile, «MiFuturo: empleabilidad e ingresos». [En línea]. Disponible: https://educacionsuperior.mineduc.cl/empleabilidad-e-ingresos/

[15] ChileAtiende, «Define qué estudiar y dónde hacerlo». [En línea]. Disponible: https://www.chileatiende.gob.cl/

[16] Edumetrics, «Vocation One». [En línea]. Disponible: https://www.edumetrics.cl/vocation-one (consulta: 8 oct. 2026).

[17] J. Rounds, C. Wee, M. Cao, C. Song y P. Lewis, *Development of an O\*NET Mini Interest Profiler (Mini-IP) for Mobile Devices: Psychometric Characteristics*. Raleigh, NC, EE. UU.: National Center for O\*NET Development, mar. 2016.

[18] National Center for O\*NET Development, «Mi Próximo Paso: perfil de intereses». [En línea]. Disponible: https://www.miproximopaso.org/explore/ip

[19] J. L. Holland, *Making Vocational Choices: A Theory of Vocational Personalities and Work Environments*, 3.ª ed. Odessa, FL, EE. UU.: Psychological Assessment Resources, 1997.

[20] J. Rounds, R. Su, P. Lewis y D. Rivkin, *O\*NET Interest Profiler Short Form Psychometric Characteristics: Summary*. Raleigh, NC, EE. UU.: National Center for O\*NET Development, feb. 2010.

[21] Carrasco, Zúñiga y Asún, «Diseño y validación inicial del TIPOV», *Psykhe*, vol. 30, n.º 1, 2021. doi: 10.7764/psykhe.2018.22221.

[22] National Center for O\*NET Development, *Linking Client Assessment Profiles to O\*NET Occupational Profiles Within the O\*NET Interest Profiler Short Form and Mini Interest Profiler (Mini-IP)*. Raleigh, NC, EE. UU. [En línea]. Disponible: https://www.onetcenter.org/dl_files/Mini-IP_Linking.pdf

[23] República de Chile, *Ley 19.628 sobre protección de la vida privada*. Biblioteca del Congreso Nacional. [En línea]. Disponible: https://www.bcn.cl/leychile/Navegar?idNorma=141599

[24] República de Chile, *Ley 21.719 que regula la protección y el tratamiento de los datos personales*. Biblioteca del Congreso Nacional. [En línea]. Disponible: https://www.bcn.cl/leychile/Navegar?idNorma=1209272

[25] República de Chile, *Ley 21.855*, Diario Oficial, 23 nov. 2026 (posterga la vigencia de la Ley 21.719 al 15 oct. 2027).

[26] República de Chile, *Ley 21.430 sobre garantías y protección integral de los derechos de la niñez y adolescencia*, 2022.

[27] M. Dworkin, *Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC*, NIST SP 800-38D. Gaithersburg, MD, EE. UU.: NIST, nov. 2007.

[28] D. M'Raihi, S. Machani, M. Pei y J. Rydell, *TOTP: Time-Based One-Time Password Algorithm*, RFC 6238. IETF, may. 2011.

[29] H. Krawczyk, M. Bellare y R. Canetti, *HMAC: Keyed-Hashing for Message Authentication*, RFC 2104. IETF, feb. 1997.

[30] R. Elmasri y S. B. Navathe, *Fundamentals of Database Systems*, 7.ª ed. Boston, MA, EE. UU.: Pearson, 2016, caps. 14–15.

[31] J. D. C. Little, «A proof for the queuing formula: L = λW», *Operations Research*, vol. 9, n.º 3, pp. 383–387, 1961.

[32] P. J. Denning y J. P. Buzen, «The operational analysis of queueing network models», *ACM Computing Surveys*, vol. 10, n.º 3, pp. 225–261, 1978.

[33] E. D. Lazowska, J. Zahorjan, G. S. Graham y K. C. Sevcik, *Quantitative System Performance: Computer System Analysis Using Queueing Network Models*. Englewood Cliffs, NJ, EE. UU.: Prentice-Hall, 1984.

[34] L. Sweeney, «k-anonymity: a model for protecting privacy», *International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems*, vol. 10, n.º 5, pp. 557–570, 2002.

[35] OWASP Foundation, *Application Security Verification Standard 5.0*, 2025. [En línea]. Disponible: https://owasp.org/www-project-application-security-verification-standard/

[36] W3C, *Web Content Accessibility Guidelines (WCAG) 2.1* (2018) y *2.2* (2023). [En línea]. Disponible: https://www.w3.org/TR/WCAG22/

[37] S. Brown, «The C4 model for visualising software architecture». [En línea]. Disponible: https://c4model.com/

[38] M. Nygard, «Documenting Architecture Decisions», 15 nov. 2011. [En línea]. Disponible: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions

[39] Association for Computing Machinery, *ACM Code of Ethics and Professional Conduct*, 2018. [En línea]. Disponible: https://www.acm.org/code-of-ethics

[40] National Center for O\*NET Development, «O\*NET Career Exploration Tools: license», y Creative Commons, «Atribución-SinDerivadas 4.0 Internacional (CC BY-ND 4.0)». [En línea]. Disponible: https://www.onetcenter.org/license_tools.html y https://creativecommons.org/licenses/by-nd/4.0/

[41] Render, «Pricing». [En línea]. Disponible: https://render.com/pricing (consulta: 10 dic. 2026).

[42] Banco Central de Chile, «Tipos de cambio y paridades de monedas extranjeras», *Diario Oficial*, n.º 44.618, 7 dic. 2026 (dólar observado: CLP 1 035,90).

[43] P. A. Grassi *et al.*, *Digital Identity Guidelines: Authentication and Lifecycle Management*, NIST SP 800-63B, §5.2.2. Gaithersburg, MD, EE. UU.: NIST, 2017.

[44] República de Chile, *Ley 17.336 sobre propiedad intelectual*.

[45] Google, «Web Vitals». web.dev. [En línea]. Disponible: https://web.dev/articles/vitals

[46] Dirección del Trabajo, «Jornada ordinaria de 42 horas desde el 26 de abril de 2026». [En línea]. Disponible: https://www.dt.gob.cl/

[47] Universidad de Concepción, Admisión UdeC, «Ingeniería Civil Informática: ingreso promedio al 4.º año (fuente MiFuturo)». [En línea]. Disponible: https://admision.udec.cl/ingenieria-civil-informatica/

# Anexos

## Anexo A · Correspondencia con la definición ABET

La rúbrica R4-C12 [3] pide una tabla de correspondencia con la definición ABET (anexo F.2 del enunciado). En la versión del enunciado disponible para el equipo no aparece un anexo con ese número. Por eso la tabla usa la definición vigente de **diseño de ingeniería** de los criterios ABET 2025–2026 [1], que es la que estructura las siete actividades del enunciado (§4.1 de la guía). La definición se parafrasea por elementos y cada uno se localiza en el informe.

| Elemento de la definición ABET de diseño de ingeniería | Dónde se evidencia en este informe |
| --- | --- |
| Proceso para concebir un sistema, componente o proceso que satisface necesidades y especificaciones deseadas | §1.3 (objetivos), §3.1–3.2 (especificación), §3.9 (sistema) |
| … dentro de restricciones | §3.4 (9 restricciones con métrica y alternativa descartada) |
| Proceso iterativo | §3.7 (7 iteraciones, 5 con los cuatro elementos exigidos), Anexo C |
| Proceso creativo y de toma de decisiones | §3.5–3.6 (tres alternativas, matriz ponderada, descarte fundamentado) |
| Aplica ciencias básicas, matemática y ciencias de la ingeniería para convertir recursos en soluciones | §4.1–4.4 (normalización, criptografía, teoría de colas, estadística y privacidad estadística) |
| Identificar oportunidades | §2.1–2.4 (problema, evidencia, partes interesadas, estado del arte) |
| Desarrollar requisitos | §3.1–3.3 (RF, RNF y su evolución) |
| Realizar análisis y síntesis | §4.1, §4.3 (análisis); §3.9 (síntesis en la arquitectura) |
| Generar múltiples soluciones | §3.5 (ALT-1, ALT-2, ALT-3 al mismo nivel de detalle) |
| Evaluar las soluciones frente a los requisitos | §3.6 (criterios derivados de requisitos y restricciones; sensibilidad) |
| Considerar riesgos | §6.4 y Anexo D (17 riesgos con probabilidad, impacto, estado y residual) |
| Asumir intercambios (trade-offs) | §3.8 (8 intercambios en la forma exigida) |
| Obtener una solución de alta calidad en las circunstancias dadas | §5 (verificación y validación), §8.1 (cumplimiento de objetivos) |
| Restricciones ilustrativas de ABET: accesibilidad, costo, interoperabilidad, consideraciones legales, mantenibilidad, regulación, calendario, estándares, sustentabilidad, usabilidad | §3.4: RC-05, RC-01, RC-07, RC-03, RC-06, RC-03 (Leyes 19.628/21.719/21.430), RC-02, RC-05 (WCAG, C4), RC-08, RC-04 |

Table: Tabla A.1. Correspondencia entre la definición ABET de diseño de ingeniería y el informe.

La rúbrica numera sus indicadores (KPI) según los siete resultados de aprendizaje ABET. La Tabla A.2 los localiza.

| Resultado ABET (KPI de la rúbrica) | Criterio R4 | Ubicación |
| --- | --- | --- |
| 1 · Resolver problemas complejos de ingeniería (KPI 1.1 problema, 1.2 matemática y ciencias, 1.3 implementación) | C1, C5, C6 | §2, §4.1–4.4, §3.9 y §4.5–4.7 |
| 2 · Diseñar soluciones considerando salud, seguridad, bienestar y factores globales, culturales, sociales, ambientales y económicos (KPI 2.1–2.3) | C1–C4, C8, C10 | §2.5, §3, §6.1–6.3, §7 |
| 3 · Comunicar eficazmente (KPI 3.1–3.3) | C12 | Resumen ejecutivo para audiencia no técnica; estructura del enunciado; figuras y tablas numeradas; referencias IEEE |
| 4 · Responsabilidad ética y profesional (KPI 4.1–4.3) | C1, C9, C10 | §2.5, §6.5, §7.5 |
| 5 · Trabajo en equipo y liderazgo (KPI 5.1–5.3) | R6 (coevaluación) | Anexo G |
| 6 · Experimentar, analizar e interpretar datos con juicio de ingeniería (KPI 6.1–6.3) | C3, C4, C7 | §3.6 (sensibilidad), §4.3 (mediciones), §5, §5.7 |
| 7 · Adquirir y aplicar conocimiento nuevo (KPI 7.1–7.2) | C11 | §8.3 |

Table: Tabla A.2. Resultados ABET, criterios de la rúbrica y ubicación.

## Anexo B · Siete artefactos de diseño

La ausencia total de alguno de estos artefactos reprueba el proyecto (§7.2 del enunciado). La tabla indica dónde está cada uno en este informe y en el repositorio.

| # | Actividad | Artefacto exigido | En este informe | En el repositorio |
| --- | --- | --- | --- | --- |
| 1 | Identificación de la oportunidad | Caso del problema con datos y fuentes; mapa de partes interesadas | §2.1–2.3, Tablas 3–4, Figura 1 | `docs/E3/Fuentes_Publicas.md`, `evidencia/encuestas_reanalisis.json` |
| 2 | Formulación de requisitos | Especificación con priorización | §3.1–3.3, Tablas 7–9 | `docs/E4/SRS_v3_Final.md` |
| 3 | Análisis y síntesis | Modelos y diagramas formales; memoria de cálculos | §3.9 (Figuras 3–7), §4.1–4.3 (Tablas 16–19) | `docs/modelos/`, `evidencia/demanda_cpu_*.json` |
| 4 | Generación de soluciones | Tres alternativas comparables | §3.5, Tabla 11 | `docs/antecedentes/Dossier_E2_Completo.md` |
| 5 | Evaluación frente a requisitos | Matriz ponderada con pesos justificados | §3.6, Tabla 12, Figura 2 | `docs/antecedentes/Matriz_Decision_E2.csv`, `evidencia/sensibilidad_*.json` |
| 6 | Consideración de riesgos | Registro de riesgos actualizado | §6.4, Anexo D | `docs/E4/gestion/Matriz_Riesgos.md` |
| 7 | Asunción de intercambios | Al menos tres intercambios en la forma exigida | §3.8, Tabla 14 | `docs/adr/` |

Table: Tabla B.1. Localización de los siete artefactos de diseño.

## Anexo C · Bitácora de decisiones de diseño

| Fecha | Decisión | Disparador | Alternativas descartadas | Registro |
| --- | --- | --- | --- | --- |
| 17-09-2026 | MVP acotado a intereses, prioridades y comparación | Reunión C-02 (factibilidad) | Catálogo nacional, app nativa, IA generativa | SRS E1 §1.2, minuta C-02 |
| 01-10-2026 | MoSCoW: Must RF-01 a RF-11; panel y ranking como *Won't* | Reunión C-04 | Ranking global; panel de terceros | SRS E1 §9.1 |
| 26-10-2026 | Arquitectura ALT-1 (monolito integrado) | Matriz ponderada E2 | ALT-2, ALT-3 | Dossier E2 §4 |
| 26-10-2026 | Seguir con instrumento técnico sintético hasta cerrar la licencia | Licencia O*NET sin verificar | Usar ítems reales sin licencia | Dossier E2 §2.6 |
| 16-11-2026 | I1 · Modelo relacional en vez de JSON por proceso | Observación docente C3 | JSON con validación en la aplicación; microservicios | Respuesta docente E3 |
| 16-11-2026 | I2 · Procedencia por dato; faltante ≠ 0 | R01 materializado | Estimar o etiquetar todo como 2027 | Ídem |
| 16-11-2026 | I3 · `Referrer-Policy: same-origin` | E2E 403 | Desactivar CSRF | Ídem |
| 07-12-2026 | I4 · Mini-IP oficial sin modificar (SCI-01) | R14; instrumento sin evidencia | Ficha propia; Short Form; producto comercial | `docs/science/instrument.md` |
| 10-12-2026 | I5 · PostgreSQL 17 y entornos que fallan cerrados | R04; cola durable; varios establecimientos | SQLite con respaldos; settings por archivo | ADR-001 |
| 10-12-2026 | Cola durable en la base; PDF individual síncrono | ENG-03 | Celery con Redis; cola en memoria | ADR-002 |
| 10-12-2026 | I6 · Sugerencias desde el perfil persistido | Perfiles no comparables; D-02 | Entrada manual para todos; eliminarla | ADR-003 |
| 10-12-2026 | Tenant lógico por establecimiento con k ≥ 10 | Venta B2B con menores | Base por establecimiento; avance individual visible | ADR-004 |
| 10-12-2026 | Validación de uso pendiente en esta entrega | Decisión del coordinador | Integrar registros no revisados por el equipo | Issue #15 |
| 10-12-2026 | Release técnica `v1.0.0`: GO con datos sintéticos; G3 y G4 en NO-GO | Evidencia de la CI y de las mediciones | Lanzar con datos reales | `docs/release/gates.md` |
| 10-12-2026 | Release `v1.0.1` (duraciones 89/91, consulta O*NET) | Cierre de la Fase 0 | — | `docs/release/notas_v1.0.1.md` |
| 10-12-2026 | I7 · Instancia web de 1 vCPU; 3 instancias para 200 sesiones | Demanda de CPU medida | Instancia de 0,5 vCPU | §4.3 |
| 10-12-2026 | Límite de intentos del segundo factor | Defecto D-12 hallado en CI-2 | Mantener sin límite; captcha | Commit `f087491` |

Table: Tabla C.1. Bitácora fechada de decisiones de diseño.

## Anexo D · Registro de riesgos

La probabilidad y el impacto son juicios ordinales del equipo, no frecuencias observadas. La condición de activación indica qué observación convierte el riesgo en un incidente que gestionar.

| ID | Categoría | Riesgo | Condición de activación | Mitigación aplicada | Historia | Dueño (rol) |
| --- | --- | --- | --- | --- | --- | --- |
| R01 | Datos | Catálogo mezcla períodos o publica un atributo sin ciclo | Un dato sin período o con año distinto al de la oferta | Procedencia por dato; faltante explícito; lotes revertibles | E1 → materializado en E3 → mitigado en E4 | Datos |
| R02 | Validación | Sin sesiones de uso con personas externas | Sin resultados de T4 al cierre de la construcción | Protocolo listo; gate G3 cerrado | E1 → abierto en E3 y E4 | Calidad / gestión |
| R03 | Legal y ética | Datos de menores sin protocolo ni entorno cerrado | Cualquier carga de datos reales antes de G3 | Demo sintética; DPIA; tramo y autorización; gates | E1 → mitigado en el código en E4 | Datos y seguridad |
| R04 | Técnica | La base no soporta la concurrencia | p95 > 1 s o bloqueos con 50 sesiones | Migración a PostgreSQL | E2 → cerrado en E4 | Técnico |
| R05 | Seguridad | Formulario legítimo rechazado por CSRF | 403 en E2E | Política `same-origin`; prueba negativa | Materializado y cerrado en E3 | Técnico / calidad |
| R06 | Terceros | Fuente oficial bloquea o cambia | 403 o cambio de hash | Copia local con SHA-256; sin red en la demo | Materializado en E3; mitigado | Operación / datos |
| R07 | Equipo | Contribución, horas o actas sin evidencia | Cierre sin registro por integrante | Plantillas; registro individual | Materializado en E4 (4 de 5 sin registro) | Gestión |
| R08 | Calendario | Entrega fuera de la semana de referencia | Corte posterior a la semana del hito | Recorte de Could/Won't; reserva | Materializado en E3 | Gestión |
| R09 | Accesibilidad | Nombre accesible distinto de la etiqueta | Hallazgo de axe | Texto visible en `aria-label` | Materializado y cerrado en E3 | Calidad |
| R10 | Continuidad | Sin responsable después del semestre | Fin del semestre sin acuerdo | Plan de tres caminos (§7.5) | E1 → abierto | Operación |
| R11 | Derechos | Material recuperado expone marca o metadatos | Publicación de activos de terceros | Exclusión de duplicados; inventario | E4 → reducido | Gestión |
| R12 | Informe | Capítulos sin evidencia o sin revisión | Criterio R4 sin evidencia localizable | Matriz R4; este informe | E4 → mitigado | Gestión |
| R13 | Defensa | La demo falla o la opera una sola persona | Falla en el ensayo | E2E en cada push; entorno local de respaldo | E4 → abierto (ensayo pendiente) | Todos |
| R14 | Instrumento | Ficha propia presentada como instrumento validado | Texto prescriptivo o puntaje sin licencia | Mini-IP oficial; aviso de no diagnóstico | E4 → cerrado | Ciencias |
| R15 | Capacidad | Rendimiento insuficiente con varios establecimientos | p95 > 1,5 s con 200 sesiones | Medición de demanda y dimensionamiento | Nuevo en E4 | Técnico / operación |
| R16 | Licencia | O*NET exige la Developer License para calcular y sugerir | Respuesta de O*NET en ese sentido | Consulta formal enviada | Nuevo en E4 | Gestión |
| R17 | Equipo | El equipo no domina código generado con IA | Preguntas de la comisión sin respuesta fundada | ADR, pruebas legibles, preparación de la defensa por área | Nuevo en E4 | Todos |

Table: Tabla D.1. Registro de riesgos con condición de activación e historia.

El registro de restricciones completo es la Tabla 10 (§3.4).

## Anexo E · Instrumentos y datos de validación

**E.1 Cuestionario de concepto (E1, mayo de 2026).** La primera pregunta, obligatoria, pedía el consentimiento voluntario. Las respuestas individuales desidentificadas están en el apéndice A del SRS E1, y el reanálisis en `evidencia/encuestas_reanalisis.json`.

| Ítem (estudiantes) | Afirmación | 1 | 2 | 3 | 4 | 5 | 4–5 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4 | Siento que aún no sé qué carrera quiero estudiar | 49 | 37 | 25 | 22 | 23 | 45 (28,8 %) |
| Q5 | Tengo varias carreras en mente, pero ninguna me convence del todo | 45 | 41 | 20 | 23 | 27 | 50 (32,1 %) |
| Q6 | Siento que estoy decidiendo a ciegas sobre mi futuro | 57 | 32 | 24 | 20 | 23 | 43 (27,6 %) |
| Q7 | Tengo miedo de equivocarme al elegir carrera | 27 | 15 | 32 | 21 | 61 | 82 (52,6 %) |
| Q8 | Siento que no me conozco lo suficiente para saber qué carrera me conviene | 57 | 23 | 35 | 20 | 21 | 41 (26,3 %) |
| Q9 | El colegio me ha entregado suficientes herramientas de orientación vocacional | 18 | 34 | 57 | 25 | 22 | 47 (30,1 %); en desacuerdo 1–2: 52 (33,3 %) |

Table: Tabla E.1. Frecuencias del cuestionario de estudiantes (n = 156; escala 1 = muy en desacuerdo, 5 = muy de acuerdo).

Además, en Q10 (selección múltiple), 111/156 conversa con su familia y 110/156 investiga en internet. En Q11, 66/156 no ha hecho un test vocacional. Entre los apoderados (n = 36), 31 conversan en familia y 28 marcaron 4–5 ante la afirmación de que desearían una herramienta escolar más personalizada.

**E.2 Protocolo de validación de uso (diseñado, no ejecutado en esta entrega).** El protocolo completo está en `docs/E4/validacion.md`. Lo resume la Tabla E.2.

| Elemento | Definición |
| --- | --- |
| Participantes | Mínimo 5 adultos externos al equipo, que correspondan al perfil de transición escolar; identificador anónimo P01, P02, … |
| Consentimiento | Explicación del objetivo, la voluntariedad, el anonimato y el uso exclusivo de los datos; aceptación registrada antes de comenzar |
| Tareas | T1 identificar prioridades; T2 configurar preferencias; T3 buscar y guardar Informática (13073) y Medicina (13086); T4 comparar ambas y explicar diferencias y faltantes (tarea principal); T5 recuperar la sesión y localizar la eliminación de la cuenta |
| Registro por tarea | `participant_id`, perfil, mayor de 18, consentimiento, dispositivo, tarea, completada, ayuda, segundos, errores, comprensión correcta, comentario |
| Regla de decisión | RNF-U02 se cumple si al menos 4 de 5 participantes completan T4 sin ayuda y con comprensión correcta |
| Análisis | Tasa de éxito sin ayuda por tarea, tiempos y errores; dificultades clasificadas por severidad con el cambio propuesto |

Table: Tabla E.2. Protocolo de validación de uso.

**E.3 Encuesta a compradores potenciales (BIZ-02).** Diez respuestas con consentimiento, registradas por correo, cuyos microdatos no están en el repositorio. El resumen está en `docs/commercial/offer.md` y en la Tabla 25.

## Anexo F · Manuales

**F.1 Manual de instalación.**

*Con Docker y PostgreSQL (recomendado para piloto o producción).* Requiere Docker con Compose.

1. Copiar la plantilla de entorno con `cp .env.example .env` y completar los secretos siguiendo sus comentarios: `DJANGO_SECRET_KEY` de 50 caracteres o más, `ORIENTA_PAYLOAD_KEY` de 32 bytes en base64url, `ORIENTA_BACKUP_KEY`, `DJANGO_ALLOWED_HOSTS` y `DATABASE_URL`.
2. Levantar la base: `docker compose up --build -d db`.
3. Publicar la versión, que migra e importa el catálogo de forma idempotente: `docker compose run --rm web release`.
4. Levantar la aplicación y el worker: `docker compose up -d web worker`. La aplicación queda en `http://localhost:8000/acceso/`.
5. Verificar con `curl -fsS http://localhost:8000/health/ready/` (debe responder `ready`) y `docker compose run --rm web manage revisar_alertas` (debe responder «Sin alertas»).
6. Opcionalmente, dar de alta un establecimiento de prueba: `docker compose run --rm web manage crear_institucion demo "Colegio Demo" --cupos 50 --url-base http://localhost:8000`.

En producción, la aplicación va detrás del proxy TLS del proveedor con `DJANGO_SECURE_SSL_REDIRECT=true` y `DJANGO_BEHIND_TLS_PROXY=true`.

*Entorno local de desarrollo.* Requiere Python 3.13.

1. Crear el entorno virtual: `python3 -m venv .venv`.
2. Instalar las dependencias fijadas: `.venv/bin/pip install -r requirements-lock.txt`.
3. Generar las claves locales fuera de Git: `.venv/bin/python herramientas/inicializar.py`.
4. Crear el esquema: `.venv/bin/python manage.py migrate --noinput`.
5. Importar el catálogo: `.venv/bin/python herramientas/importar_catalogo.py data/catalogo_udec_2027.json --aplicar`.
6. Cargar aranceles y duraciones: `.venv/bin/python herramientas/enriquecer_catalogo.py --aplicar`.
7. Iniciar el servidor: `.venv/bin/gunicorn orienta.wsgi:application --bind 127.0.0.1:19039`.

La aplicación queda en `http://127.0.0.1:19039/acceso/`. Usar solo datos de prueba.

*Verificación posterior a la instalación.*

- Correr la suite con `.venv/bin/python manage.py test tests` (183 pruebas, todas deben pasar).
- Correr el recorrido de punta a punta con `herramientas/e2e_navegadores.py --navegadores chromium`.

**F.2 Manual de usuario: estudiante.**

1. En `/acceso/`, crear una cuenta con un alias (no tu nombre) y una contraseña de al menos 12 caracteres, declarar tu tramo de edad y aceptar el aviso de privacidad. Si tienes menos de 14 años, tu establecimiento debe invitarte.
2. En «Intereses», responder las 30 preguntas indicando cuánto te gustaría cada actividad. Puedes guardar a medias y seguir después. Al completar verás tu perfil en seis dimensiones; no es un diagnóstico.
3. En «Prioridades», marcar qué tan importante es para ti la ubicación, la duración y el arancel.
4. En «Catálogo», buscar por nombre, código o campus. En cada ficha verás la fuente y el período de cada dato y qué dato falta. Guarda las ofertas que te interesen.
5. En «Comparar», elegir dos ofertas distintas. Verás las diferencias que se pueden comparar y tus prioridades resaltadas; Orienta no elige por ti.
6. Desde el inicio puedes descargar tu informe PDF, exportar tus datos, decidir si compartes tu avance con tu establecimiento y eliminar tu cuenta escribiendo la confirmación.

**F.3 Manual de usuario: establecimiento.**

1. El operador crea el establecimiento con un cupo de estudiantes y entrega un enlace de un solo uso a la administración.
2. La administración crea su cuenta desde el enlace y configura el segundo factor con una aplicación autenticadora (código de 6 dígitos).
3. En el panel, crear los cursos (nombre y año) y generar los enlaces de invitación. Para estudiantes menores de 14 años, registrar en la invitación que el representante autorizó.
4. Distribuir los enlaces. Cada uno sirve una sola vez y caduca.
5. El panel muestra, por curso, cuántos estudiantes completaron cada etapa, solo entre quienes autorizaron compartir y solo si son al menos 10. El reporte CSV se genera por la cola y se descarga con un enlace que dura 15 minutos.
6. Al terminar el contrato, el operador ejecuta la baja: primero en seco y luego aplicada. La baja elimina cursos, invitaciones, membresías y cuentas invitadas.

## Anexo G · Gestión del equipo y liderazgo compartido

**Roles (E1).** Jorge Slimming fue jefe de proyecto y Product Owner, Benjamín Henríquez líder técnico, Diego Gutiérrez líder de calidad, Mauro Muñoz líder de datos y seguridad, y Lucas Morales líder de operación. En E4 la coordinación del cierre técnico y de la integración la asumió Benjamín Henríquez, y la del cierre documental de ACA-01/04/05/06, Jorge Slimming.

**Conducción de reuniones.** En la etapa E1, cada integrante condujo una de las cinco reuniones de seguimiento:

- C-01 (10-09): Jorge.
- C-02 (17-09): Benjamín.
- C-03 (24-09): Mauro.
- C-04 (01-10): Diego.
- C-05 (07-10): Lucas.

Las minutas son reconstrucciones retrospectivas ratificadas por el equipo (SRS E1, anexo C), no actas firmadas al momento. El enunciado exige al menos dos conducciones por integrante, con acta. Esa exigencia **no está acreditada** para el período posterior a E1, y se declara.

**Exposiciones.** E2 y E3 se prepararon con guiones de cinco voces (`docs/antecedentes/Guion_E2_Equipo.md`, `docs/E3/Guion_Oral_10_Minutos.md`). El ensayo de la defensa E5 tiene acta en plantilla y está pendiente.

**Registro de horas.** Ver Tabla 30. Solo un integrante registró horas.

**Contribución verificable en el repositorio.** Desde su creación el 16-11-2026 hasta el commit `f087491`, `orienta-proyecto` tiene 116 commits, 36 de ellos merges. Los 80 restantes se distribuyen así por autor:

- Claude, asistente de IA usado en sesiones a pedido del coordinador: 31.
- Diego (`Guti`): 16.
- Jorge (`Jorsh Slimming`): 12.
- Benjamín (dos identidades de Git): 8.
- Lucas (`Falling-Bridge`): 7.
- Mauro (`mauromg18`): 6.

El número de commits no mide esfuerzo ni calidad. Se informa como evidencia objetiva para la coevaluación (R6), junto con las PR (#22–#46) y los issues con su historial.

## Anexo H · Declaración de uso de inteligencia artificial generativa

| Herramienta | Componente | Propósito | Revisión humana |
| --- | --- | --- | --- |
| Claude (Anthropic), vía Claude Code, operado por el coordinador | Código de E4: entornos, privacidad y seguridad, operación, panel institucional, correcciones de las PR #31–#34, límite de intentos del segundo factor | Generación y refactorización de código y pruebas; diagnóstico de fallas de la CI | Cada cambio pasó por la CI obligatoria; revisión independiente por área pendiente |
| Claude (Anthropic) | Documentación de E4: SRS v3.0, ADR-001 a 004, DPIA, matriz ASVS, runbook, gates, este informe v3.0 | Redacción y edición a partir del código y de mediciones ejecutadas | Revisión del coordinador; revisión por área pendiente |
| Claude (Anthropic) | Mediciones y figuras: `demanda_cpu.py`, `figuras_informe.py`, `sensibilidad_matriz.py` | Escribir los programas de medición y de gráficos | Resultados reproducibles con los comandos indicados |
| Agente de código en OpenCode | Paquete E4 de gestión (ACA-01/04/05/06) y borrador 1.0 del informe | Recuperación del paquete E2, hashes, plantillas de gestión | Responsable de ACA-01/04/05/06 |
| Asistentes de IA (E3) | Paquete E3 | Ver `docs/E3/Declaracion_IA_Licencias.md` | Ver la declaración E3 |

Table: Tabla H.1. Declaración de uso de IA generativa.

**Qué no se generó.** No se generaron participantes, sesiones de usuarios, respuestas, consentimientos, firmas, actas, horas humanas, aprobaciones docentes ni legales, ni resultados de medición. Cada cifra de este informe proviene de una ejecución registrada en `evidencia/` o en la CI, o de un documento citado. El equipo responde íntegramente por el contenido y debe poder explicarlo en la defensa.

## Anexo I · Índice de evidencias

| Evidencia | Archivo | Commit | Qué acredita |
| --- | --- | --- | --- |
| E2E del estudiante en la CI | `evidencia/e2e_ci.json` | `32530c7` | RNF-U03, RNF-C01; recorrido de 14 pasos |
| E2E institucional | `evidencia/e2e_institucional_local.json` y job `e2e` | `7c93924` / `6270530` | RF-15, RF-22; k ≥ 10 |
| Auditoría web | `evidencia/auditoria_web.json` | `93a478f` | RNF-R01, RNF-U01 |
| Carga 50 sesiones | `evidencia/carga_postgresql.json` (+ operaciones) | `bf9d61d` | RNF-R02, RNF-R04 |
| Carga 200 sesiones | `evidencia/carga_postgresql_200.json` (+ operaciones) | `bf9d61d` | Objetivo comercial |
| Demanda de CPU | `evidencia/demanda_cpu_50.json`, `evidencia/demanda_cpu_200.json` | `6270530` | CI-3, iteración I7 |
| Restauración | `evidencia/restauracion_postgresql.json` | `97bdcfe` | RNF-D02, RF-25 |
| Cobertura | `evidencia/cobertura_e4_final.json` | `f087491` | RNF-M01 |
| Sensibilidad | `evidencia/sensibilidad_matriz.json`, `evidencia/sensibilidad_puntajes.json` | — | §3.6 |
| Dependencias | `docs/release/sbom-runtime.cdx.json`, `evidencia/pip_audit.json` | — | Licencias y vulnerabilidades |
| Encuesta E1 | `evidencia/encuestas_reanalisis.json` | — | EV-01 a EV-05 |
| Matriz de RNF | `docs/qa/traceability.csv` | — | Tabla 24 |

Table: Tabla I.1. Índice de evidencias.
