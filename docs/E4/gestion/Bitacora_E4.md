# Bitácora E4

Registro de hechos verificables. No incluye reuniones, llamadas, firmas ni acuerdos que no estén respaldados. Una entrada sin evidencia no se agrega.

## 2026-11-16 · Corte E3

- Commit `e04eb2d252ba7a9e047cdc40723191b4cd0ea9f4`, «Entrega E3 con SRS, defensa oral, mediciones y paquete verificable».
- Evidencia: [manifiesto](../../../entrega/manifest.json), [bitácora E3](../../E3/Bitacora.md), [RNF](../../E3/RNF_Mediciones.md).
- Límite: el corte no acredita validación con personas ni aprobación docente.

## 2026-11-23 · Regularización H1

- Commit `e0c075a85381bdc710701e7662355a50823b96b6`, «Regulariza procedencia, requisitos y exposición documental H1».
- Evidencia: [docs/H1](../../H1/README.md), [inventario](../../H1/Inventario_Antecedentes.md), [exposición](../../H1/Exposicion_y_Licencias.md).
- Límite: H1 no descargó activos E2 ni ejecutó una CI nueva.

## 2026-11-30 · Apertura de issues

- Se crearon 21 issues entre 15:54 y 15:56 UTC.
- Evidencia: GitHub, `createdAt` de las issues 2–21; asignaciones visibles en cada issue.
- Límite: la apertura no implica aceptación de alcance ni fecha de entrega.

## 2026-12-03 · Recuperación E2 (ACA-01)

- Se clonó `ba-hc/orienta-grupo9` en modo superficial y disperso, commit `a92f1fd3cfea061543cf14557320120793b32eb1`.
- Se copiaron 79 activos: documentos, matriz, modelos, mockups, PoC y evidencia; se excluyeron diapositivas y duplicados PDF/DOCX.
- Se verificaron 76 coincidencias byte a byte; 3 Markdown solo corrigieron enlaces.
- Evidencia: commit `c34f420`, [inventario](../../antecedentes/INVENTARIO.csv), [procedencia](../../antecedentes/PROCEDENCIA_E2.md), [reporte](../../../evidencia/e4/aca01_verificacion_antecedentes.json).
- Límite: no se reejecutó la PoC ni se resolvieron licencia o marca.

## 2026-12-03 · Gestión E4 (ACA-04)

- Se creó este paquete: plan, matriz de riesgos, costos, bitácora, registro HH y plantillas.
- Evidencia: este directorio y el commit de la rama `work/orienta-aca-jorge`.
- Límite: no se inventaron horas, actas ni reflexiones. ACA-04 queda parcial.

## 2026-12-09 · Registro HH y reflexión de Jorge

- Jorge registró 88 h: E1 18, E2 12, E3 8 y E4/E5 50, sobre 80 HH planificadas.
- Las cinco reuniones de E1 quedan registradas en la planilla personal.
- Evidencia: [Registro_HH_Jorge.csv](Registro_HH_Jorge.csv) y [Reflexion_Jorge.md](Reflexion_Jorge.md).
- Límite: faltan los otros cuatro integrantes y sus reflexiones.

## 2026-12-10 · Cierre de la Fase 0 (release, merge y verificación)

- Tag `v1.0.0` (anotado) sobre `a883e19`; release de GitHub creada y publicada 2026-12-10T21:15:46Z.
- PR #41 mergeado el 2026-12-10T21:15:58Z → merge commit `93a478f`; `main` actualizado (9 archivos, +1382).
- CI del merge (run `48649389426`): `verificar`, `sqlite`, `docker` y `e2e` en `success`.
- Verificación en seco sobre `93a478f`: 180 filas válidas, duración 89/91, arancel 91/91. Lote `1`, 180 filas, `input_sha256=1cb7d1d9…`, aplicado 2026-12-10T20:23:45Z, no revertido.
- Evidencia: `docs/release/ejecucion/evidencia_2026-12-10/` (16 archivos) y `reverificacion_2026-12-10.txt`.
- Límite: la release `v1.0.0` queda anclada a `a883e19`; #41 entró después.

## 2026-12-10 · Consulta O*NET enviada (LI-1)

