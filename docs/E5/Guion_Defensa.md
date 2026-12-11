# Guion de defensa E5 · 15 minutos + 10 de preguntas

Versión del 10-12-2026, alineada con el informe final v3.0 y con las [diapositivas](Defensa_Final.pptx) (cada lámina trae este mismo texto en sus notas). El guion suma 14:05 y deja 55 segundos de holgura. Hablan los cinco integrantes; las voces son una propuesta según los roles del curso y la participación efectiva se registra en el [acta de ensayo](Acta_Ensayo.md).

Se defiende `main` en el commit `6f8d78f` (release `v1.0.1` más la corrección del límite de intentos del segundo factor). Si se publica un tag `v1.0.2` sobre ese commit, se usa el tag. Todos los datos de la demo son sintéticos.

## 1. Reparto y tiempos

La demo dura 4 minutos porque vale el 25 % de la nota y un nivel 1 en ella reprueba el proyecto.

| # | Intervalo | Voz | Lámina | Bloque del enunciado |
| --- | --- | --- | --- | --- |
| 1 | 00:00–00:15 | Jorge | 1 · Portada | Apertura |
| 2 | 00:15–01:10 | Jorge | 2 · Los datos existen, pero no se comparan | Problema y solución |
| 3 | 01:10–01:55 | Jorge | 3 · Orienta acompaña, no decide | Problema y solución |
| 4 | 01:55–02:35 | Benjamín | 4 · Lo que gobernó el diseño | Fundamentación del diseño |
| 5 | 02:35–03:25 | Benjamín | 5 · Tres alternativas, una decisión robusta | Fundamentación del diseño |
| 6 | 03:25–04:15 | Benjamín | 6 · La iteración clave | Fundamentación del diseño |
| 7 | 04:15–05:00 | Benjamín | 7 · Monolito modular | Fundamentación del diseño |
| 8 | 05:00–05:45 | Mauro | 8 · Datos de menores | Fundamentación del diseño |
| 9 | 05:45–08:30 | Lucas | 9 · Demostración en vivo | Demostración: estudiante |
| 10 | 08:30–09:45 | Mauro | Navegador | Demostración: privacidad y colegio |
| 11 | 09:45–10:35 | Diego | 10 · Calidad medida | Calidad, costos y continuidad |
| 12 | 10:35–11:10 | Diego | 11 · Capacidad | Calidad, costos y continuidad |
| 13 | 11:10–11:40 | Diego | 12 · Validación con usuarios | Calidad, costos y continuidad |
| 14 | 11:40–12:20 | Lucas | 13 · Costos | Calidad, costos y continuidad |
| 15 | 12:20–12:50 | Lucas | 14 · Operable por terceros | Calidad, costos y continuidad |
| 16 | 12:50–13:25 | Jorge | 15 · Entregado y pendiente | Cierre profesional |
| 17 | 13:25–13:55 | Jorge | 16 · Lecciones | Cierre profesional |
| 18 | 13:55–14:05 | Jorge | 17 · Preguntas | Paso a preguntas |

Tiempo de cada voz: Jorge 3:10, Benjamín 3:05 (y soporte de la demo), Lucas 3:55, Mauro 2:00 y Diego 1:55. Las láminas 18 a 29 son de respaldo y se muestran solo si una pregunta las necesita.

## 2. Problema y diseño

### 1 · Jorge · 00:00–00:15 · lámina 1

«Buenas tardes. Somos el Grupo 9 y presentamos Orienta, una aplicación web para que estudiantes de tercero y cuarto medio exploren sus intereses y comparen carreras con datos oficiales. Defendemos la versión 1.0.1.»

### 2 · Jorge · 00:15–01:10 · lámina 2

«Elegir qué estudiar mezcla intereses, costos, distancia y presión familiar. En mayo encuestamos a 156 estudiantes de tercero y cuarto medio: más de la mitad se identificó fuertemente con el miedo a equivocarse, y más de un cuarto con la sensación de decidir a ciegas. Es una muestra de conveniencia: nos dice que el problema existe en nuestro grupo, no que nuestra solución funcione.

