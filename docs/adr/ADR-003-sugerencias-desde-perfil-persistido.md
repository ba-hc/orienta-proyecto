# ADR-003 · Sugerencias de ocupaciones desde el perfil persistido

- **Estado:** aceptada
- **Fecha:** 2026-12-10
- **Issue:** PROD-03 (#27), con DATA-02 (#6) y SCI-02 (#3)

## Contexto

Hasta `824ccd4`, `/ocupaciones/sugerencias/` pedía escribir a mano los seis puntajes RIASEC. El estudiante ya tiene un `RiasecResult` versionado (`ONET-MINI-IP-ES-V1` / `RIASEC-SUM-V1`) cuando completa los 30 ítems, así que volver a escribirlo era redundante y además abría la puerta a pegar perfiles de otros instrumentos, cuyas escalas no son comparables.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Mantener la entrada manual para todos | Flexible | Perfiles no comparables; el estudiante ignora el suyo; no se sabe qué versión se usó |
| **B. Calcular desde el `RiasecResult`; entrada manual solo para personal** | Una sola fuente, versionada; el personal puede revisar mappings con perfiles de prueba | Quien no completa el cuestionario no ve sugerencias |
| C. Eliminar la entrada manual por completo | Superficie mínima | El personal pierde una forma de verificar mappings sin crear cuentas de prueba |

## Decisión

Se adopta **B**.

- **Fuente del cálculo:** los estudiantes ven solo sugerencias calculadas con su propio `RiasecResult`, con la versión del instrumento y del cálculo a la vista.
- **Perfiles sin sugerencias:** si el perfil está incompleto, es de la ficha heredada (`ORIENTA-EXPLORA-1`) o tiene otra versión de cálculo, no se calcula afinidad. Se muestra el estado con un enlace a `/intereses/`. El perfil plano conserva su mensaje y la navegación manual.
- **Modo manual:** `?modo=manual` solo existe para personal. A cualquier otra cuenta se le ignora el parámetro.
- **Independencia de las prioridades:** la afinidad (Pearson) se mantiene separada de las prioridades académicas, sin ranking forzado ni ganador.
- **Atribución:** la página muestra la atribución O*NET con la versión y la licencia de la base cargada.

## Consecuencias

- Las sugerencias son reproducibles: el mismo `RiasecResult` y los mismos mappings aprobados dan siempre el mismo orden (`tests/test_prod03.py`, `tests/test_data02.py`).
- Sin un snapshot O*NET licenciado ni mappings curados con doble revisión real (DATA-02), la página muestra «No hay sugerencias» y ofrece el catálogo manual. Es el comportamiento correcto: no se inventan correspondencias.
