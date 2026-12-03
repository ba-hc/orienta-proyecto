# Guion de exposición · Orienta E2 · versión académica UdeC

La exposición se planifica para 10 minutos, dentro del máximo de 12 de la rúbrica y de la guía de 10 minutos más preguntas. La versión breve del 27/10/2026 contiene 14 láminas principales y una de referencias. La entrega contiene 22 láminas con siete respaldos técnicos; el dossier conserva el desarrollo extenso. Los nombres de los autores aparecen solo en portada; los turnos y tiempos pertenecen a este guion, no a las diapositivas. La exposición real requiere un ensayo con cronómetro.

## Cuatro ideas que todo el equipo conoce

1. Orienta apoya una elección informada; no decide ni diagnostica.
2. ALT-1 se selecciona para el piloto con3,95/5; ALT-2 gana cuando domina evolución. Pesos y notas son supuestos revisables.
3. Los datos faltantes no son cero. Las diferencias requieren unidades,definiciones,períodos y ciclos compatibles.
4. La PoC comprueba15 contratos locales; el modelo comprueba23 distintos. No acreditan carga,usuarios,psicometría ni producción.

## Cómo responder

Responder el punto primero, señalar la evidencia y reconocer el límite. Si falta una medición: «No está medida en esta versión; este es el método y criterio previsto». Cualquiera debe poder responder un bloque ajeno. No inventar consenso,horas ejecutadas,permisos ni validaciones.

## Orden y tiempos de preparación

| Diapositiva | Presenta | Intervalo | Tema |
| --- | --- | --- | --- |
| 1 | Jorge | 0:00–0:15 | Orienta |
| 2 | Jorge | 0:15–1:20 | Problema y requisitos que gobiernan el diseño |
| 3 | Mauro | 1:20–2:15 | Dominio, datos y normalización |
| 4 | Mauro | 2:15–3:30 | Dimensionamiento y protección de datos |
| 5 | Benjamín | 3:30–4:10 | Tres alternativas al mismo alcance |
| 6 | Diego | 4:10–4:50 | Matriz de decisión ponderada |
| 7 | Diego | 4:50–5:35 | Selección, descartes y sensibilidad |
| 8 | Benjamín | 5:35–6:20 | Arquitectura seleccionada · C4 L1 y L2 |
| 9 | Benjamín | 6:20–6:50 | Componentes y secuencia de comparación |
| 10 | Benjamín | 6:50–7:25 | Prototipo · intereses y comparación |
| 11 | Benjamín | 7:25–8:00 | Prueba de concepto y evidencia disponible |
| 12 | Lucas | 8:00–8:40 | Tres compromisos de diseño |
| 13 | Lucas | 8:40–9:20 | Riesgos priorizados y respuesta operativa |
| 14 | Jorge | 9:20–10:00 | Conclusión y siguiente evidencia |

## 1. Jorge · Orienta · 0:00–0:15

Buenos días. Presentamos Orienta, un sistema web que apoya la exploración vocacional y la comparación informada de ofertas académicas. Este avance explica el diseño preliminar, las alternativas evaluadas y la evidencia técnica disponible.

Qué mostrar: Introducir propósito y alcance del avance; los autores aparecen únicamente en la portada.

## 2. Jorge · Problema y requisitos que gobiernan el diseño · 0:15–1:20

En la encuesta inicial obtuvimos 156 respuestas válidas. El 52,6 por ciento se identificó mucho con el miedo a equivocarse y el 28,8 por ciento con la frase «aún no sé qué carrera estudiar». La muestra no es probabilística y no representa a todo Chile. El escenario se acota a tercero y cuarto medio y a ofertas UdeC 2027. Orienta conecta intereses, prioridades y fuentes para comparar dos ofertas; no decide ni diagnostica. Cinco requisitos gobiernan el diseño: instrumento autorizado, datos con procedencia, comparación factual, razones sin veredicto y recuperación del proceso propio. De ellos surgen las versiones, el contexto por campo y la autorización por titular. El plazo es semestral y la caja máxima, cien mil pesos. Privacidad, licencias, mantenibilidad, usabilidad y accesibilidad siguen siendo condiciones del proyecto. Esta selección explica las decisiones que mostraremos.

Qué mostrar: Señalar las dos cifras, su límite y las cinco relaciones entre requisito y decisión; no leer cada fila.

## 3. Mauro · Dominio, datos y normalización · 1:20–2:15

El modelo separa el proceso personal del catálogo. Un titular puede tener varios procesos y cada proceso agrupa aplicaciones, respuestas, prioridades, guardados y comparaciones. Una oferta identifica carrera, campus, código y ciclo. Sus revisiones conservan los datos utilizados para que una comparación no cambie silenciosamente. Cada dato incluye definición, fuente, período y unidad. Aplicamos normalización: como campus determina institución, almacenamos esa relación en campus, evitando actualizaciones contradictorias en cada oferta. La respuesta tiene clave por aplicación e ítem y debe respetar versión y escala. La comparación referencia dos revisiones de ofertas distintas. El respaldo relacional y el dossier desarrollan las claves, dependencias y argumento de tercera forma normal.