A nivel nacional, el 22 % de quienes entraron a la educación superior en 2025 no siguió en el mismo programa. Tiene muchas causas y no se lo atribuimos a la orientación.

Lo que sí atacamos son tres cosas: los datos están repartidos en documentos que usan años distintos; el 42 % no ha hecho un test vocacional; y los usuarios pueden ser menores de edad.»

### 3 · Jorge · 01:10–01:55 · lámina 3

«Orienta lo resuelve en cuatro pasos. El estudiante entra con un alias, sin nombre, RUT ni correo. Responde el Mini Interest Profiler de O*NET, 30 preguntas oficiales sin modificar. Ve su perfil en seis dimensiones, con el aviso de que no es un diagnóstico. Declara qué le importa y compara dos carreras de la UdeC: cada dato con su fuente, y lo que falta aparece como faltante, nunca como cero.

Orienta no ordena carreras ni da porcentajes de compatibilidad. El valor para el estudiante es que lo que hoy exige cruzar tres documentos oficiales queda en una pantalla. Benjamín explica cómo llegamos a este diseño.»

### 4 · Benjamín · 01:55–02:35 · lámina 4

«Cuatro restricciones gobernaron el diseño: cien mil pesos de caja, un semestre con 400 horas, usuarios que pueden ser menores y un instrumento con licencia, y que cinco personas puedan mantenerlo.

De ahí salen umbrales que se miden: que el 95 % de las acciones responda en menos de un segundo con un curso completo, cero accesos cruzados, accesibilidad WCAG AA en teléfono y computador, y al menos 90 % de las ramas críticas probadas.

El MVP de E1 está completo: de 27 requisitos funcionales, 25 están implementados con prueba y 2, el ranking, se excluyeron a propósito.»

### 5 · Benjamín · 02:35–03:25 · lámina 5

«En E2 comparamos tres alternativas al mismo nivel de detalle: un monolito Django con PostgreSQL, una interfaz React con una API separada, e integrar un proveedor vocacional comercial.

Los pesos salen de las restricciones: cobertura del recorrido 25 %, calendario 20 %, costo y privacidad 15 % cada uno. El monolito obtuvo 3,95, contra 3,60 y 2,20.

Probamos la robustez. Si perturbamos los pesos hasta un 50 %, el monolito gana las diez mil corridas, y la API separada solo ganaría si la evolución independiente pesara 19 % en vez de 5. Pero si cada nota varía un punto, gana el 78 %: la decisión depende de la nota de calendario, y por eso la contrastamos con lo que realmente ejecutamos.»

### 6 · Benjamín · 03:25–04:15 · lámina 6

«Tuvimos siete iteraciones; la que más cambió el sistema fue pasar de SQLite a PostgreSQL. El disparador: SQLite admite un solo escritor, y la cola de trabajos y la venta a varios colegios necesitaban concurrencia. Decidimos PostgreSQL 17 en producción y, sobre todo, correr la integración continua obligatoria sobre PostgreSQL. El efecto verificado: la CI encontró dos defectos que SQLite ocultaba, y con 50 sesiones el p95 quedó en 282 milisegundos.

Los intercambios los asumimos explícitamente. Por ejemplo, sacrificamos mostrar el avance de cursos con menos de diez autorizaciones para que ningún estudiante sea identificable ante su colegio, en razón de la ley de datos de menores.»

### 7 · Benjamín · 04:15–05:00 · lámina 7

«La arquitectura, en notación C4 de contenedores, es un monolito modular: una sola imagen corre dos procesos, la web con Gunicorn y un worker para la cola, sobre PostgreSQL como única fuente de verdad.

Cada tecnología responde a un requisito: Django trae autenticación, CSRF y migraciones reversibles; PostgreSQL, concurrencia y una cola con SKIP LOCKED; el HTML generado en el servidor no exige JavaScript, lo que facilita la accesibilidad y una política de seguridad estricta; y Docker con la CI despliega, respalda y restaura en cada push. Mauro sigue con la protección de datos.»

