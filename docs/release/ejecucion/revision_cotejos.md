# Revisión de cotejos · 10-12-2026

Detalle de los cotejos de duraciones y aranceles (checklist §1.2 y §1.3).

## 1.2 Duraciones (`cotejo_duraciones.csv`, 88 filas)

- **Revisor:** Diego (`ElPerroGuaton`), distinto de quien extrajo el extracto.
- **Método:** cada fila se contrastó contra el campo «Duración» de la ficha oficial de admision.udec.cl, junto al Codigo Demre y el campus de la oferta.
- **Resultado:** 88/88 filas con `coincide_si_no=si`. 0 discrepancias de valor.

### Cuatro casos con regla editorial (confirmados)

| Código | Oferta | Regla | Valor registrado | Decisión del revisor |
| --- | --- | --- | --- | --- |
| 13054 | Artes Visuales | Total al título profesional | 10 semestres | Confirmado: Productor/a Visual y Gestor/a Cultural, 10 semestres |
| 13055 | Astronomía | Total al título (5 años) | 10 semestres | Confirmado: 5 años = 10 semestres |
| 13058 | Traducción/Interpretación | Sin duración nominal única | nulo, no imputar | Confirmado: la ficha publica 9/10/12 según el título; no hay un único total |
| 13068 | Ingeniería Civil Primer Año Común | Sin duración nominal única | nulo, no imputar | Confirmado: la ficha no declara campo Duración |

## 1.3 Aranceles (`cotejo_aranceles.csv`, 92 filas)

- **Revisor:** Mauro (`mauromg18`).
- **Método:** cada fila se contrastó contra el PDF del Decreto U. de C. 2025-158 (monto anual 2026), verificando unidad y período.
- **Resultado:** 92/92 filas con `coincide_si_no=si`. 0 discrepancias de valor.

### Diferencia de denominador 92/91

El extracto trae 92 filas y el catálogo 91 ofertas 2027. La diferencia se explica por **4 filas del decreto sin oferta 2027 activa** en el catálogo:

| Fila del decreto | Decisión |
| --- | --- |
| INGENIERÍA CIVIL DE MATERIALES (Concepción) | No existe esa oferta entre las 91 de 2027. Se conserva la fila con la decisión registrada. |
| INGENIERÍA CIVIL INFORMÁTICA | Variante del decreto sin oferta propia 2027; mismo monto que Plan Común/Telecomunicaciones. |
| MEDICINA | Sin oferta 2027 activa en el catálogo. |
| PSICOLOGÍA | Sin oferta 2027 activa en el catálogo. |

Ninguna se borró: cada una queda documentada en `observaciones_revisor`. Las variantes de nombre (`AUDITORÍA`/`AUDITORIA`, `QUÍMICO(A)`/`QUÍMICO ANALISTA`) coinciden con la oferta del catálogo y no requieren unificación.

## Comentario en #5

Ambos cotejos se reportaron en el issue #5 con el total revisado, las discrepancias y la explicación de la diferencia 92/91.
