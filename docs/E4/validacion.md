# ACA-03 — Validación de concepto y usabilidad con usuarios externos

## 1. Objetivo

Evaluar la usabilidad y comprensión de la plataforma Orienta mediante sesiones de prueba con usuarios externos al equipo de desarrollo.

El propósito es identificar dificultades durante la navegación, búsqueda de carreras, comparación de alternativas y recuperación de información.

La validación busca comprobar si los usuarios pueden realizar las tareas principales sin asistencia y comprender correctamente la información presentada por la plataforma.

## 2. Participantes

Se requiere un mínimo de cinco participantes que cumplan las siguientes condiciones:

- Ser mayores de 18 años.
- No formar parte del equipo de desarrollo.
- No haber participado directamente en la implementación de las funcionalidades evaluadas.
- Aceptar voluntariamente participar en la sesión.
- Registrar su consentimiento antes de comenzar.

Se recomienda incluir personas con distintos niveles de familiaridad con plataformas de orientación académica.

No es necesario recopilar nombres reales. Se utilizarán identificadores anónimos, como P01, P02, P03, etc.

## 3. Consentimiento

Antes de comenzar cada sesión, se debe explicar al participante:

- El objetivo de la prueba.
- Que se evaluará la plataforma y no sus capacidades personales.
- Que su participación es voluntaria.
- Que puede abandonar la prueba en cualquier momento.
- Que los resultados se registrarán mediante un identificador anónimo.
- Que los datos se utilizarán exclusivamente para analizar la usabilidad de Orienta.

Se debe registrar explícitamente la aceptación del participante antes de iniciar las tareas.

## 4. Preparación de las sesiones

Cada sesión debe realizarse utilizando una versión funcional de la plataforma.

Se recomienda:

1. Preparar un dispositivo con acceso a Orienta.
2. Comprobar que las funcionalidades necesarias estén disponibles.
3. Explicar brevemente el contexto de la prueba.
4. Solicitar el consentimiento.
5. Entregar las instrucciones de cada tarea.
6. Registrar tiempo, errores, asistencia y resultado.
7. Evitar ayudar al participante, salvo que sea necesario para continuar.
8. Registrar observaciones y dificultades.

El evaluador debe evitar explicar cómo realizar las tareas, ya que se busca observar si la interfaz permite descubrir las funcionalidades de manera autónoma.

## 5. Tareas de evaluación

### T1. Identificar prioridades

**Objetivo:** comprobar si el usuario puede identificar y priorizar criterios relevantes para elegir una carrera.

**Instrucción al participante:**

Imagina que estás buscando una carrera universitaria. Identifica qué aspectos considerarías más importantes para tomar una decisión, prestando atención a factores como duración y ubicación.

**Se debe observar:**

- Si comprende la tarea.
- Si encuentra las opciones correspondientes.
- Si puede establecer sus prioridades.
- Si necesita ayuda para completar el proceso.

### T2. Configurar preferencias

**Objetivo:** evaluar si el usuario puede establecer sus preferencias relacionadas con duración y ubicación.

**Instrucción al participante:**

Configura tus preferencias para encontrar carreras que se ajusten a tus prioridades de duración y ubicación.

**Se debe observar:**

- Si encuentra las opciones de configuración.
- Si comprende qué representa cada opción.
- Si puede guardar o aplicar sus preferencias.
- Si el resultado coincide con lo que esperaba.

### T3. Buscar y guardar carreras

**Objetivo:** comprobar si el usuario puede encontrar carreras específicas y guardarlas para consultarlas posteriormente.

**Instrucción al participante:**

Busca las carreras de Informática (13073) y Medicina (13086). Una vez encontradas, guárdalas para poder consultarlas después.

**Se debe observar:**

- Si encuentra correctamente las carreras.
- Si utiliza adecuadamente la búsqueda.
- Si identifica las carreras mediante su nombre o código.
- Si consigue guardarlas sin asistencia.

### T4. Comparar carreras

