# Banco de50 preguntas y respuestas · Orienta E2

Material de repaso; las preguntas reales pueden cruzar roles. No memorizar afirmaciones sin entender su alcance.


## Jorge

### 1. ¿Qué problema resuelven?

Ayudamos a organizar intereses, prioridades y fuentes académicas para comparar dos opciones y retomar el proceso, sin elegir por el estudiante.

### 2. ¿La encuesta representa a Chile?

No. Son156 respuestas válidas de una muestra no probabilística; los porcentajes describen esa muestra.

### 3. ¿Por qué el alcance UdeC 2027?

Acota la revisión de datos a un catálogo manejable durante el semestre; no demuestra cobertura de todo el sistema chileno.

### 4. ¿Qué se mantiene de E1?

El problema, el alcance, los RF Must, los RNF y las restricciones. E2 desarrolla modelos, alternativas, decisión y evidencia técnica.

### 5. ¿Qué quedó fuera?

Ranking global, diagnóstico, porcentaje de compatibilidad y chat generativo. Un panel de orientador tampoco está implementado por defecto.

### 6. ¿Qué significa100 % de rúbrica?

El paquete aborda documentalmente los siete criterios; solo la evaluación docente y la defensa real pueden acreditar su logro y nota.

### 7. ¿Todos pueden explicar lo técnico?

La guía incluye preguntas cruzadas. Cada integrante debe entender el recorrido, la selección, los límites del dato y la autorización, aunque coordine otro rol.

### 8. ¿Ya validaron con usuarios?

No hay evidencia de un estudio de uso del producto. La encuesta inicial es contexto. Está preparado un protocolo con3–5 estudiantes para ejecutarlo con autorizaciones.

### 9. ¿Qué pasa después de E2?

E3 construye y demuestra software parcial, responde observaciones, mide RNF y registra iteraciones. E4/E5 consolidan informe y demo final.

### 10. ¿La decisión la aprobó todo el equipo?

La selección corresponde a este paquete de diseño preparado por encargo. No se inventan actas o consenso; el equipo puede revisarla con nueva evidencia.

## Mauro

### 1. ¿Carrera y oferta son lo mismo?

No. Carrera es el programa; oferta identifica campus, código y ciclo. Por eso91 carreras no equivalen necesariamente a91 ofertas.

### 2. ¿Qué demuestra la3FN?

Bajo nuestras dependencias, cada atributo no clave depende de la clave sin dependencias parciales/transitivas indebidas. Campus→institución se resuelve en tablas separadas.

### 3. ¿Un test SQL demuestra normalización?

No. La3FN se argumenta con dependencias y claves; las23 pruebas comprueban restricciones de integridad específicas.

### 4. ¿De dónde salen360 y50?

Son supuestos de E1:8 cursos×45 y45+5 de holgura. No son usuarios observados ni capacidad medida.

### 5. ¿Por qué60 ítems?

Es una cota de dimensionamiento compatible con versiones conocidas, no la selección ni autorización de un instrumento. El cálculo cambia con la versión efectiva.

### 6. ¿La ley de Little prueba p95≤1 s?

No. L=λW usa promedios en régimen estable. El percentil y los errores se medirán con la carga definida en E3.

### 7. ¿Qué protege AES-GCM?

Confidencialidad e integridad del contenido bajo una clave secreta y nonces no repetidos. AAD vincula el cifrado al proceso; no sustituye autorización.

### 8. ¿Toda la base está cifrada?

No en la PoC. Solo el payload personal. Antes de datos reales faltan cifrado integral y de backups, HTTPS y operación de secretos.

### 9. ¿Por qué no crear nuestro propio test?

Un formulario inventado no aporta validez psicométrica. Verificamos licencia, versión y pertinencia antes de usar un instrumento real; la PoC usa ítems técnicos.

### 10. ¿Un identificador opaco anonimiza?

No. Si permite recuperar un historial personal sigue existiendo un titular y obligaciones de seguridad, finalidad y derechos.

## Benjamín

### 1. ¿Por qué Django y una aplicación integrada?

La matriz prioriza cobertura, plazo y caja del piloto. Una aplicación reduce contratos y operación; aceptamos liberación y escalamiento conjuntos.

### 2. ¿No sería siempre mejor una API?

Tiene ventaja para clientes y releases independientes. Si esa prioridad crece, la sensibilidad favorece ALT-2; para el piloto pesa menos.

### 3. ¿ALT-3 es una alternativa real?

Sí: proceso/comparador propios y evaluación de un proveedor existente. No basta mencionar el proveedor: licencia, acceso, exportación y tratamiento siguen por verificar.

### 4. ¿Qué es un contenedor C4?

Una aplicación o almacén ejecutable, como Django o PostgreSQL. No implica necesariamente un contenedor Docker.

### 5. ¿Qué aporta L3?

Muestra dónde viven autorización, versión de instrumento, procedencia y reglas de comparación para poder verificarlas y mantenerlas separadas.

### 6. ¿Por qué SQLite si proponen PostgreSQL?

