# REL-01 · Gates de lanzamiento y decisión go/no-go

- **Versión:** 1 · 10-12-2026 · Issue REL-01 (#21)
- **Release evaluada:** `v1.0.0`, que es el commit de `main` que incorpora las [notas de la release](notas_v1.0.0.md) (CI en verde en los cuatro jobs). El tag inmutable `v1.0.0` está creado y publicado, y la [release de GitHub](https://github.com/ba-hc/orienta-proyecto/releases/tag/v1.0.0) sigue esas notas.
- **Origen de los gates:** los issues mencionan G0–G5 (#2 «G0», #4 «G2/G4», #11 y #20 «G3/G4», #21 «G1 académico» y «G4 comercial»), pero ningún documento los definía. Las definiciones de abajo se **reconstruyen** a partir de esas menciones y el equipo debe confirmarlas.

## Definiciones

| Gate | Qué habilita | Condiciones de salida |
| --- | --- | --- |
| **G0 · Base científica y derechos** | Usar el instrumento en el producto | Instrumento oficial con versión y hash, licencia y atribución cumplidas, revisión profesional y jurídica del uso |
| **G1 · Entrega académica (E4/E5)** | Entregar y defender | Release reproducible, informe y evidencias con límites honestos, insumos humanos de gestión, ensayo |
| **G2 · Validación psicométrica** | Afirmar validez del perfil en Chile | Protocolo aprobado, muestra real, análisis supervisado (SCI-03) |
| **G3 · Piloto con datos reales** | Cargar estudiantes reales en un establecimiento | DPIA y aviso revisados, contrato y anexo de tratamiento, hosting con TLS en la región decidida, pentest sin hallazgos altos ni críticos, segundo operador, validación de usabilidad |
| **G4 · Lanzamiento comercial** | Vender licencias | G0 + G3 + titularidad y vehículo legal (BIZ-01) + oferta validada con compradores (BIZ-02) |
| **G5 · Operación sostenida** | Escalar a varios establecimientos | SLO medido en ventana real, soporte con dueño, carga de 200 sesiones en la infraestructura contratada |

## Evaluación al 10-12-2026

| Gate | Evidencia a favor | Bloqueos | Recomendación técnica |
| --- | --- | --- | --- |
| **Release técnica v1.0.0** | CI en verde: análisis, suite y rollback en PostgreSQL 17, SQLite, Docker (build, release, cola, respaldo, restauración) y E2E en tres motores. Carga en PostgreSQL. Restauración verificada. SBOM y `pip-audit` sin vulnerabilidades ([QA](../qa/QA_Gates_Report.md)) | — | **GO**: el software se puede desplegar con datos sintéticos |
| G0 | Mini-IP sin modificaciones, hash único y atribución CC BY-ND 4.0 en la interfaz y el PDF (SCI-04) | Revisión profesional y jurídica; definir si el cálculo y las sugerencias cuentan como «extensión» (checklist legal LI-1) | **NO-GO comercial**; GO para uso académico con atribución |
| G1 | Informe v2.0 con validación de usuarios realizada (T4 4/5), SRS v3.0, ADR, matriz R4 y release | HH, actas, reflexiones (ACA-04), ensayo (ACA-06), aprobación cruzada del SRS | **GO (parcial)**: la parte técnica y documental está lista; falta la fecha y sala oficial de la defensa |
| G2 | Protocolo y manual técnico preparatorios (SCI-03) | Ética, profesional psicométrico, muestra | **NO-GO** |
| G3 | Controles técnicos de ENG-02/03 y PROD-02 implementados y probados | DPIA y aviso sin revisar, contrato y anexo, hosting y región, pentest, segundo operador, validación de usabilidad | **NO-GO** |
| G4 | Página honesta para establecimientos, modelo de costos, onboarding | G0, G3, titularidad (PI-1/PI-2), vehículo legal (CT-1), oferta sin validar | **NO-GO** |
| G5 | Runbook, alertas, métricas, carga local de 200 sesiones | Todo lo anterior y una ventana real de operación | No aplica todavía |

## Decisión registrada

| Fecha | Gate | Decisión | Responsable | Fundamento |
| --- | --- | --- | --- | --- |
| 10-12-2026 | Release técnica v1.0.0 | GO (tag `v1.0.0` creado y publicado sobre `a883e19`; release en GitHub) | Coordinación (@ba-hc), con asistencia de Claude Code | Evidencia de la tabla anterior; release <https://github.com/ba-hc/orienta-proyecto/releases/tag/v1.0.0> |
| 10-12-2026 | G1 · Entrega académica | **GO (parcial):** parte técnica y documental lista; validación de usuarios realizada (T4 4/5); HH, actas y reflexiones del equipo registradas; ensayo cronometrado hecho (14:35) | Equipo (Jorge coordina) | `evidencia/e2e.json` y `auditoria_web.json` sobre `93a478f`; `validacion.md` §9; `Acta_Ensayo.md`; `Registro_HH.csv`. Queda pendiente la fecha y sala oficial de la defensa con la docente |
| 10-12-2026 | G3/G4 | NO-GO hasta cerrar los bloqueos listados | Equipo y asesoría | Checklist legal sin aprobaciones |

Lo que el equipo debe hacer para pasar de NO-GO a GO está ordenado en la [checklist legal](../commercial/legal-checklist.md) y en los issues abiertos (#4, #10, #15, #16, #18, #19, #20). Ningún gate se marca superado por redacción: se necesita la evidencia listada.