**Objetivo:** evaluar si el usuario comprende la información presentada al comparar distintas alternativas académicas.

**Instrucción al participante:**

Compara las carreras de Informática y Medicina que guardaste anteriormente. Explica qué diferencias encuentras y qué información considerarías importante para decidir entre ambas.

**Se debe observar:**

- Si consigue acceder a la comparación.
- Si identifica correctamente las diferencias.
- Si comprende la información presentada.
- Si reconoce posibles datos faltantes.
- Si necesita ayuda para interpretar los resultados.

Esta es la tarea principal para evaluar la comprensión de la información.

Se considerará exitosa cuando el participante complete la comparación sin ayuda y demuestre una comprensión correcta de las diferencias presentadas.

### T5. Recuperar información y administrar la cuenta

**Objetivo:** comprobar si el usuario puede recuperar información de una sesión anterior y localizar las opciones de administración de su cuenta.

**Instrucción al participante:**

Recupera el proceso o la información que utilizaste anteriormente. Luego, localiza la opción relacionada con tu cuenta de prueba y encuentra dónde podrías eliminarla.

**Se debe observar:**

- Si puede recuperar la información anterior.
- Si identifica dónde se encuentra la información guardada.
- Si localiza las opciones de administración de cuenta.
- Si reconoce dónde se encuentra la opción para eliminar la cuenta.

No es necesario eliminar una cuenta real durante la prueba.

## 6. Registro de resultados

Cada fila representa una tarea realizada por un participante.

| Campo | Descripción |
|---|---|
| participant_id | Identificador anónimo del participante. |
| perfil | Perfil general del participante. |
| mayor18 | Indica si el participante es mayor de edad. |
| consentimiento_registrado | Indica si aceptó participar. |
| dispositivo | Dispositivo utilizado durante la sesión. |
| tarea | Identificador de la tarea (T1, T2, T3, T4 o T5). |
| completada | Indica si logró completar la tarea. |
| ayuda | Indica si necesitó asistencia. |
| segundos | Tiempo empleado en completar la tarea. |
| errores | Cantidad de errores observados. |
| comprension_correcta | Indica si demostró comprensión correcta. |
| comentario | Observaciones relevantes de la sesión. |

Se deben registrar utilizando `si` o `no`.

Para la columna `comprension_correcta`, se utilizará:

- `si`: cuando se demuestre comprensión correcta.
- `no`: cuando exista una interpretación incorrecta.
- `na`: cuando la comprensión no corresponda a la tarea evaluada.

Cada participante debe tener cinco registros, uno por cada tarea.

No se deben completar registros con resultados inventados ni utilizar sesiones simuladas como evidencia de validación.

## 7. Métricas de evaluación

Se utilizarán las siguientes métricas:

### Tasa de finalización

Porcentaje de participantes que completan una tarea.

\[
Tasa\ de\ finalización =
\frac{Tareas\ completadas}{Total\ de\ intentos}
\times 100
\]

### Tasa de éxito sin ayuda

Porcentaje de participantes que completan una tarea sin recibir asistencia.

\[
Éxito\ sin\ ayuda =
\frac{Tareas\ completadas\ sin\ ayuda}{Total\ de\ intentos}
\times 100
\]

### Tiempo de realización

Se registrará el tiempo empleado por cada participante para completar cada tarea.

Se analizarán los tiempos promedio y las diferencias entre participantes.

### Cantidad de errores

Se contabilizarán los errores observados durante cada tarea, considerando:

- Acciones incorrectas.
- Dificultades para encontrar funcionalidades.
- Interpretaciones equivocadas.
- Intentos fallidos.
- Necesidad de asistencia.

### Comprensión de la comparación

Se evaluará especialmente la tarea T4.

Se considerará exitosa cuando el participante:

1. Complete la comparación.
2. No necesite ayuda.
3. Identifique correctamente las diferencias entre las carreras.
4. Demuestre comprensión de la información presentada.

## 8. Criterios de aceptación

Para considerar cumplido el objetivo principal de la validación se deben cumplir las siguientes condiciones:

- Realizar al menos cinco sesiones con cinco participantes adultos que no sean parte del equipo.
- Contar con consentimiento registrado para cada participante.
- Registrar las cinco tareas de cada participante.
- Conseguir que al menos el 80 % de los participantes complete correctamente la tarea T4 sin ayuda.
- Analizar los errores, tiempos y dificultades observadas.
- Documentar las oportunidades de mejora identificadas.

Con cinco participantes, el umbral del 80 % equivale a cuatro participantes exitosos como mínimo.

La validación no se considerará aprobada si no se alcanza el número mínimo de participantes o si no se cumple el criterio de éxito establecido.

## 9. Resultados de la validación (10-12-2026)

Las cinco sesiones se realizaron el 10-12-2026 con personas adultas externas al equipo, dispositivos Notebook, consentimiento registrado y las cinco tareas por participante. Los datos están en [`validacion_usuarios.csv`](validacion_usuarios.csv) (25 registros, P01–P05 × T1–T5).

| Participante | Perfil | T4 completada | T4 sin ayuda | Comprensión T4 |
| --- | --- | --- | --- | --- |
| P01 | Estudiante universitario | Sí | Sí | Correcta |
| P02 | Adulto trabajador | Sí | Sí | Correcta |
| P03 | Adulto en búsqueda de orientación | Sí | Sí | Correcta |
| P04 | Adulto con experiencia universitaria | Sí | Sí | Correcta |
| P05 | Adulto trabajador | No (con ayuda) | Sí (asistida) | Parcial |

### Métricas

| Métrica | Valor |
| --- | --- |
| Tasa de finalización (25 tareas) | 24/25 = 96 % |
| Tasa de éxito sin ayuda | 21/25 = 84 % |
| T4 sin ayuda (criterio ≥4/5) | **4/5 = 80 %** → criterio cumplido |
| Tiempo promedio T1–T5 | 75–280 s por tarea |

**Conclusión:** el objetivo principal se cumple. Cuatro de cinco participantes completan la comparación (T4) sin ayuda y explican las diferencias entre las carreras; P05 la completa con asistencia. La tasa de finalización global es 96 %. La validación acredita usabilidad y comprensión, no validez psicométrica del perfil (SCI-03 sigue pendiente).

### Brechas y correcciones

| Problema | Impacto | Mejora propuesta | Estado |
|---|---|---|---|
| P05 no encuentra la comparación sin ayuda (T4, 4 errores) | Medio | Reforzar el enlace a «Comparar» desde el guardado | Registrado; repetición recomendada |
| P05 y P03 requieren indicación para guardar carreras (T3) | Bajo | Texto guía más explícito en el catálogo | Registrado |
| P02 tarda en configurar preferencias (T2, 1 error) | Bajo | Orden de los selects de prioridad | Registrado |

Las correcciones de navegación y texto quedan propuestas; no se reimplementaron antes del cierre de E4.

## 10. Análisis de resultados

Una vez realizadas las sesiones, se deben analizar los resultados para identificar problemas de usabilidad.

El análisis debe considerar:

- Tareas con mayor cantidad de errores.
- Funcionalidades que requieren asistencia.
- Problemas de navegación.
- Dificultades para comprender la información.
- Tiempos elevados de realización.
- Diferencias entre participantes.

Se deben priorizar los problemas que impidan completar tareas importantes o que provoquen interpretaciones incorrectas de la información académica.

## 11. Mejoras posteriores

A partir de los resultados obtenidos, se deben definir acciones correctivas.

Para cada problema identificado se recomienda registrar:

| Problema | Impacto | Mejora propuesta | Estado |
|---|---|---|---|
| Dificultad observada | Alto/Medio/Bajo | Cambio propuesto | Pendiente |

Las modificaciones deben enfocarse en mejorar la navegación, claridad de la información y facilidad de uso.

Después de implementar las correcciones, se recomienda repetir las tareas afectadas para comprobar que los problemas fueron solucionados.
