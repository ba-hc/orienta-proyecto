# Manifiesto del paquete E4

**Versión 2.0 · 10/12/2026.** Actualiza el manifiesto de Jorge (09/12/2026) al corte de la release `v1.0.0`. No sustituye la entrega oficial ni el paquete E3. Los hashes de los archivos exportados están en [`Paquete_E4.sha256`](Paquete_E4.sha256).

## 1. Documentos del informe

| Documento | Ruta | Estado |
| --- | --- | --- |
| Informe final v3.0 | [Markdown](Informe_Final.md) · [DOCX](Informe_Final.docx) · [PDF](Informe_Final.pdf) | Listo; estructura del enunciado y criterios R4; validación de uso declarada pendiente |
| SRS v3.0 | [Markdown](SRS_v3_Final.md) · [DOCX](SRS_v3_Final.docx) · [PDF](SRS_v3_Final.pdf) | Listo; falta la aprobación cruzada |
| Matriz R4 | [Matriz_R4.md](Matriz_R4.md) | Actualizada con la evidencia E4 |
| ADR | [ADR-001..004](../adr/) | Aceptadas |
| QA | [QA_Gates_Report](../qa/QA_Gates_Report.md), [traceability.csv](../qa/traceability.csv) | 21 RNF con SHA, fecha y veredicto |
| Privacidad y seguridad | [DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md), [ASVS 5.0](../security/ASVS_5_L2.md) | Borradores técnicos; falta revisión profesional |
| Operación | [Runbook](../operations/runbook.md) | Listo; falta el segundo operador |
| Comercial y legal | [Checklist legal](../commercial/legal-checklist.md), [oferta](../commercial/offer.md), [costos](../commercial/modelo_costos.md), [onboarding](../commercial/onboarding_y_soporte.md) | Sin aprobaciones legales |
| Release | [Gates G0–G5](../release/gates.md), [SBOM](../release/sbom-runtime.cdx.json), [CHANGELOG](../../CHANGELOG.md) | `v1.0.0` |
| Gestión, riesgos y costos | [gestion/](gestion/README.md) | Faltan HH, actas y reflexiones de cuatro integrantes |
| Declaración de IA | [Declaracion_IA_E4.md](Declaracion_IA_E4.md) | Vigente |

## 2. Siete artefactos

| # | Artefacto | Ubicación sustantiva | Qué demuestra | Límite |
| --- | --- | --- | --- | --- |
| 1 | Caso y stakeholders | [Informe §2](Informe_Final.md), [SRS E3 §2.3–2.4](../E3/SRS_IEEE830_E3.md), [encuestas](../E3/Encuestas_Reanalisis.md) | Problema, afectados y factores del entorno | Encuesta de conveniencia |
| 2 | Requisitos priorizados | [SRS v3.0](SRS_v3_Final.md) | RF-01..27 con MoSCoW, estado y prueba; 21 RNF trazados | Falta la aprobación cruzada |
| 3 | Modelos y memoria de cálculos | [Informe §4](Informe_Final.md), [modelos E4](../modelos/), [Ciencias](../E3/Ciencias_Ingenieria.md) | 3FN/BCNF, AES-GCM, scoring 0..20, Pearson, carga | Sin prueba formal de normalización ni certificación criptográfica |
| 4 | Tres soluciones | [Dossier E2 §3](../antecedentes/Dossier_E2_Completo.md) | Tres arquitecturas comparables | Sin benchmark |
| 5 | Matriz ponderada y sensibilidad | [CSV](../antecedentes/Matriz_Decision_E2.csv), [sensibilidad](../../evidencia/sensibilidad_matriz.json) | ALT-1 robusta: ±10 puntos, umbral EVO 20, Monte Carlo 10 000/10 000 | Pesos como juicios |
| 6 | Riesgos | [Matriz E4](gestion/Matriz_Riesgos.md), [DPIA §4](../privacy/DPIA_Inventario_Bases_Juridicas.md) | Riesgos con mitigación y residual | P/I ordinales |
| 7 | Trade-offs | [ADR-001..004](../adr/), [Informe §3.3](Informe_Final.md) | Costo → beneficio → restricción por decisión | — |

## 3. Evidencia técnica E4

- **Pruebas y cobertura:** [`cobertura_e4.json`](../../evidencia/cobertura_e4.json) (181 pruebas en la release; 88 % global; 90,8 % de ramas críticas).
- **E2E:** [`e2e_ci.json`](../../evidencia/e2e_ci.json) (CI, tres motores × dos anchos) y [`e2e_local_chromium.json`](../../evidencia/e2e_local_chromium.json).
- **Accesibilidad:** [`auditoria_web.json`](../../evidencia/auditoria_web.json).
- **Carga:** [50 sesiones](../../evidencia/carga_postgresql.json) y [200 sesiones](../../evidencia/carga_postgresql_200.json) en PostgreSQL, con operaciones crudas comprimidas.
- **Restauración:** [`restauracion_postgresql.json`](../../evidencia/restauracion_postgresql.json).
- **Dependencias:** [`pip_audit.json`](../../evidencia/pip_audit.json) y el [SBOM](../release/sbom-runtime.cdx.json).
- **Históricos E3:** `pruebas.log`, `cobertura.json`, `e2e.json`, `carga.json` y `restauracion.json`. Se conservan, pero no se reutilizan como evidencia E4.

## 4. Reproducibilidad

```bash
python3 herramientas/verificar_e4.py                 # enlaces del paquete E4
python3 herramientas/verificar_antecedentes.py       # paquete E2 y hashes
sha256sum -c docs/E4/Paquete_E4.sha256               # exportaciones E4
.venv/bin/coverage run --branch --source=orienta manage.py test tests --noinput
python3 herramientas/figuras_informe.py
.venv/bin/python herramientas/exportar_informe.py docs/E4/Informe_Final.md
python herramientas/exportar_documentos.py docs/E4/SRS_v3_Final.md --pdf
```

## 5. Qué falta para declararlo completo

- [x] Capítulos de SRS, validación y operación consolidados (la validación, declarada pendiente).
- [x] Matriz R4 sin filas «pendiente»; las parciales tienen su brecha declarada.
- [x] Exportación a DOCX/PDF y hash del paquete.
- [ ] Tabla ABET F.2 cotejada con el enunciado del curso.
- [ ] Revisión de estilo y aprobación humana de cada área.
- [ ] Validación con usuarios (ACA-03), pendiente por decisión.
