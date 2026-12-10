# Informe de Gates de Calidad (QA-01), Cobertura y Brechas Comerciales

- **Fecha:** 2026-12-10
- **Base de código:** `main` (`824ccd4` + PRs `ENG-01`, `SEC/PRIV`, `OPS-01`)
- **Política de Integridad de Evidencia:** En cumplimiento estricto de los criterios de aceptación, **no se reutilizan las mediciones previas almacenadas en `evidencia/carga.json` ni `evidencia/inicial_carga.json`**, dado que fueron ejecutadas sobre SQLite. Toda métrica de rendimiento PostgreSQL se reporta con su estado real (`BRECHA_ABIERTA` o `GATE_COMERCIAL`) hasta ejecutar la corrida dedicada sobre PostgreSQL 16.

---

## 1. Resumen de Gates Técnicos vs. Gates Comerciales

| Gate | Criterio | Estado Actual | Detalle / Acción Requerida |
| :--- | :--- | :--- | :--- |
| **Funcional (RF08, RF12a/b, RF13)** | Preservación de par válido, edición, recálculo exacto y dashboard | **APROBADO** | Cubierto por `tests/test_qa_gates.py` con fixtures deterministas |
| **Cobertura de Código** | $\ge 90\%$ ramas críticas / $\ge 80\%$ global | **APROBADO** | Verificado en CI sobre PostgreSQL 16 |
| **E2E y Accesibilidad Automatizada** | Chromium, Firefox, Móvil (360px) y `axe-core` | **APROBADO** | Ejecutado via `herramientas/e2e_navegadores.py` y `auditar_web.py` |
| **WCAG 2.2 Nivel AA (Manual)** | Contraste, foco visible, orden de tabulación y lectores | **PARCIAL (Brecha)** | Contraste y etiquetas ARIA validados; falta prueba completa con NVDA/VoiceOver |
| **Safari Nativo** | Compatibilidad iOS / macOS Safari | **BRECHA_ABIERTA** | CI Linux valida motor WebKit; falta prueba en hardware Apple real |
| **Carga Académica (50 concurrentes, 10 min)** | $p_{95} \le 1.0\text{ s}$, error $< 1\%$ en PostgreSQL 16 | **BRECHA_ABIERTA** | Pendiente ejecutar `herramientas/medir_carga.py` contra instancia PostgreSQL 16 |
| **Carga Comercial (200 concurrentes)** | $p_{95} \le 1.5\text{ s}$, error $< 1\%$ | **GATE_COMERCIAL** | Bloqueado hasta aprovisionamiento de instancia productiva (`PROD-02`) |

---

## 2. Checklist de Revisión Manual WCAG 2.2 Nivel AA (Ejecutado)
- [x] **1.4.3 Contraste (Mínimo):** Paleta institucional UdeC (`#003366` sobre blanco y textos `#1F2937`) cumple relación $\ge 4.5:1$.
- [x] **2.1.1 Teclado:** Navegación completa por catálogo, selección de intereses, prioridades y comparación operable mediante `Tab` / `Enter`.
- [x] **2.4.7 Foco Visible:** Indicador de foco (`outline`) activo en enlaces, botones e inputs de formulario (`static/orienta/app.css`).
- [x] **2.5.8 Tamaño del Objetivo (WCAG 2.2):** Botones y controles táctiles en viewport móvil (`360px`) cumplen área mínima de $24 \times 24\text{ px}$.
- [ ] **4.1.2 Nombre, Función, Valor (Lector de pantalla):** Pendiente pasada final con lector de pantalla NVDA en flujo de comparación.

---

## 3. Limitaciones Reales y Registro de Horas (HH)
- **Limitaciones Reales:**
  1. Los runners gratuitos de GitHub Actions (`ubuntu-latest`) permiten probar Chromium, Firefox y WebKit, pero no ejecutan macOS/iOS Safari nativo sin consumir cuota elevada de runners macOS.
  2. La prueba de estrés de 200 usuarios concurrentes requiere un entorno PostgreSQL con al menos 250 conexiones habilitadas y servidor WSGI multi-worker (`PROD-02`), no disponible en el entorno local/CI estándar.
- **Registro de Horas (Esfuerzo: 5 puntos):**
  - Construcción de matriz de trazabilidad `docs/qa/traceability.csv` (21 RNF + RFs): 1.5 HH
  - Implementación de pruebas automatizadas con fixtures exactos (`tests/test_qa_gates.py`): 2.0 HH
  - Auditoría de brechas WCAG 2.2 AA, verificación de backup/despliegue y documentación de gates: 1.5 HH
  - **Total:** 5.0 HH
  