Permite una PoC local acotada. El modelo objetivo requiere migración y pruebas en PostgreSQL; no inferimos compatibilidad de motor desde SQLite.

### 7. ¿Qué demuestra15/15?

Que esos15 contratos técnicos pasaron en ese entorno y versión. No mide cobertura total, carga, utilidad o producción.

### 8. ¿Los mockups son el MVP?

Son diseño interactivo con estado en memoria. La PoC tiene persistencia real pero datos sintéticos. Ninguno equivale al MVP completo.

### 9. ¿Qué ocurre con datos incompatibles?

No calculamos diferencias hasta homologar unidad, definición, período y ciclo. Señalamos el límite y mantenemos fuente y contexto.

### 10. ¿Dónde está el ranking?

No existe ranking global. Las razones por campo y prioridades ayudan a formular preguntas, sin declarar una carrera correcta.

## Diego

### 1. ¿Cómo se calcula3,95?

Sumamos cada nota multiplicada por su peso/100. En ALT-1, seis criterios tienen4 y evolución tiene3 con5%; resultado4−0,05=3,95.

### 2. ¿Por qué esos pesos?

Cobertura y calendario sostienen el propósito y la entrega; costo y privacidad son restricciones relevantes; procedencia y operación apoyan calidad; evolución tiene menor prioridad en el piloto.

### 3. ¿Los puntajes son mediciones?

Son juicios de ingeniería con referencias, estimaciones y PoC donde existe. No inventamos benchmarks ni una PoC de las otras dos alternativas.

### 4. ¿La selección se decidió antes de la tabla?

La propuesta previa se somete a criterios y escenarios. ALT-2 recibe5 en evolución y gana cuando ese objetivo domina; también mostramos incertidumbre de notas.

### 5. ¿Qué cambia al priorizar privacidad?

Con pesos20/15/10/30/10/10/5 obtenemos3,95;3,70;2,25. Sigue ALT-1 bajo las mismas notas.

### 6. ¿Qué significa el umbral19,15%?

Solo al variar evolución y reescalar proporcionalmente los otros seis pesos se igualan ALT-1 y ALT-2. Con otro vector de pesos el punto cambia.

### 7. ¿La decisión es robusta a cualquier cambio?

No. Si la nota de calendario de ALT-1 baja y la de ALT-2 sube un punto, quedan3,75 y3,80. Eso justifica revisar estimaciones con integración real.

### 8. ¿Por qué la adquisición tiene notas bajas?

No está acreditada la factibilidad contractual de costo/datos/interfaz. La falta de evidencia no prueba inferioridad técnica; una propuesta verificable puede cambiar el resultado.

### 9. ¿Cuándo reabren la decisión?

Si aparece un cliente independiente, cambia la carga, llegan costos/condiciones externos verificables o la integración real modifica calendario y riesgos.

### 10. ¿Qué se descarta exactamente?

ALT-2 para el escenario semestral actual y ALT-3 mientras no se cierre factibilidad externa. Se conservan fichas, supuestos y condiciones de revisión.

## Lucas

### 1. ¿Cien mil pesos incluyen las horas?

No. Es caja. Las400 HHvalorizadas son costo de oportunidad de9.240.000. No se presentan como pago realizado.

### 2. ¿De dónde sale la caja?

Provisión E1:30.000 servicios,15.000 dominio opcional,20.000 validación,35.000 contingencia. No hay facturas ni cotizaciones vigentes acreditadas.

### 3. ¿ALT-3 cabe en el presupuesto?

No puede asegurarse sin L. Si se mantienen las otras partidas, licencia más contingencia remanente deben caber en35.000 o se debe revisar el alcance/presupuesto.

### 4. ¿Qué riesgo atienden primero?

Datos incompatibles tieneP4×I4=16; instrumento y usuarios15. El orden es una estimación ordinal, no una probabilidad medida ni pérdida monetaria esperada.

### 5. ¿Un disparador concreto?

Un campo sin ciclo, unidad o definición bloquea la comparación. Menos de3 participantes confirmados una semana antes activa convocatoria alternativa.

### 6. ¿Qué es un trade-off real?

Sacrificar algo para obtener un beneficio por una restricción. Por ejemplo, liberación independiente por menos integración, dado el semestre y capacidad del equipo.

### 7. ¿Qué significan RPO y RTO?

RPO24 h limita la pérdida de cambios tolerada y RTO4 h fija el tiempo objetivo de recuperar servicio. No están acreditados sin un ejercicio de restauración.

### 8. ¿Basta respaldar la base cifrada?

No. También hay que recuperar claves y configuración con permisos y resguardo separado. Perder la clave puede impedir descifrar el historial.

### 9. ¿Quién paga la operación posterior?

Aún no hay operación permanente aprobada. La referencia económica es13.250/mes de servicios y110.000 de trabajo; se debe acordar responsable o planificar retiro.

### 10. ¿Cómo continúan si falla la demostración?

Usamos material descargado, capturas y PoC local sintética preparada. Para E5 la demo real sigue siendo obligatoria según las reglas del curso; un video requiere autorización docente.