Qué mostrar: Recorrer el dominio personal y el catálogo; explicar campus → institución como ejemplo concreto de normalización.

## 4. Mauro · Dimensionamiento y protección de datos · 2:15–3:30

Dimensionamos un escenario, no usuarios observados: ocho cursos de 45 estudiantes dan 360 procesos. Una clase más cinco de holgura da 50 concurrentes. Con una cota de 60 ítems se almacenarían 21.600 respuestas. Una acción por usuario cada diez segundos equivale a cinco solicitudes por segundo. Little relaciona promedios bajo estabilidad: con un segundo de respuesta media supuesto, habría cinco solicitudes en curso. Esto no demuestra el percentil 95; la carga debe medirse. La otra aplicación es criptografía. Primero se valida la sesión y luego que el proceso pertenezca al titular. El contenido se cifra con AES-GCM y un nonce nuevo; el identificador del proceso se autentica como contexto. Alterarlo o trasladarlo debe invalidar la recuperación y eso se comprobó en la PoC. El cifrado del contenido no protege por sí solo toda la base. HTTPS, respaldos y gestión de claves siguen por verificar.

Qué mostrar: Usar cada cota con su origen y distinguir autenticación, autorización y cifrado; señalar los límites de la PoC.

## 5. Benjamín · Tres alternativas al mismo alcance · 3:30–4:10

Comparamos tres soluciones al mismo alcance. ALT-1 integra pantallas y reglas en Django con PostgreSQL: 400 horas y cien mil pesos de caja. ALT-2 separa React y FastAPI; facilita evolución independiente, pero agrega integración: 460 horas y entre cien y ciento treinta mil pesos. ALT-3 conserva el proceso y comparador propios e integra una evaluación externa. Edumetrics es una referencia comercial; licencia, acceso y tratamiento de datos siguen sin verificar. Todas requieren un instrumento lícito. Son estimaciones, no pagos ni horas ejecutadas.

Qué mostrar: Comparar arquitectura, operación, horas y caja por fila; dejar explícito que la licencia externa no está cotizada.

## 6. Diego · Matriz de decisión ponderada · 4:10–4:50

Los criterios nacen de requisitos y restricciones. Cobertura recibe 25 por ciento porque el recorrido Must es prioritario; calendario, 20 por el semestre; caja y privacidad, 15 cada uno; procedencia y operación, 10; evolución independiente, 5. Usamos una escala común de uno a cinco. La PoC, las referencias y estimaciones sustentan las notas, con límites explícitos. Multiplicamos cada nota por su peso y sumamos: ALT-1 obtiene 3,95; ALT-2, 3,60; ALT-3, 2,20. Son juicios revisables de ingeniería, no mediciones comparativas de rendimiento.

Qué mostrar: Explicar la prioridad de pesos, la escala y los totales; consultar el respaldo o dossier si preguntan por una nota.

## 7. Diego · Selección, descartes y sensibilidad · 4:50–5:35

Seleccionamos ALT-1 para el piloto por su alcance, operación inicial y holgura. Posponemos ALT-2 porque la integración adicional pesa más en el escenario semestral. ALT-3 queda condicionada a precio, licencia e interfaz verificables; esto no demuestra inferioridad del proveedor. La sensibilidad mantiene las notas y cambia los pesos. ALT-1 conserva ventaja al priorizar privacidad o calendario, pero ALT-2 gana cuando domina evolución independiente. Si variamos solo ese peso y reescalamos proporcionalmente el resto, empatan en 19,15 por ciento. Las notas también importan: empeorar calendario de ALT-1 y mejorar el de ALT-2 puede invertir la elección. La decisión tiene condiciones explícitas de revisión.

Qué mostrar: Señalar el cambio del escenario de evolución; explicar que el umbral depende del reescalamiento y de las notas.

## 8. Benjamín · Arquitectura seleccionada · C4 L1 y L2 · 5:35–6:20

En C4, el estudiante utiliza Orienta y el mantenedor revisa publicaciones oficiales. Orientador y familia acompañan fuera del sistema, sin acceso al historial por defecto. En contenedores, el navegador se comunica por HTTPS con una aplicación Django; PostgreSQL conserva revisiones y fuentes. La frontera delimita aplicación y base propias. La autorización por titular responde a seguridad; las revisiones sostienen procedencia; las reglas separadas facilitan pruebas. HTTPS y PostgreSQL son el objetivo; la PoC funciona localmente con SQLite. Ahora mostramos componentes y el comportamiento de comparación.

Qué mostrar: Explicar actores, frontera y navegador → aplicación Django → PostgreSQL; conectar mecanismos con los RNF.

