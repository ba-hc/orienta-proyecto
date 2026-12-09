# Banco de preguntas E5

Preguntas probables y respuestas de referencia. Cada respuesta incluye el límite que no debe cruzarse. No se leen textualmente en la defensa; se usan para estudiar y para asignar responsable.

## Problema y contexto

**1. ¿Qué problema resuelve Orienta y a quién afecta?** A un estudiante de 3.º/4.º medio que debe explorar intereses y comparar ofertas con información dispersa. Afecta también a apoderados y orientadores. Límite: no afirmamos reducir abandono ni mejorar resultados vocacionales; eso no se midió. *Jorge.*

**2. ¿La encuesta E1 es representativa?** No. Es una muestra de conveniencia de 156 estudiantes y 36 apoderados, reanalizada sin inventar respuestas. Describe el problema de esa muestra, no la prevalencia nacional. *Jorge.*

**3. ¿Por qué no hay un test vocacional validado?** Porque usar un instrumento propietario exige licencia y validación que no tenemos. La ficha de 12 ítems es original y exploratoria; no es Mini-IP ni RIASEC. RF-02 sigue sin cerrarse. *Benjamín.*

**4. ¿Qué factores del entorno consideraron?** Sociales (primera generación, presión familiar), económicos (aranceles y empleabilidad con períodos distintos), éticos (menores, datos) y ambientales (infraestructura local de bajo consumo). Límite: no todos se conectaron con una medición de efecto. *Jorge.*

**5. ¿Por qué el catálogo es de la UdeC y no nacional?** El alcance académico se acotó a una universidad con publicación 2027 verificable. Un catálogo nacional exige fuentes, convenios y validación que no están en el proyecto. *Lucas.*

## Requisitos y alcance

**6. ¿Cuántos RF y RNF tienen?** 19 RF (17 de E1 más RF-18 y RF-19), 21 RNF, 10 reglas de negocio y 7 restricciones de diseño. *Benjamín.*

**7. ¿Qué pasó con RF-02?** E1 pedía un instrumento autorizado; E4 usa una ficha original no validada. No declaramos equivalencia. La decisión de reducir alcance o cambiar el requisito es humana y sigue pendiente. *Benjamín.*

**8. ¿Por qué agregaron RF-18 y RF-19?** RF-18 corrige la importación para que sea atómica e idempotente; RF-19 agrega supresión propia con confirmación literal y cascada. Son correcciones trazadas, no funciones inventadas. *Benjamín.*

**9. ¿Qué quedó fuera?** Exportación, panel institucional, chat de IA, pago, ranking y recomendación automática. Se priorizó el recorrido Must, privacidad, procedencia y verificación. *Jorge.*

**10. ¿Cómo sabemos que los requisitos se cumplen?** Hay una matriz RF→regla→RNF→componente→prueba, con estado por fila. Varias filas son parciales y se declaran. La matriz no es una nota ni una certificación. *Benjamín.*

## Alternativas y diseño

**11. ¿Por qué un monolito y no microservicios?** Por costo operativo, cinco roles académicos y necesidad de verificar el recorrido sin integración externa. La separación se evaluó y se descartó por operación e integración sin equipo dedicado. *Benjamín.*

**12. ¿La matriz ponderada es objetiva?** No. Los pesos son juicios de ingeniería derivados de requisitos y restricciones. La matriz hace explícitos los criterios y permite reconstruir la decisión; no es un benchmark. *Benjamín.*

**13. ¿Cuál fue el trade-off principal?** Elegir monolito propio para obtener control y verificabilidad, sacrificando elasticidad y separación de despliegues. Se aceptó por el contexto académico y la operación local. *Jorge.*

**14. ¿Por qué SQLite y no PostgreSQL?** Porque la ejecución académica es local, independiente y de bajo costo. SQLite cumple el escenario medido; no se presenta como equivalente para operación multiinstancia. PostgreSQL sigue sin probarse. *Mauro.*

**15. ¿Qué cambió desde E2?** Se pasó de una PoC con estado en JSON a un monolito con persistencia, importación atómica, supresión y controles de acceso. La PoC se conserva como antecedente, no como MVP. *Mauro.*

## Ciencias de la ingeniería

**16. ¿Las pruebas demuestran 3FN?** No. Las dependencias funcionales y las claves justifican la descomposición; las pruebas observan consecuencias como unicidad, integridad y borrado consistente. El razonamiento depende del dominio acotado. *Mauro.*

**17. ¿Qué evita perder procedencia al actualizar una fuente?** Source tiene identidad por URL y hash. Una revisión nueva crea otra fuente y conserva la anterior; oferta y dato apuntan a su fuente concreta. *Mauro.*

**18. ¿Qué protege AES-GCM?** Confidencialidad e integridad de la respuesta con clave privada, nonce aleatorio y datos asociados al proceso, ítem y versión. No protege un host comprometido ni cifra todo SQLite. *Mauro.*

**19. ¿Se puede copiar un ciphertext entre estudiantes?** No: la etiqueta autentica datos asociados que incluyen proceso e ítem. El mismo ciphertext con otro contexto no valida. Hay prueba negativa. *Mauro.*

**20. ¿La cota de colisión de nonce es una garantía?** Es una estimación para 4.320 respuestas bajo una clave. No justifica reutilizar nonce ni operar indefinidamente con la misma clave. *Mauro.*