### 8 · Mauro · 05:00–05:45 · lámina 8

«Como los usuarios pueden ser menores, la privacidad fue un requisito desde E1. Minimizamos: alias y tramo de edad, nada más. Cada respuesta se cifra con AES-256-GCM, ligada a su proceso, ítem y versión. El colegio solo ve conteos cuando diez o más estudiantes autorizan. Y el estudiante puede exportar y borrar su cuenta; el borrado se reaplica incluso si se restaura un respaldo antiguo.

Al cuantificar cada mecanismo encontramos un defecto real: el segundo factor del personal no limitaba intentos, y con la contraseña se podía adivinar en unas dos horas. Lo corregimos, y la probabilidad bajó a tres en diez mil por mes. Ahora Lucas les muestra el sistema funcionando.»

## 3. Demostración en vivo: 05:45–09:45

Lucas conduce el teclado los cuatro minutos; Mauro narra los pasos 7 y 8; Benjamín queda junto al notebook de respaldo. Al terminar la lámina 8 se cambia al navegador, que ya está en `/acceso/` con zoom de 125 %.

| Paso | Voz | Acción en pantalla | Qué decir | Tiempo |
| --- | --- | --- | --- | --- |
| 1 · Acceso | Lucas | Crear cuenta: alias nuevo, contraseña de 12 caracteres, tramo 14–17 y aviso aceptado | «No pedimos nombre, RUT ni correo. El tramo y la versión del aviso quedan como registro del consentimiento.» | 0:20 |
| 2 · Intereses | Lucas | Responder los 30 ítems con el teclado (Tab y el número) y pulsar «Completar y ver perfil» | «Es el cuestionario oficial con su atribución; se puede guardar a medias. Seis dimensiones de 0 a 20; los empates se muestran, no se rompen.» | 0:50 |
| 3 · Prioridades | Lucas | Duración alta, arancel media; guardar | «Cada estudiante declara lo suyo; el sistema no lo supone.» | 0:15 |
| 4 · Catálogo | Lucas | Buscar 13073 (Ingeniería Civil Informática) y guardar; buscar 13086 (Medicina) y guardar | «Cada dato trae su fuente, su fecha y su período.» | 0:30 |
| 5 · Comparar | Lucas | Elegir ambas y pulsar «Guardar y comparar» | «Cuatro semestres y 2,8 millones al año de diferencia, sin ganadora. La empleabilidad dice información no disponible: no la inventamos.» | 0:30 |
| 6 · Persistencia | Lucas | Salir; «Retomar proceso» con el mismo alias; abrir Comparar | «La comparación sigue guardada en PostgreSQL.» | 0:20 |
| 7 · Derechos | Mauro (Lucas al teclado) | Inicio: exportar mis datos; «Eliminar mi proceso y cuenta» y escribir ELIMINAR | «Se borra todo lo del estudiante sin tocar el catálogo, y el borrado se reaplica si se restaura un respaldo.» | 0:25 |
| 8 · Colegio | Mauro (Lucas al teclado) | Entrar con la cuenta de orientación precargada y el código TOTP del teléfono; abrir el curso | «Con menos de diez autorizaciones no se muestra ninguna estadística. El colegio nunca ve respuestas ni perfiles, y para invitar a menores de 14 exige la autorización del representante.» | 0:35 |

Los 15 segundos restantes son para volver a las láminas; Diego empieza en la lámina 10.

**Si vamos atrasados:** se salta la ficha del paso 4 y la exportación del paso 7. Nunca se salta la comparación ni la persistencia, que son el flujo principal.

**Si algo falla:** Benjamín levanta el entorno de respaldo y Lucas dice «levantamos el respaldo: misma versión y mismos datos sintéticos». El video solo se usa si la docente lo autorizó antes de empezar, y se presenta como respaldo, no como demo en vivo ([contingencia](Contingencia_Demo.md)).

