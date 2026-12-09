# Protocolo de Validación Psicométrica — Mini-IP (`ONET-MINI-IP-ES-V1`)

- **Estado del issue (`SCI-03` / `#4`):** En progreso / Pendiente de evidencia empírica y aprobaciones previas al reclutamiento. **No validado empíricamente en población chilena.**
- **Instrumento bajo evaluación:** O*NET® Interest Profiler™ Mini-IP en español (`ONET-MINI-IP-ES-V1`), 30 ítems en ciclo canónico `R-I-A-S-E-C` (5 ítems por dimensión), escala Likert `0..4`, puntuado mediante `RIASEC-SUM-V1` (`0..20` por escala).
- **Contexto de aplicación:** Chile (sujeto a coordinación con profesional psicométrico y autorización ética/legal previa al reclutamiento).

## 1. Gobernanza, ética y separación de datos

- **Aprobaciones previas:** Ningún reclutamiento de participantes humanos ni recolección de datos empíricos se ejecuta sin aprobación ética/legal correspondiente y canal autorizado de dictamen.
- **Separación estricta de datos:** Los datos de investigación se mantienen separados de los datos operativos de producción y nunca se suben microdatos, datos personales, secretos ni documentos confidenciales al repositorio.
- **Criterio de no cierre:** Si falta evidencia empírica o dictamen formal, el issue `#4` no se cierra ni el instrumento se presenta como validado.

## 2. Fases metodológicas planificadas

1. **Coordinación psicométrica y preregistro:** Validación metodológica con profesional psicométrico y preregistro del plan de análisis antes de procesar datos reales.
2. **Entrevistas cognitivas:** Revisión de comprensión, pertinencia léxica y ambigüedad de los 30 ítems en contexto chileno.
3. **Piloto:** Prueba inicial para verificar flujo de aplicación, tiempos, comprensibilidad y comportamiento técnico/operativo.
4. **Campo y retest:** Recolección de muestra principal y submuestra de retest según diseño aprobado.

## 3. Muestra, potencia y análisis previstos

- **Referencia muestral / potencia:** Justificar formalmente tamaño muestral y potencia estadística (referencia de trabajo: `400–600` casos según hipótesis y modelos planificados, sujeto a ajuste por profesional psicométrico).
- **Indicadores y modelos a evaluar con datos reales:**
  - Confiabilidad / consistencia interna (énfasis en coeficiente **omega** y métricas complementarias pertinentes).
  - Estructura factorial ordinal adecuada a ítems categóricos/ordinales (`0..4`).
  - Evidencia de validez convergente (y discriminante cuando proceda).
  - Estabilidad temporal (test-retest) e invariancia de medición / funcionamiento diferencial de ítems (DIF) cuando proceda por subgrupos.
- **Análisis sintético actual:** Hasta contar con datos reales supervisados, los scripts en `analysis/` operan únicamente con datos sintéticos reproducibles para probar pipelines y comportamiento matemático del scoring `RIASEC-SUM-V1`.

## 4. Limitaciones actuales y trazabilidad

- **Limitaciones reales:** A la fecha no se cuenta con muestra empírica chilena recolectada, análisis real supervisado ni dictamen formal de validación completado.
- **Trazabilidad:** Vincular commits/PRs, SHA correspondientes, horas hombre (HH) invertidas y revisión independiente cuando se incorporen evidencias formales.
