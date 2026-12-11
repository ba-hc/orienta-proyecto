# Banco de preguntas E5

Respuestas de referencia actualizadas al 10-12-2026 (informe final v3.0, `main` en `6f8d78f`). Cada respuesta dice también el límite que no se cruza. No se leen en la defensa: sirven para estudiar y para saber quién responde. Toda cifra está en el informe; si una pregunta pide algo que no se midió, la respuesta es «no lo medimos» y el límite conocido.

## Problema y contexto

**1. ¿Qué problema resuelve Orienta y para quién?** El de un estudiante de 3.º o 4.º medio que debe explorar intereses y comparar carreras con datos repartidos en documentos que usan años distintos. Afecta también a apoderados y orientadores. Límite: no afirmamos reducir la deserción; el 22,1 % de no continuidad nacional tiene muchas causas. *Jorge.*

**2. ¿La encuesta E1 es representativa?** No. Es una muestra de conveniencia de 156 estudiantes y 36 apoderados. Describe el problema en ese grupo (52,6 % teme equivocarse; 27,6 % siente que decide a ciegas), no la prevalencia nacional. *Jorge.*

**3. ¿Por qué comparar y no recomendar?** Porque la encuesta mostró que pesa más el miedo a equivocarse entre opciones (52,6 %) que no saber qué estudiar (28,8 %). Y un porcentaje de compatibilidad afirmaría una validez que el instrumento no tiene en Chile (intercambio T5). *Jorge.*

**4. ¿Por qué solo la UdeC?** Porque su oferta 2027, el arancel 2026 (Decreto U. de C. 2025-158) y las duraciones se pudieron verificar dato por dato: 91/91 aranceles y 89/91 duraciones con fuente. Un catálogo nacional exige fuentes y convenios fuera del alcance. *Lucas.*

## Requisitos, alternativas y diseño

**5. ¿Cuántos requisitos tienen y cuántos se cumplen?** 27 RF: el MVP de E1 (RF-01 a RF-11) completo, 25 implementados con prueba y 2 (RF-16 y RF-17, el ranking) excluidos a propósito, con una prueba que verifica que el ranking no existe. 21 RNF y 9 restricciones. *Benjamín.*

**6. ¿Qué pasó con el instrumento de intereses?** La ficha propia de 12 ítems no tenía evidencia psicométrica (riesgo R14). En E4 se cambió por el Mini-IP oficial de O*NET, en español y sin modificar, bajo CC BY-ND 4.0 y con un hash único en código y documentos (iteración I4). *Benjamín.*

**7. ¿Por qué un monolito y no una API separada o microservicios?** Por calendario y mantenibilidad: la API separada costaba 60 de las 100 HH de holgura y un segundo artefacto que operar. La matriz dio 3,95 contra 3,60 y 2,20. Se reabre si aparece un segundo cliente, como una app móvil. *Benjamín.*

**8. ¿La matriz es objetiva?** No: los pesos y las notas son juicios de ingeniería derivados de las restricciones. Lo que sí está medido es su robustez: gana en 10 000 de 10 000 corridas con pesos ±50 %, y en el 78 % si cada nota varía ±1. *Benjamín.*

**9. ¿Cuál fue la iteración más importante?** El paso de SQLite a PostgreSQL con la CI obligatoria sobre PostgreSQL (I5). La CI encontró dos defectos que SQLite ocultaba (D-04 y D-05) y con 50 sesiones el p95 quedó en 281,6 ms. *Benjamín.*

**10. Nombren un intercambio en la forma exigida.** Se sacrificó mostrar el avance de cursos con menos de 10 autorizaciones para que ningún estudiante sea identificable ante su colegio, en razón de RC-03 (régimen de datos de menores). Hay ocho en el informe (§3.8). *Benjamín.*

**11. ¿Por qué la cola está en la base y no en un broker?** El volumen esperado son decenas de trabajos al día y cabe con holgura; un broker agregaría infraestructura y costo (T3). La interfaz `enqueue`/`handler` permite migrar sin tocar los handlers. *Benjamín.*

## Datos, privacidad y ciencias aplicadas

**12. ¿Qué datos guardan del estudiante?** Alias, hash de la contraseña, tramo de edad, versión del aviso aceptado, respuestas cifradas, perfil, prioridades, guardados y comparación. No pedimos nombre, RUT, correo, fecha de nacimiento, género ni colegio de origen. *Mauro.*

**13. ¿Y si un menor de 14 años declara más edad?** Es la limitación L-05: el tramo es autodeclarado. Los menores de 14 solo entran por invitación del colegio, que registra la autorización del representante. La DPIA lo deja como riesgo residual medio. *Mauro.*