## 4. Calidad, costos y cierre

### 11 · Diego · 09:45–10:35 · lámina 10

«Lo que acaban de ver está medido. 183 pruebas automáticas sin fallas cubren el 88 % del código y el 90,7 % de las ramas críticas, sobre la meta de 90. El recorrido completo pasa en Chromium, Firefox y WebKit, en computador y teléfono, y la herramienta axe no encuentra violaciones en 18 pantallas, aunque falta revisar con lector de pantalla. Con un curso completo, 50 sesiones durante diez minutos, el 95 % de las acciones respondió en 282 milisegundos, sin ninguna falla en treinta mil.

De los 21 requisitos no funcionales, 12 se cumplen en lo medido, 7 son parciales, la disponibilidad no está acreditada porque no hay hosting, y la usabilidad sin ayuda está pendiente.»

### 12 · Diego · 10:35–11:10 · lámina 11

«El objetivo comercial de 200 sesiones no se cumple en nuestro equipo: 1,64 segundos contra una meta de 1,5. Lo explicamos con la ley de utilización: medimos 9,9 milisegundos de CPU por operación, así que dos CPU no pueden pasar de unas 200 operaciones por segundo; medimos entre 168 y 172, con la CPU al 91 %. No es un defecto del código: es capacidad. Eso cambió el despliegue: el piloto va en 1 vCPU, y 200 sesiones necesitan tres instancias. Esa predicción la verificaremos en el proveedor.»

### 13 · Diego · 11:10–11:40 · lámina 12

«Sobre la validación con usuarios, sin eufemismos. Validamos el problema con 156 estudiantes y 36 apoderados, y eso nos llevó a comparar sin declarar ganadora. Diez orientadores y directivos declararon interés en evaluarla: es una señal, no una compra. La validación de uso con cinco personas está diseñada, pero no se ejecutó en esta entrega por decisión del coordinador. Por eso no afirmamos que se entienda sin ayuda, y el piloto con estudiantes queda bloqueado hasta hacerla.»

### 14 · Lucas · 11:40–12:20 · lámina 13

«En costos: presupuestamos cien mil pesos de caja y gastamos cero, porque usamos integración continua gratuita y no contratamos hosting; parte de ese ahorro es lo que no hicimos. En horas planificamos 400, pero solo uno de los cinco registró las suyas: es una falla de gestión y la declaramos.

Operar un piloto con un colegio cuesta unos 56 dólares al mes. Con soporte, son entre 3 700 y 4 150 pesos por estudiante al año, frente a un precio en estudio de 6 000 a 8 000. El equilibrio son cuatro colegios. Falta cotizar la asesoría legal.»

### 15 · Lucas · 12:20–12:50 · lámina 14

«Para que lo opere otra persona hay runbook, alertas cada cinco minutos, respaldo diario cifrado y una restauración que se prueba en cada push. Los objetivos: 99,5 % de disponibilidad, un día de RPO y cuatro horas de RTO. Propusimos un responsable por rol, pendiente de aceptación. Y hay tres caminos de continuidad: archivo académico a costo cero, piloto con uno a tres colegios si se cumplen las condiciones, o comercial si se constituye una persona jurídica.»

### 16 · Jorge · 12:50–13:25 · lámina 15

«Cerramos como un contrato. Entregamos el software en la release 1.0.1, desplegable con Docker y con la CI en verde; el informe final, el SRS y los siete artefactos de diseño; y manuales, runbook, DPIA y la autoevaluación de seguridad. Quedan abiertos, y lo decimos explícitamente: la validación de uso, la revisión legal, la respuesta de O*NET sobre la licencia, la prueba de penetración y verificar las 200 sesiones en el proveedor.

Nuestra responsabilidad: Orienta no se usa con estudiantes reales hasta cumplir esas condiciones.»

### 17 · Jorge · 13:25–13:55 · lámina 16

