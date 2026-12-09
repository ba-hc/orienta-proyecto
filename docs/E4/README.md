# E4 · Informe final y cierre documental

**Versión consolidada por Jorge al 09/12/2026.** La entrega oficial y la validación con personas corresponden al cierre del equipo.

## Índice

- [Informe final](Informe_Final.md): resumen ejecutivo, ocho capítulos y anexos.
- [Matriz R4](Matriz_R4.md): 12 criterios, evidencia y brechas.
- [Manifiesto del paquete](Manifiesto_Paquete.md): documentos, siete artefactos y reproducibilidad.
- [Declaración de IA](Declaracion_IA_E4.md): alcance, límites y responsabilidad.
- [Gestión E4](gestion/README.md): plan, riesgos, costos, bitácora, HH y plantillas.
- [Preparación E5](../E5/README.md): guion, diapositivas y contingencia; el ensayo se registra en el acta.

## Qué está cerrado

- El paquete E2 recuperado y verificado (ACA-01).
- La estructura del informe y la trazabilidad de los 12 criterios R4.
- Los siete artefactos identificados con su ubicación.
- La separación entre implementado, medido, validado y pendiente.

## Qué falta

- Capítulos revisados por ACA-02 (requisitos), ACA-03 (validación) y las issues técnicas.
- Horas reales, actas y reflexiones individuales (ACA-04).
- Tabla ABET F.2 cotejada con el anexo del curso.
- Revisión de estilo, referencias y exportación final.
- Revisión independiente y aprobación humana.

## Verificación

```bash
python3 herramientas/verificar_e4.py
python3 herramientas/verificar_antecedentes.py
```

El primer verificador comprueba los documentos E4, la matriz R4 y los enlaces locales. El segundo comprueba el paquete E2 y sus hashes. Ninguno reejecuta la suite del producto.
