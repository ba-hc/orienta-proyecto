# Orienta v1.0.1 · notas de la release

Segunda release de Orienta (Grupo 9, Proyecto Informático UdeC). Incorpora las duraciones de carrera, la consulta a O*NET y el cierre de la Fase 0 con su paquete de ejecución.

**Estado honesto:** el software se puede desplegar y operar con datos sintéticos (gate técnico **GO**). El uso con estudiantes reales y la venta siguen en **NO-GO** hasta cerrar los bloqueos legales, de validación y de licencia listados en [`docs/release/gates.md`](https://github.com/ba-hc/orienta-proyecto/blob/v1.0.1/docs/release/gates.md). **La validación de usuarios (ACA-03) queda pendiente por decisión del coordinador**; la rama `Diego` con las 5 sesiones sigue intacta en `origin/Diego` para cuando el equipo decida retomarla.

## Qué incluye respecto a v1.0.0

- **Datos (DATA-01, #5):** duración nominal en 89 de 91 ofertas UdeC 2027 (antes 3/91), leída de las fichas oficiales de admisión UdeC el 10-12-2026, con extracto curado y SHA-256 por fila. Cotejo de duraciones (88 filas) y aranceles (92 filas) contra la ficha oficial y el Decreto U. de C. 2025-158; la diferencia 92/91 se explica por 4 filas del decreto sin oferta 2027. Extracto incluido en la imagen Docker.
- **Licencia y consulta O*NET (BIZ-01, #19):** borrador de consulta a O*NET sobre la licencia aplicable al Mini-IP (LI-1), enviada el 10-12-2026; registro en `docs/release/ejecucion/registro_envio_onet.md`.
- **Release y verificación (REL-01, #21):** tag `v1.0.0` y release de GitHub sobre `a883e19`; PR #41 mergeado (`93a478f`); verificación en seco 180 filas válidas, 89/91 duración, 91/91 arancel, lote `1` no revertido; gates G0–G5 con evaluación y decisión registrada.
- **Evidencia (#28, SCI-04):** E2E (6/6) y auditoría web (18 pantallas, 0 violaciones axe 4.14.1) regenerados sobre `93a478f`; `PROD01_Cierre.md` con PR, SHA, revisor y HH.
- **Paquete de ejecución:** `docs/release/ejecucion/` con CHECKLIST, cotejos, revisiones y 17 archivos de evidencia; los registros HH y reflexiones individuales de Jorge, con plantillas para los demás integrantes.

## Evidencia (CI en `main`)

- `verificar`: PostgreSQL 17, 181 pruebas, cobertura 88 % global y 90,8 % en ramas críticas, rollback de esquema, `check --deploy` sin advertencias.
- `docker`: build, release, cola, respaldo, restauración y alertas.
- `e2e`: Chromium, Firefox y WebKit a 1440 y 360 px, recorrido del estudiante y del panel institucional; axe con 0 violaciones en 18 pantallas.
- Carga local en PostgreSQL: 50 sesiones con p95 de 282 ms y 0 fallas.
- `pip-audit` sin vulnerabilidades; SBOM CycloneDX en `docs/release/sbom-runtime.cdx.json`.

## Pendientes (dependen de personas o terceros)

- **Confirmación de los cotejos y la revisión:** Diego y Mauro comentan desde sus cuentas en #5, #14 y #28.
- **Validación de usuarios (ACA-03, #15):** el equipo decide si integra la rama `Diego` o la deja pendiente.
- **Respuesta de O*NET (LI-1):** enviada el 10-12-2026; respuesta y revisión jurídica pendientes.
- **Gate G1:** la registra el equipo tras el ensayo y la fecha oficial de la defensa.
- **Fases 3–6:** snapshot O*NET, revisión legal, psicometría, hosting, pentest y firma de gates.
