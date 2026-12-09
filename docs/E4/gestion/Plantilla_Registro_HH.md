# Plantilla de registro HH

Sirve para registrar el trabajo propio por bloques, no para reconstruir horas de otras personas. Cada fila debe corresponder a un bloque real de trabajo con evidencia verificable. No se completa por inferencia desde commits, documentos o reuniones sin acta.

## Archivos

- [Registro_HH_Jorge.csv](Registro_HH_Jorge.csv): planilla personal de Jorge con 88 h registradas; editar solo si Jorge corrige una cifra.
- [Registro_HH.csv](Registro_HH.csv): resumen por integrante; se completa después del detalle.
- [Plantilla de acta](Plantilla_Acta.md) y [reflexión individual](Plantilla_Reflexion_Individual.md).

## Campos

| Campo | Qué escribir |
| --- | --- |
| `fecha` | Fecha real del bloque, en formato `AAAA-MM-DD` |
| `inicio` | Hora de inicio en 24 h, por ejemplo `18:30` |
| `fin` | Hora de término en 24 h |
| `horas` | Duración efectiva en decimal, descontando pausas; `1.50` son 1 h 30 min |
| `actividad` | Qué se hizo, con un verbo concreto |
| `issue` | Identificador de la issue (`ACA-01`, `ACA-04`, etc.) o `sin-issue` |
| `evidencia` | Ruta, commit, PR o URL que permite verificarlo |
| `modalidad` | `presencial`, `remoto` o `mixto` |
| `nota` | Dependencia, bloqueo o aclaración breve |

## Reglas

1. Un bloque por fila. Si se trabajó en dos frentes, se separan.
2. No se registran horas de otras personas ni se copian desde commits.
3. No se incluyen datos personales, credenciales, correos ni contenido confidencial.
4. La evidencia debe existir al momento de registrar; si no existe, se deja `pendiente` en la nota.
5. El tiempo del agente no es HH humana. Si se usó asistencia de IA, se declara en la reflexión, no se suma como hora del integrante.
6. Las pausas largas se descuentan. Si el bloque cruza medianoche, se anota en `nota`.
7. El total semanal se calcula sumando `horas`; no se redondea hacia arriba.
8. El resumen [Registro_HH.csv](Registro_HH.csv) se actualiza solo cuando el detalle personal está completo.

## Ejemplo de fila

La siguiente fila es solo una muestra de formato. **No es una hora registrada** y debe borrarse al usar la plantilla.

| fecha | inicio | fin | horas | actividad | issue | evidencia | modalidad | nota |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- |
| 2026-12-09 | 18:00 | 19:30 | 1.50 | Revisión del inventario E2 | ACA-01 | `docs/antecedentes/INVENTARIO.csv` | remoto | Ejemplo: borrar |

## Cierre

Antes de declarar el registro completo:

- [ ] Cada fila tiene fecha, horas y evidencia.
- [ ] El total por issue coincide con la suma de sus filas.
- [ ] El total personal coincide con la fila de `Registro_HH.csv`.
- [ ] No hay horas de otros integrantes ni datos personales.
- [ ] La reflexión individual referencia los mismos bloques.

Si falta una hora o una evidencia, se deja el registro como **parcial**. No se completa con una estimación presentada como hecho.