**14. ¿Cómo garantizan que el colegio no identifica a nadie?** El panel muestra agregados solo si 10 o más estudiantes autorizan, con supresión complementaria, y nunca respuestas, perfiles ni comparaciones. Está probado con pruebas negativas entre cuentas y entre colegios. *Mauro.*

**15. ¿Qué protege AES-256-GCM?** Confidencialidad e integridad de cada respuesta. Los datos asociados (proceso, ítem y versión) impiden trasplantar una respuesta válida a otro proceso. Límite: no cifra toda la base; prioridades y comparaciones dependen del cifrado en reposo del proveedor. *Mauro.*

**16. ¿Y la reutilización del nonce?** Con 10 800 respuestas por clave, la probabilidad de colisión es ≈ 7,4 × 10⁻²², muy por debajo del límite de NIST de 2³² cifrados por clave. Además hay rotación de claves (`rotar_clave_respuestas`). *Mauro.*

**17. ¿Qué defecto encontró el análisis criptográfico?** El segundo factor del personal no limitaba intentos: con la contraseña, el TOTP se adivinaba en ≈ 1,9 h. Se corrigió en `f087491` con 5 intentos por 15 min y 100 por 30 días; la probabilidad de acierto en 30 días baja a ≈ 3 × 10⁻⁴. *Mauro.*

**18. ¿Las pruebas demuestran la normalización?** No: la justifican las dependencias funcionales y las claves (BCNF bajo las dependencias declaradas). Las pruebas observan consecuencias: un lote duplicado o una autocomparación fallan en la base, no solo en la aplicación. *Mauro.*

**19. ¿Cómo se borra a alguien de un respaldo?** No se edita el respaldo: cada supresión deja una lápida (HMAC del identificador) y `restaurar` vuelve a aplicar las supresiones posteriores al respaldo. Está probado. *Mauro.*

**20. ¿Qué ley aplica?** La Ley 19.628 vigente y su reforma por la Ley 21.719, cuya vigencia la Ley 21.855 postergó al 15-10-2027. El diseño se ajustó desde ya a la ley reformada. Límite: no hay revisión legal profesional; bloquea el piloto (G3). *Mauro.*

## Verificación, capacidad y validación

**21. ¿Qué significa 88 % de cobertura?** Líneas y ramas del código ejecutadas por las 183 pruebas (2 528 de 2 804 líneas). Lo que se exige es el 90,7 % de ramas críticas (245 de 270), sobre la meta de 90 %. No es porcentaje de requisitos ni calidad de los casos. *Diego.*

**22. ¿Qué mide el p95 de 281,6 ms?** El percentil 95 de duración por acción con 50 sesiones autenticadas durante 600 s, 70 % lecturas y 30 % escrituras, sobre PostgreSQL local: 30 000 acciones y 0 fallas. Límite: no es la latencia de la red de un colegio. *Diego.*

**23. ¿Por qué 200 sesiones no cumplen?** Por CPU: con 9,9 ms de CPU por operación, dos CPU no pasan de ≈ 202 op/s y se midieron 168–172 op/s con la CPU al 91 %. El p95 fue 1 638 ms contra la meta de 1 500. *Diego.*

**24. ¿Cómo saben que tres instancias bastan?** No lo sabemos: es una predicción de la ley de utilización con ρ ≤ 0,6, y queda por verificar en el proveedor (M-04). El modelo se contrastó con la saturación local y sobrestima la capacidad en 15–17 %. *Diego.*

**25. ¿Cero violaciones de axe prueba WCAG AA?** No: cubre los criterios automatizables en 18 pantallas. Falta la revisión con lector de pantalla (NVDA y Orca, M-08), por eso U01 queda parcial. *Diego.*

**26. ¿Qué RNF no se cumplen?** D01 (disponibilidad) no está acreditado porque no hay hosting, y siete son parciales: R01, D02, S03, S05, U01, P01 y P02. Los otros 13 se cumplen en lo medido, incluido U02 tras la validación de uso. *Diego.*

**27. ¿Qué defectos encontraron?** Trece, cada uno con el mecanismo que lo detectó: por ejemplo, D-01 solo en el navegador, D-04 y D-05 solo en PostgreSQL y D-12 solo en el análisis cuantitativo. Las limitaciones abiertas son L-01 a L-11. *Diego.*

**28. ¿Cómo fue la validación de uso?** Cinco adultos externos al equipo, con consentimiento registrado, hicieron las cinco tareas del protocolo (25 registros en `docs/E4/validacion_usuarios.csv`). 4 de 5 completaron la comparación sin ayuda (80 %, el umbral de RNF-U02), con mediana de 220 s (170–260). 24 de 25 tareas se completaron y 20 de 25 sin ayuda. *Diego.*

