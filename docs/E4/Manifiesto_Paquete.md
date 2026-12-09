# Manifiesto del paquete E4

Corte: 09/12/2026. Paquete documental consolidado por Jorge. No sustituye la entrega oficial ni el paquete E3.

## 1. Documentos del informe

| Documento | Ruta | Estado |
| --- | --- | --- |
| Informe final (versión consolidada) | [Informe_Final.md](Informe_Final.md) | En revisión: capítulos de otras áreas |
| Matriz R4 | [Matriz_R4.md](Matriz_R4.md) | 12 criterios trazados; revisión por área en curso |
| Gestión, riesgos y costos | [gestion/](gestion/README.md) | Jorge registró 88 h; faltan los otros cuatro y las actas |
| Declaración de IA | [Declaracion_IA_E4.md](Declaracion_IA_E4.md) | Preparada para revisión |
| Este manifiesto | [Manifiesto_Paquete.md](Manifiesto_Paquete.md) | Vigente |

## 2. Siete artefactos

| # | Artefacto | Ubicación sustantiva | Qué demuestra | Límite |
| --- | --- | --- | --- | --- |
| 1 | Caso y stakeholders | [SRS E3 §2.3–2.4](../E3/SRS_IEEE830_E3.md), [encuestas](../E3/Encuestas_Reanalisis.md), [fuentes](../E3/Fuentes_Publicas.md) | Problema, afectados y evidencia del contexto | Encuesta de conveniencia; no representa al país |
| 2 | Requisitos priorizados | [SRS E3 §3–4 y §9.1](../E3/SRS_IEEE830_E3.md), [trazabilidad](../E3/Trazabilidad_RF_RB.md), [matriz H1](../H1/Matriz_Requisitos.md) | RF, RNF, restricciones y prioridad | RF-02 no conforme; congelamiento pendiente |
| 3 | Modelos y memoria de cálculos | [Ciencias](../E3/Ciencias_Ingenieria.md), [modelo de datos](../modelos/Modelo_Datos.png), [modelos E2](../antecedentes/modelos/) | 3FN/BCNF, AES-GCM, dimensionamiento y límites | Sin prueba formal de normalización ni certificación criptográfica |
| 4 | Tres soluciones | [Dossier E2 §3](../antecedentes/Dossier_E2_Completo.md), [SRS E3 §8](../E3/SRS_IEEE830_E3.md) | Tres arquitecturas comparables | Sin benchmark ni cotización |
| 5 | Matriz ponderada | [CSV](../antecedentes/Matriz_Decision_E2.csv), [XLSX](../antecedentes/Matriz_Decision_E2.xlsx), [dossier §4](../antecedentes/Dossier_E2_Completo.md) | Pesos, notas, descartes y sensibilidad | Juicios de ingeniería, no mediciones |
| 6 | Riesgos | [Matriz E4](gestion/Matriz_Riesgos.md), [costos y riesgos E3](../E3/Costos_Riesgos_Plan.md) | Riesgos, disparadores, mitigación y residual | P/I ordinales; sin frecuencias |
| 7 | Trade-offs | [Respuesta docente e iteraciones](../E3/Respuesta_Docente_Iteraciones.md), [dossier §8.1](../antecedentes/Dossier_E2_Completo.md) | Tres formulaciones con costo y restricción | Efecto verificado solo donde hay prueba |

## 3. Evidencia técnica enlazada

- [Pruebas](../../evidencia/pruebas.log), [cobertura](../../evidencia/cobertura.json), [E2E](../../evidencia/e2e.json), [accesibilidad](../../evidencia/auditoria_web.json), [carga](../../evidencia/carga.json), [restauración](../../evidencia/restauracion.json).
- [RNF](../E3/RNF_Mediciones.md) con método, resultado y veredicto por identificador.
- [Defectos](../E3/Defectos.csv) con estado y evidencia.
- [Paquete E3](../../entrega/manifest.json) y [ZIP](../../entrega/Orienta_E3_Completo.zip); no cubren H1, ACA-01 ni E4.
- [Paquete E2](../antecedentes/README.md) con [inventario](../antecedentes/INVENTARIO.csv) y [procedencia](../antecedentes/PROCEDENCIA_E2.md).

## 4. Reproducibilidad

```bash
# Enlaces y hashes del paquete E2
python3 herramientas/verificar_antecedentes.py

# Enlaces del paquete E4
python3 herramientas/verificar_e4.py

# Suite y cobertura del producto
.venv/bin/coverage run --branch --source=orienta manage.py test tests --noinput
.venv/bin/coverage report
```

El manifiesto E3 no se regenera: certifica el corte `e04eb2d`, no este documento. El paquete E4 se versiona en Git y se exporta a PDF/DOCX solo cuando el contenido esté revisado.

## 5. Qué falta para declararlo completo

- [ ] Capítulos de SRS/validación/operación revisados por sus responsables.
- [ ] Matriz R4 sin filas `pendiente` o con limitación declarada.
- [ ] Tabla ABET F.2 completa y verificable.
- [ ] Referencias uniformes y revisión de estilo.
- [ ] Exportación final a PDF/DOCX y hash del paquete.
- [ ] Revisión independiente y aprobación humana.
