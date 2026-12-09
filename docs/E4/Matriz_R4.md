# Matriz R4 · trazabilidad del informe final

Fuente de los criterios: [R4, páginas 8–10](../fuentes/Rubricas_Proyecto_Semestral.pdf). Pesos: C1 10 %, C2 8 %, C3 12 %, C4 10 %, C5 10 %, C6 10 %, C7 12 %, C8 8 %, C9 6 %, C10 6 %, C11 5 %, C12 3 %.

Estados: `sólida` cuando la evidencia existe y es verificable; `parcial` cuando cubre parte o depende de un insumo humano; `pendiente` cuando no hay evidencia suficiente. No es una nota ni una autoevaluación oficial.

| Criterio | Evidencia principal | Estado | Brecha / qué falta | Revisión |
| --- | --- | --- | --- | --- |
| C1 · Problema, contexto y factores del entorno (10 %) | SRS E1, [reanálisis de encuestas](../E3/Encuestas_Reanalisis.md), [fuentes públicas](../E3/Fuentes_Publicas.md), dossier E2 §1 | Parcial | Conectar explícitamente factores sociales, económicos y de salud/bienestar con decisiones; revisar estado del arte | Benjamín / Jorge |
| C2 · Requisitos y restricciones finales (8 %) | [SRS E3](../E3/SRS_IEEE830_E3.md), [trazabilidad](../E3/Trazabilidad_RF_RB.md), [matriz de requisitos](../H1/Matriz_Requisitos.md) | Parcial | Congelar RF/RNF con ACA-02; resolver RF-02; justificar cambios respecto de E1 | Benjamín |
| C3 · Espacio de soluciones, evaluación y decisión (12 %) | [Dossier E2 §3–4](../antecedentes/Dossier_E2_Completo.md), [matriz](../antecedentes/Matriz_Decision_E2.csv), [diseno_e2.json](../antecedentes/diseno_e2.json) | Sólida | Actualizar supuestos 2027 y declarar que los pesos son juicios, no mediciones | Jorge |
| C4 · Iteración del diseño y trade-offs (10 %) | [Respuesta docente e iteraciones](../E3/Respuesta_Docente_Iteraciones.md), dossier §8.1, [defectos](../E3/Defectos.csv) | Parcial | Completar la bitácora ADR con fechas y efectos verificados; distinguir iteración de avance | Jorge |
| C5 · Matemática, ciencias y ciencias de la ingeniería (10 %) | [Ciencias de la ingeniería](../E3/Ciencias_Ingenieria.md), [modelos](../modelos/Modelo_Datos.png), [esquema E2](../antecedentes/modelos/esquema_logico.sql) | Sólida | Mantener supuestos y límites; no presentar 3FN como prueba automática ni AES-GCM como certificación | Mauro / Lucas |
| C6 · Arquitectura, implementación y despliegue (10 %) | [SRS E3 §2 y §5](../E3/SRS_IEEE830_E3.md), [C4](../modelos/C4_Contenedores.png), [README](../../README.md) | Parcial | Separar entornos y documentar PostgreSQL/rollback (ENG-01); el despliegue actual es local | Mauro |
| C7 · Verificación, validación y trazabilidad (12 %) | [RNF](../E3/RNF_Mediciones.md), [pruebas](../../evidencia/pruebas.log), [cobertura](../../evidencia/cobertura.json), [E2E](../../evidencia/e2e.json), [validación](../E3/Validacion_Usuarios.md) | Parcial | Repetir regresiones y RNF en el corte final; ejecutar validación con personas; completar matriz RF↔prueba↔componente↔estado | Mauro / Guti |
| C8 · Análisis económico y gestión de recursos (8 %) | [Costos E3](../E3/Costos_Riesgos_Plan.md), [Costos E4](gestion/Costos.md), [riesgos](gestion/Matriz_Riesgos.md) | Parcial | Registrar HH reales por rol, desviaciones y costo de operación con cotización | Jorge |
| C9 · Ética, legalidad y responsabilidad (6 %) | [Exposición y licencias](../H1/Exposicion_y_Licencias.md), [Declaración IA](../E3/Declaracion_IA_Licencias.md), [validación](../E3/Validacion_Usuarios.md) | Parcial | Resolver licencia, marca, datos de menores y metadatos; declarar lo que no se hará | Benjamín / Jorge |
| C10 · Operación, mantención y continuidad (6 %) | [Runbook](../E3/Costos_Riesgos_Plan.md), [restauración](../../evidencia/restauracion.json), [restauración herramienta](../../herramientas/medir_restauracion.py) | Parcial | Designar responsable, periodicidad de respaldo, monitoreo e incidentes; deuda técnica con dueño | Mauro |
| C11 · Conclusiones y aprendizaje autónomo (5 %) | [Diagnóstico H2](../H1/Diagnostico_H2.md), [bitácora E4](gestion/Bitacora_E4.md) | Pendiente | Escribir conclusiones con evidencia y reflexión individual; no generalizar desde el agente | Jorge |
| C12 · Comunicación escrita y correspondencia ABET (3 %) | Este informe, [Manifiesto](Manifiesto_Paquete.md), [Declaración IA](Declaracion_IA_E4.md) | Parcial | Completar tabla ABET F.2, referencias uniformes y revisión de estilo; falta edición final | Jorge |

## Cómo se cierra

1. Cada revisor confirma su fila y adjunta el archivo o commit que la respalda.
2. Las filas `parcial` no se convierten en `sólida` por redacción; necesitan evidencia nueva o una reducción de alcance explícita.
3. Las filas `pendiente` se completan o se declaran como limitación en el informe.
4. La matriz se exporta al PDF final y se conserva en Markdown como fuente.
