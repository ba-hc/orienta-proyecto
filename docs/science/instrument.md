# Instrumento Vocacional: O*NET® Interest Profiler™ (Mini-IP)

**Issue asociado:** SCI-01 (#2)  
**Estado:** Documentado — pendiente revisión psicométrica y jurídica para uso fuera de entorno académico local.

## 1. Identificación y versión fijada

* **Nombre oficial:** O*NET® Interest Profiler™ Mini-IP (30 ítems, versión en español).
* **Autor / Titular:** U.S. Department of Labor, Employment and Training Administration (USDOL/ETA) — National Center for O*NET Development.
* **Fuentes primarias verificadas:**
  * Portal oficial en español *Mi Próximo Paso*: `https://www.miproximopaso.org/explore/ip`
  * Documentación técnica O*NET Resource Center: `https://www.onetcenter.org/IP.html` (actualizado al 2026-10-06)
  * Licencia oficial O*NET Career Exploration Tools: `https://www.onetcenter.org/license_tools.html` (verificado el 10-12-2026; la URL `license_cet.html` responde 404)
* **Versión fijada en repositorio:** `onet-mini-ip-es` (`1.0-official-es`).
* **Artefacto canónico:** `data/instrumento_mini_ip_es_v1.json`
* **SHA-256 del artefacto:** `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e`, sobre el archivo con finales de línea **LF**, que es lo que fija `.gitattributes` (`*.json eol=lf`) y verifica `orienta/riasec.py`. El valor `5d97758…` que figuraba antes corresponde al mismo contenido con finales CRLF (checkout en Windows). Se corrigió en SCI-04 (#28).
* **Fecha de captura y verificación:** 2026-12-07.

## 2. Licencia y atribución

Conforme a *O*NET® Career Exploration Tools Content License* (`https://www.onetcenter.org/license_tools.html`), el O*NET® Interest Profiler™ se distribuye bajo dos modalidades:

1. **CC BY-ND 4.0 (Uso sin modificaciones — modalidad aplicada en esta versión):** Permite copiar y redistribuir el instrumento verbatim siempre que se acredite la fuente original, se enlace la licencia (`https://creativecommons.org/licenses/by-nd/4.0/`) y no se redistribuyan versiones modificadas o extendidas.
2. **O*NET Tools Developer License (Uso con modificaciones o extensiones):** Requerida si en el futuro (`SCI-03`) se adaptan ítems al español chileno (p. ej., ítem 28 *"high school"*), lo cual obliga a validar psicométricamente el instrumento derivado y declarar explícitamente las modificaciones.

**Atribución literal obligatoria (en interfaz web e informes PDF):**
> This page includes information from the O*NET Career Exploration Tools by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY-ND 4.0 license. O*NET® is a trademark of USDOL/ETA.

**Reglas de marca registrada y fidelidad textual:**
* El símbolo `O*NET®` debe conservarse; el término "O*NET" debe emplearse siempre como adjetivo seguido del nombre genérico del producto (p. ej., *"cuestionario O*NET® Interest Profiler™"*), nunca como sustantivo, plural ni posesivo.
* Los 30 enunciados se almacenan verbatim respecto a *Mi Próximo Paso* (incluyendo expresiones originales como el ítem 6 *"Instala software..."* y el ítem 28 *"Enseñar una clase de high school"*).

## 3. Escala de respuesta y regla de puntuación

Cada ítem presenta una escala tipo Likert de 5 puntos:

| Valor | Etiqueta oficial |
| :---: | :--- |
| `0` | Me disgusta mucho |
| `1` | Me disgusta |
| `2` | No estoy seguro |
| `3` | Me gusta |
| `4` | Me gusta mucho |

* **Dimensiones (Modelo RIASEC de Holland):** Realista (`R`), Investigador (`I`), Artístico (`A`), Social (`S`), Emprendedor (`E`), Convencional (`C`).
* **Cálculo por dimensión:** Suma simple de los 5 ítems asignados a cada escala. Rango teórico por dimensión: `0` a `20` puntos.
* **Regla de completitud:** No se calcula ni despliega perfil RIASEC mientras existan ítems sin responder (< 30 respuestas válidas).

## 4. Clave oficial de ítems (1–30)

| # | Dimensión | Enunciado oficial |
| :-: | :-: | :--- |
| 1 | R | Construir gabinetes para cocinas |
| 2 | I | Elaborar nueva medicina |
| 3 | A | Escribir libros u obras de teatro |
| 4 | S | Ayudar a personas con problemas personales o emocionales |
| 5 | E | Administrar un departamento en una compañía grande |
| 6 | C | Instala software en las computadoras en una gran red |
| 7 | R | Reparar electrodomésticos |
| 8 | I | Estudiar maneras para reducir la contaminación del agua |
| 9 | A | Componer y hacer arreglos musicales |
| 10 | S | Orientar a las personas sobre carreras |
| 11 | E | Comenzar su propio negocio |
| 12 | C | Operar una calculadora |
| 13 | R | Ensamblar partes electrónicas |
| 14 | I | Realizar experimentos químicos |
| 15 | A | Crear efectos especiales para películas |
| 16 | S | Realizar terapia de rehabilitación |
| 17 | E | Negociar contratos comerciales |
| 18 | C | Mantener registros de envíos y recepción |
| 19 | R | Manejar un camión para entregar paquetes a oficinas y hogares |
| 20 | I | Examinar muestras de sangre con el uso de un microscopio |
| 21 | A | Pintar escenografías para obras de teatro |
| 22 | S | Hacer trabajo voluntario en organizaciones sin fines de lucro |
| 23 | E | Comercializar una nueva línea de ropa |
| 24 | C | Identificar el inventario de suministros con una computadora de mano |
| 25 | R | Probar la calidad de las partes antes de un envío |
| 26 | I | Desarrollar una mejor manera de predecir el estado del tiempo o clima |
| 27 | A | Escribir libretos para películas o programas de televisión |
| 28 | S | Enseñar una clase de high school |
| 29 | E | Vender mercancía en una tienda por departamentos |
| 30 | C | Colocar sellos, separar y repartir correo para una organización |

## 5. Límites de interpretación y registro de decisión

1. **Sin validación psicométrica chilena:** Las propiedades psicométricas publicadas por O*NET corresponden a población estadounidense. **No** se afirma validez de constructo, invariancia ni existencia de baremos normativos para estudiantes de enseñanza media en Chile; dicha evidencia queda condicionada a la ejecución y aprobación ética de **SCI-03**.
2. **Uso exclusivamente orientativo:** Los puntajes RIASEC expresan afinidad declarada hacia actividades laborales. No constituyen diagnóstico psicológico, predicción de rendimiento académico ni recomendación automática de carrera.
3. **Registro de revisión y pendientes:**
   * Revisión profesional psicométrica: *Pendiente de coordinación (SCI-03)*.
   * Revisión asesoría jurídica y registro opcional de desarrollador O*NET: *Pendiente antes de piloto institucional con estudiantes reales*.