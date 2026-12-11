# E4 · Informe final y cierre documental

**Versión 2.0 al 10/12/2026**, corte de la release `v1.0.0`. Actualiza la versión consolidada por Jorge del 09/12/2026. La validación con usuarios queda **pendiente** por decisión del coordinador.

## Índice

- [Informe final v3.0](Informe_Final.md) ([DOCX](Informe_Final.docx) · [PDF](Informe_Final.pdf)): resumen ejecutivo, ocho capítulos con la estructura del enunciado y anexos A–I. Figuras en [`figuras/`](figuras/); se regeneran con `herramientas/figuras_informe.py` y se exportan con `herramientas/exportar_informe.py`.
- [SRS v3.0](SRS_v3_Final.md) ([DOCX](SRS_v3_Final.docx) · [PDF](SRS_v3_Final.pdf)): alcance congelado, RF-01..27, MoSCoW, sensibilidad y ADR.
- [Matriz R4](Matriz_R4.md): 12 criterios, evidencia y brechas.
- [Manifiesto del paquete](Manifiesto_Paquete.md): documentos, siete artefactos, evidencia y hashes ([Paquete_E4.sha256](Paquete_E4.sha256)).
- [Validación con usuarios](validacion.md): protocolo listo; **sesiones pendientes**.
- [Declaración de IA](Declaracion_IA_E4.md).
- [Gestión E4](gestion/README.md): plan, riesgos, costos (con la cotización de operación), bitácora, HH y plantillas.
- [Preparación E5](../E5/README.md): guion, diapositivas y contingencia.

## Qué está cerrado

- El producto `v1.0.0` y su verificación en CI: PostgreSQL, Docker y E2E en tres motores de navegador.
- El SRS congelado, cuatro ADR y la sensibilidad de la matriz.
- La trazabilidad de los 21 RNF con SHA, fecha y entorno.
- La exportación del informe y el SRS a DOCX/PDF, con sus hashes.

## Qué falta (humano)

- Validación con usuarios (ACA-03), pendiente por decisión.
- Horas reales, actas y reflexiones individuales (ACA-04).
- Aprobación cruzada del SRS y revisión de cada área.
- Tabla ABET F.2 cotejada con el anexo del curso.
- Ensayo de la defensa (ACA-06).

## Verificación

```bash
python3 herramientas/verificar_e4.py
python3 herramientas/verificar_antecedentes.py
sha256sum -c docs/E4/Paquete_E4.sha256
```