- Jorge Slimming (`slimmingjorge@gmail.com`) envió la consulta a `onet@onetcenter.org` el 10-12-2026 18:40 -03.
- Message-ID `<CAFEmail-20261210-orienta-minip@orienta.udec.cl>`.
- Evidencia: [registro_envio_onet.md](../../release/ejecucion/registro_envio_onet.md).
- Límite: enviada ≠ aprobada; LI-1 sigue bloqueante hasta la respuesta y su revisión legal.

## 2026-12-10 · Cotejo de duraciones y aranceles

- Duraciones: Diego (`ElPerroGuaton`) revisó 88/88 filas; 0 discrepancias, 4 casos con regla editorial confirmados.
- Aranceles: Mauro (`mauromg18`) revisó 92/92 filas; 0 discrepancias de valor; la diferencia 92/91 se explica por 4 filas del decreto sin oferta 2027 (Materiales, Informática, Medicina, Psicología).
- Evidencia: `cotejo_duraciones.csv`, `cotejo_aranceles.csv`, `revision_cotejos.md`.

## 2026-12-10 · Evidencia E2E/auditoría regenerada (#28)

- Servidor de prueba `gunicorn` en `127.0.0.1:19039`; E2E y auditoría re-ejecutados sobre `93a478f`.
- `evidencia/e2e.json`: 6/6 PASS (Chromium 159, Firefox 159, WebKit 27.2 × 1440/360), commit `93a478f`, 2026-12-10T22:11Z.
- `evidencia/auditoria_web.json`: 18 pantallas, 0 violaciones axe 4.14.1, commit `93a478f`, 2026-12-10T22:14Z.
- Evidencia: [PROD01_Cierre.md](../../E3/PROD01_Cierre.md) y [revision_issue_28.md](../../release/ejecucion/revision_issue_28.md).

## 2026-12-10 · Registro HH y reflexiones del equipo

- Benjamín 37,17 h; Mauro 37,67 h; Diego 32,17 h; Lucas 35,34 h. Total del equipo 230,35 h.
- Reflexiones individuales de los cinco integrantes.
- Evidencia: `Registro_HH_Benjamin.csv`, `Registro_HH_Mauro.csv`, `Registro_HH_Diego.csv`, `Registro_HH_Lucas.csv` y `Reflexion_*.md`.

## 2026-12-10 · Ensayo de la defensa (#18)

- Ensayo cronometrado 21:00–21:35 -03 sobre `93a478f`; cinco voces; duración observada 14:35.
- Demo end-to-end con contingencia probada (PDF local del catálogo).
- Evidencia: [Acta_Ensayo.md](../../E5/Acta_Ensayo.md).

## 2026-12-10 · Decisión sobre la rama Diego (#15)

- `origin/Diego`: 2 commits adelante, 33 atrás; toca `docs/E4/validacion.md` y `docs/E4/validacion_usuarios.csv` (5 sesiones P01–P05).
- Decisión del equipo: retomar la rama e integrarla para que el informe refleje la validación realizada.
- Evidencia: comentario en #15 y `docs/E4/validacion.md`.

## 2026-12-10 · Instalación limpia por segundo operador (#9, #11)

- Diego (`ElPerroGuaton`) instaló desde cero en contenedor limpio siguiendo solo el README, sobre `93a478f`.
- Clon + venv + deps ~18 s; migraciones + catálogo + enriquecimiento 91 ofertas (89/91+91/91); despliegue Docker `env=prod`, `/health/` 200, `check --deploy` sin issues; E2E chromium 2/2 PASS.
- Despliegue medido ~60 s (meta RNF-P02 ≤30 min).
- Evidencia: `runbook.md` §9 bis y `evidencia/e2e_instalacion.json`.

## Entradas pendientes de aporte humano

| Fecha | Qué falta | Quién | Evidencia esperada |
| --- | --- | --- | --- |
| Por confirmar | Reunión de revisión de riesgos | Equipo | Acta con fecha, participantes y acuerdos |
| Por confirmar | Registro HH de los otros cuatro | Cada integrante | Planilla firmada o commit de su autoría |
| Por confirmar | Reflexiones de los otros cuatro | Cada integrante | Documento breve, autoría identificada |
| Por confirmar | Fecha oficial E4/E5 | Docente o coordinación | Captura del LMS o correo |
| Por confirmar | Ensayo de cinco voces | Equipo | Acta con duración y contingencias |

Las plantillas están en [Plantilla_Acta.md](Plantilla_Acta.md) y [Plantilla_Reflexion_Individual.md](Plantilla_Reflexion_Individual.md). No se completan por inferencia.