**29. ¿Qué aprendieron de quien no lo logró?** P05 necesitó ayuda para buscar, comparar y administrar la cuenta, y no completó la comparación. La pantalla de comparar es la primera mejora. Límite: muestra intencional de adultos, no de estudiantes; se repite con 3.º–4.º medio en el piloto. *Diego.*

**30. ¿Qué validación sí hicieron?** La del concepto en mayo (156 estudiantes y 36 apoderados) y una encuesta a 10 compradores potenciales: 10/10 interés en evaluarla y 7/10 prefieren CLP 6 000–8 000 por estudiante. Es una señal de interés, no de compra. *Diego.*

## Costos, operación y continuidad

**31. ¿Cuánto costó el proyecto?** CLP 0 de caja frente a CLP 100 000 presupuestados: CI gratuita y sin hosting, y parte de lo no gastado es lo no hecho. En horas, solo un integrante registró las suyas (88 HH, +10 %); no inferimos horas desde los commits. *Lucas.*

**32. ¿De dónde sale la tarifa por hora?** Del ingreso de egresados de Informática publicado por Admisión UdeC (CLP 2,5–3,0 millones al mes) dividido por 182 h: CLP 13 736–16 484 por hora. Es costo de oportunidad, no salario pagado. *Lucas.*

**33. ¿Cuánto cuesta operar?** Un piloto con un colegio, ≈ USD 56 al mes (web de 1 vCPU, worker, PostgreSQL y respaldos), con precios públicos de Render del 10-12-2026. Con soporte, CLP 3 700–4 150 por estudiante al año. *Lucas.*

**34. ¿Es viable comercialmente?** La infraestructura no es la barrera: con el contrato mínimo de CLP 450 000 al año, el equilibrio son 4 colegios. Lo que falta saber es si pagan, cuánto cuesta la asesoría legal y si el producto se entiende sin ayuda. *Lucas.*

**35. ¿Quién lo opera después del semestre?** Hay titulares propuestos por rol (operador, responsable técnico, de datos, custodios de claves y verificación de releases), pendientes de aceptación. La titularidad del software está sin decidir. *Lucas.*

**36. ¿Cómo prueban los respaldos?** En cada push, la CI respalda, restaura 360 procesos sintéticos en PostgreSQL y verifica que las supresiones se reaplican. La base se restauró en 0,188 s; el respaldo diario alerta si pasan más de 26 h. *Lucas.*

## Ética, licencias e IA

**37. ¿Pueden usar el Mini-IP para sugerir ocupaciones?** La licencia CC BY-ND permite usarlo sin modificar. Si calcular y sugerir cuenta como «extensión», O*NET exige su Developer License: la consulta se envió el 10-12-2026 y no hay respuesta (riesgo R16). *Jorge.*

**38. ¿El repositorio tiene licencia?** No: sin licencia declarada rigen todos los derechos reservados (Ley 17.336). Decidir la titularidad (PI-1) es requisito para continuar. *Jorge.*

**39. ¿Cuánto hizo la IA?** Parte del código y de los documentos, declarado en el Anexo H. Todo pasa por la CI, las pruebas y los ADR. No se generaron participantes, firmas, horas ni actas, y defender lo entregado es responsabilidad del equipo (riesgo R17). *Jorge.*

**40. ¿Qué harían distinto?** Validar antes, en S12–13, sobre el primer recorrido navegable (la validación llegó al cierre); registrar horas y actas cada semana; fijar el instrumento y su licencia antes de programar la puntuación; correr la CI sobre la base de producción desde el primer commit. *Jorge.*

## Preguntas de presión

**41. «Eso no es un test vocacional».** Correcto: es una exploración de intereses con un cuestionario oficial y una comparación factual. La pantalla dice que no es un diagnóstico. *Benjamín.*

**42. «Cinco personas no prueban nada».** Correcto para extrapolar: no lo hacemos. Sirven para lo que exige el protocolo, detectar problemas de uso y verificar el umbral de 4 de 5, y ya mostraron qué mejorar. *Diego.*

**43. «¿La demo es real o grabada?»** Real, sobre la versión congelada con datos sintéticos. Si se usa el entorno de respaldo se declara; el video solo con autorización previa. *Lucas.*

**44. «¿Quién hizo cada parte?»** Los roles, las PR y los commits están en el repositorio y en el Anexo G. No atribuimos a personas los commits del agente ni horas que no se registraron. *Jorge.*

**45. «¿Por qué deberían aprobarlos si faltan cosas?»** Porque el alcance está declarado, la evidencia es reproducible con comandos y las brechas están escritas con su tratamiento. La rúbrica valora declarar limitaciones sin eufemismos. *Jorge.*
