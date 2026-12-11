# Defensa E5 · cambios desde que se prepararon las láminas

> **Histórico.** Esta hoja sirvió entre el 03-12 y el 10-12-2026. El [guion](Guion_Defensa.md) y las [diapositivas](Defensa_Final.pptx) del 10-12-2026 ya incorporan estos cambios y los de la release `v1.0.1`; donde las cifras difieran, valen las del guion.

Las láminas y el guion de E5 se generaron el 03/12/2026, antes de integrar ENG-01/02/03, PROD-02/03, DATA-01 y QA-01. Esta hoja lista lo que cambió en la release `v1.0.0` para que cada voz actualice su parte **antes del ensayo**. No reemplaza el ensayo ni el acta.

| Bloque del guion | Qué cambió | Dato que se puede mostrar o citar |
| --- | --- | --- |
| Producto y demo | Consentimiento con tramo de edad al crear la cuenta; sugerencias desde el perfil; panel institucional; página para establecimientos | Recorrido E2E de 6/6 en Chromium, Firefox y WebKit |
| Datos | Arancel 2026 oficial en las 91 ofertas; duración en 3/91 | Decreto U. de C. 2025-158; lotes revertibles |
| Arquitectura | PostgreSQL 17, Docker, worker, cola durable | ADR-001 a ADR-004; diagramas `docs/modelos/E4_*` |
| Calidad | 181 pruebas; 88 % global; 90,8 % de ramas críticas; carga de 50 sesiones con p95 281,6 ms y 0 fallas | `docs/qa/` |
| Privacidad | MFA del personal, k ≥ 10, exportación y supresión, Ley 21.855 (vigencia de la reforma: 15-10-2027) | DPIA, ASVS |
| Operación | Respaldos cifrados; restauración verificada (RTO 0,188 s); runbook | `evidencia/restauracion_postgresql.json` |
| Límites que hay que decir | Validación de usuarios pendiente; psicometría bloqueada; revisión legal sin aprobaciones; 200 sesiones no cumplen 1,5 s en local; gates G3/G4 en NO-GO | `docs/release/gates.md` |

**Entorno de la demo:** `docker compose` (README, sección «Despliegue con Docker y PostgreSQL») o el entorno local del README. Hay que defender el tag `v1.0.0`.