«Tres lecciones. Funcionó separar lo medido de lo afirmado: cada cifra que vieron tiene método, entorno y commit. Funcionó usar las ciencias como herramienta: encontraron un defecto de seguridad y corrigieron el costo. Y lo que haríamos distinto: validar con usuarios en la semana doce, sobre el primer recorrido navegable, y registrar horas y actas cada semana, no al final.»

### 18 · Jorge · 13:55–14:05 · lámina 17

«Gracias. Quedamos atentos a sus preguntas; cada uno responde su área.»

## 5. Preparación de la demo

**La víspera**

- [ ] Clonar el repositorio en el commit que se defiende, en el notebook de la defensa y en el de respaldo.
- [ ] Copiar `.env.example` a `.env` y completar los secretos; ese archivo nunca se proyecta.
- [ ] Levantar con `docker compose up --build -d db`, luego `docker compose run --rm web release` y `docker compose up -d web worker`.
- [ ] Crear el colegio: `docker compose run --rm web manage crear_institucion demo "Colegio Demo" --cupos 50 --url-base http://localhost:8000`.
- [ ] Abrir la invitación que imprime el comando, crear la cuenta de orientación y configurar su TOTP en el teléfono de Mauro.
- [ ] Crear el curso 4.º A 2027, generar una invitación y aceptarla con un estudiante sintético que autorice compartir su avance: el panel debe mostrar el aviso de menos de diez.
- [ ] Crear una cuenta de respaldo con el cuestionario completo, por si el paso 2 se atrasa.
- [ ] Revisar que 13073 y 13086 aparecen en el catálogo con arancel y duración.
- [ ] Grabar un video del flujo real, solo como contingencia.
- [ ] Hacer al menos dos ensayos cronometrados con las cinco voces y probar una vez el cambio al entorno de respaldo ([checklist](Checklist_Ensayo.md)).

**30 minutos antes**

- [ ] Comprobar que `http://localhost:8000/health/ready/` responde en los dos notebooks.
- [ ] Dejar el navegador en `/acceso/` con zoom de 125 %, sin otras pestañas y con las notificaciones silenciadas.
- [ ] Abrir la presentación en vista del moderador (las notas traen este guion) y tener el PDF como respaldo.
- [ ] Anotar un alias nuevo para la demo (`demo-e5-01`, `demo-e5-02`…): el del ensayo se borró en el paso 7.
- [ ] Pedir a la docente, antes de empezar, autorización para usar el video solo si fallan ambos entornos.

## 6. Preguntas

Responde primero quien está indicado y otro completa solo si falta algo; ninguna respuesta pasa de 40 segundos. Las respuestas de referencia están en el [banco de preguntas](Banco_Preguntas.md).

| Área | Responde | Apoyo |
| --- | --- | --- |
| Problema, alcance, IA y cierre | Jorge | Lucas |
| Requisitos, alternativas, iteraciones y arquitectura | Benjamín | Jorge |
| Datos, privacidad, criptografía y normalización | Mauro | Benjamín |
| Pruebas, RNF, capacidad y validación | Diego | Mauro |
| Costos, operación, continuidad y demo | Lucas | Diego |

## 7. Reglas

A los 15 minutos la comisión corta la exposición y lo que no se alcanzó a decir no se evalúa; por eso el cierre profesional no se sacrifica.

- Se recortan ejemplos, nunca limitaciones: si Diego entra después de 10:00, cada voz siguiente omite su última frase.
- No se leen las láminas: las notas son apoyo y cada cifra se dice una sola vez.
- Ante una cifra que no está medida se dice «no lo medimos» y se ofrece el límite conocido; no se improvisa un número.
- No se afirma validación de uso, operación en un colegio ni 200 sesiones en producción.
- No se proyectan secretos, el archivo `.env`, correos ni datos reales.
- Frases prohibidas: «esto normalmente funciona», «los datos son reales», «ya validamos con usuarios» y «el video cuenta como demo».