**21. ¿Qué modelo de datos sostiene la comparación?** Offer, Datum, Priority, SavedOffer y Comparison con claves y restricciones. La comparación recorre un conjunto fijo de dimensiones; no suma conveniencia ni produce un ganador. *Mauro.*

## Verificación y RNF

**22. ¿Qué significa 98,34 % de cobertura?** Cobertura de líneas del código probado: 414/421; ramas 89/92 (96,74 %). No significa 98 % de requisitos ni calidad de casos. *Diego.*

**23. ¿Qué mide el p95 de 697,2 ms?** El percentil 95 de duración por operación HTTP en un host local, 50 sesiones autenticadas, 70/30 lectura/escritura, una operación por segundo por sesión, durante 600 s. No es latencia escolar. *Diego.*

**24. ¿Cuál es el denominador de errores?** 30.000 operaciones: 21.000 lecturas y 9.000 guardados. Se reportan 5xx y fallos de contrato por separado. *Diego.*

**25. ¿Cero violaciones de axe prueba WCAG AA?** No. Cubre criterios automatizables en 12 pantallas y versiones concretas. Foco, lector de pantalla, zoom y comprensión requieren revisión manual. *Diego.*

**26. ¿La restauración demuestra RPO de 24 horas?** No. Demuestra recuperación íntegra de un snapshot y un RTO local de 0,496 s. No demuestra respaldo automático cada 24 horas ni purga tras supresión. *Diego.*

**27. ¿Qué RNF quedan no acreditados?** D01 (disponibilidad mensual), S03 (TLS y cifrado integral) y U02 (validación con usuarios). También hay parciales: R01, D02, S05, U01 y P01/P02. *Diego.*

**28. ¿Los defectos abiertos están ocultos?** No. D06 (uso externo) y D07 (TLS/cifrado integral) siguen abiertos y se declaran. D01–D05 y D08 están cerrados con evidencia. *Diego.*

## Validación con usuarios

**29. ¿Cuántas personas validaron la aplicación?** Ninguna sesión de uso externo se ejecutó. El protocolo está listo y el CSV vacío. Las encuestas E1 no son usabilidad. *Lucas.*

**30. ¿Por qué no usaron tests o IA como validación?** Porque no son personas usando el flujo. Los tests verifican software; la validación mide comprensión, tareas y dificultades humanas. *Lucas.*

**31. ¿Qué haría válido el estudio?** Cinco tareas, consentimiento, registro de éxito sin ayuda, tiempos, errores y comprensión de faltantes/sin ganadora. La regla es 4/5 para RNF-U02. *Lucas.*

**32. ¿Pueden usar datos sintéticos para validar?** Sirven para demo y pruebas, no para afirmar adopción o usabilidad. La validación requiere participantes reales y tratamiento de datos. *Lucas.*

## Costos, riesgos y operación

**33. ¿Cuánto costó el proyecto?** No hay registro HH por integrante. Los desembolsos nuevos acreditados son CLP 0; se usó equipo y acceso existentes. Eso no es costo total cero. *Lucas.*

**34. ¿De dónde sale la valorización por hora?** De un rango de ingreso de egresados citado por Admisión UdeC, convertido a 182 h/mes. Es sensibilidad, no cotización ni salario pagado. *Lucas.*

**35. ¿Cuál es el riesgo más grave?** La combinación de datos de menores sin operación controlada y validación ausente. No se habilita un piloto por tener demo. *Jorge.*

**36. ¿Qué pasa si SQLite no escala?** Se evaluará PostgreSQL con migración y pruebas. No afirmamos que SQLite sirva para producción multiinstancia. *Mauro.*

**37. ¿Hay responsable de continuidad?** No hay responsable aceptado ni presupuesto. Existe runbook local y restauración probada; la operación institucional no está decidida. *Jorge.*

## Ética, licencias e IA

**38. ¿El repositorio tiene licencia?** No. `license: null` y no hay archivo LICENSE. Público no significa permiso de reutilización. La marca UdeC tampoco tiene permiso verificado. *Jorge.*

**39. ¿Cómo usaron IA?** Con agentes para código, pruebas, documentos y revisión. La declaración E4 registra alcance y límites; la responsabilidad académica sigue en el equipo. No se generaron participantes, firmas ni horas. *Jorge.*

**40. ¿Qué harían distinto?** Congelar requisitos y resolver RF-02 antes de construir la ficha; separar entornos desde el inicio; validar en paralelo; y registrar horas y actas durante el semestre. *Jorge.*

## Preguntas de presión

**41. «Eso no es un test vocacional».** Correcto: es una exploración de intereses con comparación factual. No usamos el término test validado ni diagnosticamos. *Benjamín.*

**42. «Sin validación, ¿para qué sirve?»** Sirve como demo académica verificada y como base para un estudio. No afirmamos eficacia. La validación es la siguiente condición, no un resultado. *Lucas.*

**43. «¿Por qué deberían aprobarlos si faltan cosas?»** Porque el alcance está declarado, la evidencia es reproducible y las brechas no se esconden. El criterio de la rúbrica valora trazabilidad y honestidad, no afirmaciones infladas. *Jorge.*

**44. «¿La demo es real o grabada?»** Es real, sobre la versión congelada y datos sintéticos. Si se usa respaldo, se declara. El video solo se usa con autorización. *Benjamín.*

**45. «¿Quién hizo cada parte?»** Los roles y commits están en el repositorio y en la bitácora. No atribuimos autoría humana a commits del agente ni horas que no se registraron. *Jorge.*