## 9. Benjamín · Componentes y secuencia de comparación · 6:20–6:50

En el nivel tres se distinguen vistas y acceso, servicios de intereses, catálogo y comparación, y persistencia. En la secuencia UML, la aplicación valida sesión, titular y par antes de consultar datos y fuente. Devuelve una tabla con razones; los faltantes no generan diferencias. La línea discontinua indica retorno. El diagrama describe el diseño previsto, no una traza medida.

Qué mostrar: Seguir la secuencia de solicitud, autorización, consulta y respuesta; identificar los componentes que colaboran.

## 10. Benjamín · Prototipo · intereses y comparación · 6:50–7:25

Estos paneles sintetizan dos vistas del prototipo navegable. En intereses se ve selección explícita y tratamiento del formulario incompleto. Los ítems son ilustrativos: antes de usar un instrumento real hay que cerrar versión, permiso y pertinencia. En comparación se mantienen fuente y contexto por campo; no se convierte un faltante en cero ni se resta información incompatible. El recorrido completo incluye inicio, prioridades, catálogo, progreso y privacidad, disponibles en los respaldos y el HTML. La maqueta no tiene backend y no produce un diagnóstico.

Qué mostrar: Mostrar ambos paneles sin ampliar toda la pantalla; conectar el comportamiento de cada vista con sus RF.

## 11. Benjamín · Prueba de concepto y evidencia disponible · 7:25–8:00

La PoC local aprobó 15 contratos HTTP y criptográficos: sesión, autorización, recuperación, reglas factuales e integridad del contenido. El esquema lógico aprobó otros 23 sobre claves, versiones, escalas, faltantes y referencias. Son denominadores distintos y no expresan cobertura total del MVP. El flujo probado guarda, compara, sale, reautentica y recupera solo el proceso propio, usando Django, SQLite y datos sintéticos. No se han demostrado carga, validez psicométrica, aceptación de estudiantes o producción. Conservamos los reportes para sostener esas afirmaciones con evidencia.

Qué mostrar: Distinguir los dos conjuntos de pruebas, el flujo comprobado y lo que aún no se ha medido.

## 12. Lucas · Tres compromisos de diseño · 8:00–8:40

Se sacrificó la liberación independiente de interfaz y dominio para reducir contratos y despliegues coordinados, por el plazo semestral y la capacidad del equipo. Se sacrificó la actualización automática inmediata del catálogo para obtener revisión humana y procedencia verificable, por la restricción de fuentes y vigencia. Se sacrificó el escalamiento separado por módulo para acotar la operación y la caja inicial, por el máximo de cien mil pesos. Son costos reales de la elección. Si aparecen otros clientes, una integración autorizada o una carga que lo exija, debemos reabrir esos compromisos.

Qué mostrar: Expresar cada fila como sacrificio → beneficio → restricción, sin enumerar solo ventajas.

## 13. Lucas · Riesgos priorizados y respuesta operativa · 8:40–9:20

Priorizamos cinco riesgos mediante probabilidad e impacto ordinales: datos sin procedencia, instrumento sin permiso, participantes insuficientes, continuidad y acceso ajeno. Cada uno tiene disparador, respuesta y rol responsable. Por ejemplo, un dato sin fuente o ciclo se bloquea y revisa; sin licencia no usamos ítems reales; con menos de tres participantes confirmados una semana antes, se activa la alternativa de validación. Una restauración fallida obliga a revisar copia y claves, y un acceso indebido bloquea el uso hasta corregirlo. El registro conserva mitigaciones y residuales; la prioridad no representa una pérdida económica esperada.

Qué mostrar: Señalar prioridades y explicar disparadores concretos; usar el respaldo para mitigación y riesgo residual.

## 14. Jorge · Conclusión y siguiente evidencia · 9:20–10:00

Concluimos que ALT-1 es la opción fundada para un piloto acotado: la elección conecta requisitos, comparación de alternativas y evidencia local. La planificación considera 400 horas centrales, cien de holgura y cien mil pesos de caja, sin gastos ejecutados acreditados. Antes del piloto debemos cerrar instrumento y licencia, catálogo del ciclo y autorizaciones. El siguiente avance debe construir el MVP, medir carga y controles, ensayar restauración y validar con estudiantes. Las metas son copia diaria, RPO de 24 horas y RTO de cuatro horas, sujetas a prueba. Orienta estructura una comparación informada; la elección sigue siendo del estudiante.

Qué mostrar: Cerrar con decisión, recursos, condiciones pendientes y próximo avance; dar paso a preguntas.

## Ensayo real por realizar

Primera pasada con cronómetro y cambios de turno; segunda con preguntas cruzadas. Si exceden10min,recortar ejemplos y enviar el detalle a respaldos. Registrar tiempo y observaciones reales, no rellenar actas retrospectivas. La planificación no asegura dominio oral ni evaluación docente.
