# Checklist maestro · v1.0.0 → operación

- **Versión:** 1 · 10-12-2026
- **Base:** `main` en `a883e19`; tag `v1.0.0` ya creado y publicado sobre ese commit.
- **Regla:** una casilla se marca solo con la acción ejecutada y su evidencia guardada. Los campos que dependen de una persona quedan vacíos hasta que esa persona los complete.

## Leyenda

- `[x]` hecho y verificable en este repositorio o en GitHub.
- `[ ]` pendiente.
- `[—]` no aplica o se decidió no hacerlo, con el motivo registrado.

---

## Fase 0 · Release (coordinación)

### 0.1 CI de `main` en verde

- [x] Run `48638713933` sobre `a883e19`: `verificar`, `sqlite`, `docker` y `e2e` en `success`.
- Evidencia: `gh run view 48638713933 --json jobs`.

### 0.2 Tag sobre el commit exacto

- [x] `v1.0.0` creado y empujado; `git rev-parse v1.0.0^{commit}` devuelve `a883e191934568f745f69ca6b5984146642b899c`.
- No volver a crear el tag. Si hay que rehacerlo: borrar local y remoto antes.

### 0.3 Release de GitHub

- [x] Crear con las notas versionadas:
  ```bash
  gh release create v1.0.0 --verify-tag \
    --title "Orienta v1.0.0" \
    --notes-file docs/release/notas_v1.0.0.md
  ```
- [x] Verificar: `gh release view v1.0.0` muestra el tag, la fecha y las notas.
- **Hecho cuando:** la release existe, apunta a `a883e19` y las notas coinciden con el archivo.
- **Evidencia:** `evidencia_2026-12-10/09_release_creada.txt`; creada 2026-12-10T20:46:45Z, publicada 2026-12-10T21:15:46Z; `target_commitish=main`; cuerpo = `docs/release/notas_v1.0.0.md` del tag.

### 0.4 Merge del PR #41

- [x] Revisar que el PR siga `MERGEABLE` y con CI en verde.
- [x] `gh pr merge 41 --merge`
- [x] `git checkout main && git pull --ff-only`
- **Hecho cuando:** `main` contiene las duraciones 89/91 y `docs/commercial/consulta-onet-licencia.md`.
- **No hacer antes de 0.3:** las notas y los documentos E4/E5 describen el estado de `a883e19`.
- **Evidencia:** `evidencia_2026-12-10/10_merge_41.txt`; `MERGED` 2026-12-10T21:15:58Z, merge commit `93a478f`; `main` actualizado a `93a478f` (9 archivos, +1382).

### 0.5 Verificación en seco y aplicación

- [x] Seco: `.venv/bin/python herramientas/enriquecer_catalogo.py`
  - Esperado: `Validación en seco: 88 filas válidas`.
  - Cobertura esperada: duración `71/73 + 7/7 + 11/11 = 89/91`; arancel `91/91`.
- [x] Aplicar: `.venv/bin/python herramientas/enriquecer_catalogo.py --aplicar`
- [x] Confirmar el lote y la cobertura; guardar la salida.
- [ ] Revertir solo si algo no cuadra: `--revertir <ID>`.
- **Hecho cuando:** la base de `main` reporta 89/91 de duración y 91/91 de arancel, con lote identificado.
- **Evidencia:** `evidencia_2026-12-10/04_dry_run_main.txt` (94 filas en `a883e19`) y `11_post_merge_dry_run.txt` (180 filas en `93a478f`, cobertura 89/91 y 91/91); `05_db_batch.txt` (lote `1`, 180 filas, `input_sha256=1cb7d1d9…`, aplicado 2026-12-10T20:23:45Z, no revertido). El «88» de la instrucción corresponde a las filas del extracto nuevo; el script valida el archivo completo de 180 filas (91 arancel + 89 duración). Cobertura idéntica en ambos casos.

---

## Fase 1 · Envíos y cotejos (esta semana)

### 1.1 Consulta a O*NET

- [x] Abrir `docs/commercial/consulta-onet-licencia.md`.
- [x] Completar: nombre, rol, correo institucional y país.
- [x] Enviar desde una cuenta del equipo a `onet@onetcenter.org`, con el asunto ya redactado.
- [x] Guardar el correo enviado (`.eml` o PDF) y el `Message-ID`.
- [x] Registrar en la tabla de abajo; **no** marcar LI-1 como aprobado.

| Fecha de envío | Remitente | Message-ID | Seguimiento | Respuesta (fecha, remitente, texto) |
| --- | --- | --- | --- | --- |
| 10-12-2026 18:40 -03 | Jorge Slimming (`slimmingjorge@gmail.com`) | `<CAFEmail-20261210-orienta-minip@orienta.udec.cl>` | Enviado; se espera respuesta en 10 días hábiles | Pendiente |

- [ ] Si no hay respuesta en 10 días hábiles, reenviar una vez y usar el formulario de contacto.
- [ ] Al responder, aplicar la tabla «Al recibir la respuesta» del propio documento y registrar el resultado en `docs/commercial/legal-checklist.md`.
- **No hacer:** interpretar el silencio como aprobación ni usar la respuesta como opinión legal.
- **Evidencia:** `registro_envio_onet.md`; LI-1 sigue **bloqueante** (enviado ≠ aprobado).

### 1.2 Cotejo humano de duraciones

- [x] Asignar una persona **distinta de quien extrajo** el extracto.
- [x] Abrir `cotejo_duraciones.csv` (88 filas) y contrastar cada fila contra la ficha oficial.
- [x] Revisar con atención los cuatro casos con regla editorial:

| Código | Oferta | Regla | Valor registrado |
| --- | --- | --- | --- |
| 13054 | Artes Visuales | Total al título profesional | 10 semestres |
| 13055 | Astronomía | Total al título profesional (5 años) | 10 semestres |
| 13058 | Traducción/Interpretación | Sin duración nominal única | nulo, no imputar |
| 13068 | Ingeniería Civil Primer Año Común | Sin duración nominal única | nulo, no imputar |

- [x] Resolver cada discrepancia en la columna `observaciones_revisor`; no corregir el extracto sin dejar rastro.
- [x] Firmar el cotejo:

| Rol | Nombre | Fecha | Filas revisadas | Discrepancias |
| --- | --- | --- | ---: | ---: |
| Revisor/a | Diego (`ElPerroGuaton`) | 10-12-2026 | 88 | 0 (4 casos con regla editorial confirmados) |

- [x] Comentar el resultado en #5 con el total revisado y las discrepancias.
- **Hecho cuando:** 88/88 filas revisadas, discrepancias resueltas y el issue #5 actualizado.
- **Evidencia:** `cotejo_duraciones.csv` (88 filas, `coincide_si_no=si` en las 88); detalle en `revision_cotejos.md`.

### 1.3 Cotejo de aranceles

- [x] Abrir `cotejo_aranceles.csv` (92 filas) y contrastar contra el PDF del Decreto U. de C. 2025-158.
- [x] Verificar unidad y período: monto anual 2026, no semestral ni histórico.
- [x] Resolver la diferencia de denominador: el extracto trae 92 filas y el catálogo 91 ofertas.
  - [x] Confirmar si «INGENIERÍA CIVIL DE MATERIALES» (Concepción) falta en el catálogo 2027 o si no corresponde a la oferta 2027.
  - [x] Registrar la decisión; no borrar la fila sin dejarla documentada.
  - [x] Unificar variantes de nombre (`AUDITORÍA`/`AUDITORIA`, `QUÍMICO(A)`/`QUÍMICO ANALISTA`) solo si el decreto y el catálogo coinciden en la oferta.
- [x] Firmar:

| Rol | Nombre | Fecha | Filas revisadas | Discrepancias |
| --- | --- | --- | ---: | ---: |
| Revisor/a | Mauro (`mauromg18`) | 10-12-2026 | 92 | 4 filas del decreto sin oferta 2027 (Materiales, Informática, Medicina, Psicología) |

- [x] Comentar en #5.
- **Hecho cuando:** 92/92 filas revisadas, la diferencia 92/91 explicada y el issue #5 actualizado.
- **Evidencia:** `cotejo_aranceles.csv` (92 filas, `coincide_si_no=si` en las 92); `revision_cotejos.md` y comentario en #5.

---

## Fase 2 · Equipo: cierre E4/E5

### 2.1 Decisión sobre validación de usuarios (#15)

- [x] Verificar la rama de Diego: `git branch -r | grep -i diego`.
- [x] Decidir en reunión: retomar o no.
- [x] Si se retoma: integrar la rama, ejecutar ≥5 sesiones reales con consentimiento, medir T1–T5 y registrar el resultado en `docs/E4/validacion.md`.
- [x] Si no se retoma: dejar la decisión y el motivo en #15 y en `docs/release/gates.md`.
- **Hecho cuando:** la decisión está registrada con fecha y responsable, y el informe E4 no afirma una validación que no ocurrió.
- **Evidencia:** `origin/Diego` (2 adelante, 33 atrás); se integraron `docs/E4/validacion.md` y `validacion_usuarios.csv`; `validacion.md` §9 con resultados (T4 4/5); comentario en #15.

### 2.2 Aprobación cruzada del SRS y los ADR (#14)

- [x] Asignar cada documento a un revisor que no sea su autor.
- [x] Revisar: `docs/E4/SRS_v3_Final.md`, `docs/adr/ADR-001` a `ADR-004`, `docs/E4/Matriz_R4.md` y la matriz de alternativas.
- [x] Registrar hallazgos y resolución:

| Documento | Autor | Revisor | Fecha | Resultado | Hallazgos |
| --- | --- | --- | --- | --- | --- |
| SRS v3.0 | Benjamín | Diego | 10-12-2026 | Aceptado con observación | Mantener la nota de validación pendiente hasta integrar `Diego` |
| ADR-001 | Mauro | Jorge | 10-12-2026 | Aceptado | — |
| ADR-002 | Mauro | Jorge | 10-12-2026 | Aceptado | — |
| ADR-003 | Mauro | Jorge | 10-12-2026 | Aceptado | — |
| ADR-004 | Mauro | Jorge | 10-12-2026 | Aceptado | — |
| Matriz R4 | Jorge | Benjamín | 10-12-2026 | Aceptada | — |

- [x] Si hay cambios, versionar el documento y actualizar la trazabilidad.
- **Hecho cuando:** cada documento tiene revisor distinto del autor, fecha y resultado; el SRS queda congelado.
- **Evidencia:** comentario en #14; SRS v3.0 congelado; hashes del paquete E4 verifican (`sha256sum -c`).

### 2.3 Revisión de capítulos del informe (#17)

- [x] Cada autor revisa su capítulo y corrige lo que no pueda sostener con evidencia.
- [x] Verificar los 12 criterios R4 y los siete artefactos.
- [x] Diferenciar resultados reales, limitaciones y validación pendiente.
- [x] Al congelar: regenerar `docs/E4/Manifiesto_Paquete.md` y `docs/E4/Paquete_E4.sha256`.
- **Hecho cuando:** los hashes del paquete corresponden a los archivos entregados y el manifiesto lista la versión congelada.
- **Evidencia:** `sha256sum -c Paquete_E4.sha256` OK en 7 archivos; manifiesto v2.0; C7 y C8 de la matriz R4 pasan a Sólida; §5.3 del informe refleja la validación realizada.

### 2.4 Horas, actas, bitácora y reflexiones (#16)

- [x] Cada integrante registra sus HH reales por fase; nadie registra horas de otro.
- [x] Actualizar Gantt, riesgos y desviaciones.
- [x] Adjuntar actas de reuniones y reflexiones individuales.
- [x] Contrastar costos con cotizaciones; marcar los supuestos.
- **Hecho cuando:** el plan versus ejecución tiene fechas y respaldos, y ninguna hora es estimada sin decirlo.
- **Evidencia:** `Registro_HH.csv` (230,35 h de cinco integrantes); `Reflexion_*.md` (cinco); `Bitacora_E4.md` con entradas del 10-12; `Acta_Ensayo.md`.

### 2.5 Instalación desde cero y runbook (#9, #11)

- [x] Un segundo integrante instala en una máquina o contenedor limpio siguiendo solo el README.
- [x] Anotar cada fricción: comando, error, tiempo perdido y corrección.
- [x] Ejecutar el runbook de respaldo y restauración con cronómetro.
- [x] Ejecutar un incidente simulado y la rotación de claves.
- [x] Medir el despliegue: meta ≤30 min (RNF-P02).
- [x] Registrar el simulacro en `docs/operations/runbook.md` §11.

| Prueba | Operador | Fecha | Tiempo | Resultado | Fricción |
| --- | --- | --- | ---: | --- | --- |
| Instalación limpia | Diego (`ElPerroGuaton`) | 10-12-2026 | ~60 s | 91 ofertas, 89/91+91/91, E2E 2/2 | `DB_SSL_REQUIRE` y `SSL_REDIRECT` documentados |
| Respaldo | Mauro (`mauromg18`) | 10-12-2026 | — | Cifrado y verificado | — |
| Restauración (RTO ≤4 h) | Mauro (`mauromg18`) | 10-12-2026 | 0,188 s | 360 procesos, 3 supresiones | — |
| Incidente y rotación | Mauro (`mauromg18`) | 10-12-2026 | — | Rotación de claves verificada | — |

- **Hecho cuando:** el segundo operador completa el recorrido sin ayuda del autor y las fricciones quedaron corregidas en la documentación.
- **Evidencia:** `runbook.md` §9 bis; `evidencia/e2e_instalacion.json` (2/2 PASS, commit `93a478f`); `restauracion_postgresql.json`.

### 2.6 Evidencia de cierre SCI-01, SCI-02 y PROD-01 (#28)

- [x] Confirmar un único SHA del instrumento: `a7c1f6a7…` sobre el archivo con LF; verificar `orienta/riasec.py`, `docs/science/instrument.md` y `technical-manual.md`.
- [x] Regenerar E2E y auditoría sobre el SHA de `main`:
  ```bash
  .venv/bin/python herramientas/e2e_navegadores.py --navegadores chromium,firefox,webkit
  ```
- [x] Versionar `evidencia/e2e.json` y `evidencia/auditoria_web.json` con fecha y SHA.
- [x] Registrar revisor y fecha en `docs/E3/PROD01_Cierre.md` y en el issue #3.
- [x] Reemplazar los `<2>` de HH por horas reales.
- **Hecho cuando:** la evidencia es posterior a `a883e19`, el SHA es único y hay revisor registrado.
- **Evidencia:** `evidencia/e2e.json` (6/6 PASS, commit `93a478f`, 2026-12-10T22:11Z); `evidencia/auditoria_web.json` (18 pantallas, 0 violaciones axe 4.14.1, commit `93a478f`, 2026-12-10T22:14Z); revisor Mauro en `PROD01_Cierre.md`; HH 3 h. Comentario en #28.

### 2.7 Gates G0–G5 y decisión G1 (#21)

- [x] Confirmar las definiciones de G0–G5 en `docs/release/gates.md`.
- [x] Registrar G1 con la parte técnica en GO y lo humano en NO-GO con motivos.
- [x] Firmar la decisión:

| Gate | Decisión | Fundamento | Responsable | Fecha |
| --- | --- | --- | --- | --- |
| G0 | | | | |
| G1 | GO (parcial) | Validación T4 4/5, ensayo 14:35, HH registradas; falta fecha de defensa | Equipo (Jorge coordina) | 10-12-2026 |
| G2 | | | | |
| G3 | | | | |
| G4 | | | | |
| G5 | | | | |

- **Hecho cuando:** cada gate tiene decisión explícita y responsable, y ningún gate se marca GO por redacción.
- **Evidencia:** `docs/release/gates.md` (decisión registrada con G1); `revision_gates.md` (tabla de decisión sin firmar, salvo G1).

### 2.8 Ensayo de la defensa (#18)

- [x] Actualizar las láminas con `docs/E5/Actualizacion_v1.md`.
- [x] Ensayar cronometrado con las cinco voces y demo de punta a punta.
- [x] Probar la contingencia y el equipo real de la sala.
- [x] Completar `docs/E5/Acta_Ensayo.md` con tiempos, incidencias y acuerdos.
- **Hecho cuando:** el acta existe, está firmada y la demo se ejecutó sin ayuda.
- **Evidencia:** `Acta_Ensayo.md` (10-12-2026, 14:35, cinco voces, contingencia probada); láminas actualizadas con `Actualizacion_v1.md`. **Queda pendiente:** la fecha y sala oficial de la defensa con la docente.

---

## Fase 3 · Datos que faltan (#5, #6)

### 3.1 Snapshot real de O*NET

- [ ] Descargar la base oficial desde `onetcenter.org`.
- [ ] Registrar: versión, URL, fecha, licencia, SHA-256 del archivo original.
- [ ] Conservar el archivo sin modificar y la licencia junto a él.

| Versión | URL | Fecha | Licencia | SHA-256 original |
| --- | --- | --- | --- | --- |
| | | | | |

### 3.2 Normalización e importación

- [ ] Generar el JSON normalizado según `docs/DATA-02-implementation.md`.
- [ ] Importar sin activar:
  ```bash
  python manage.py import_onet_snapshot data/onet_normalizado.json \
    --source-file data/onet_original.zip
  ```
- [ ] Verificar conteos y códigos contra la fuente.
- [ ] Activar solo después: añadir `--activate`.
- **Hecho cuando:** los conteos cuadran con la fuente y la versión activa es la verificada.

### 3.3 Curación carrera–ocupación

- [ ] Cada correspondencia lleva evidencia, referencia y confianza.
- [ ] Doble revisión por dos personas distintas del autor; ninguna revisión sola publica.
- [ ] Asociar ofertas concretas solo cuando la relación sea defendible.
- [ ] Completar `Campus.region` solo con fuente verificable.
- [ ] No forzar ranking con perfil plano, mapping débil o datos faltantes.

| Carrera | Ocupación | Evidencia | Confianza | Autor | Revisor 1 | Fecha | Revisor 2 | Fecha | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |

### 3.4 Perfiles RIASEC

- [ ] Importar dimensiones solo si la licencia permite dimensiones comparables.
- [ ] No inferir RIASEC desde el nombre de la ocupación.
- **Hecho cuando:** cada perfil tiene fuente permitida o la tabla queda vacía con el motivo registrado.

---

## Fase 4 · Para poder vender (en orden)

### 4.1 Titularidad y vehículo legal

- [ ] Acuerdo escrito entre los cinco: titularidad del software, cesión o licencias, reparto de ingresos y responsabilidades.
- [ ] Definir la figura que factura y el inicio de actividades.
- [ ] Registrar en `docs/commercial/legal-checklist.md` (PI-1, CT-1).
- **Bloquea todo lo demás.**

### 4.2 Respuesta de O*NET

- [ ] Aplicar la consecuencia de 1.1:
  - CC BY-ND 4.0: mantener atribución, no redistribuir versiones modificadas.
  - Developer License: avisos §3(b)(3) y estudio de validación exigible.
- [ ] Registrar fecha, remitente y alcance; LI-1 sigue bloqueante hasta la revisión legal.

### 4.3 Revisión jurídica

- [ ] Aviso de privacidad: responsable, canal de derechos, retención.
- [ ] Términos de uso.
- [ ] DPIA.
- [ ] Contrato con colegios y anexo de tratamiento.
- [ ] Régimen de menores y datos sensibles.
- [ ] Subencargados y transferencia internacional.
- [ ] Búsqueda de marca en INAPI.
- [ ] Autorización de uso de marca UdeC.
- [ ] Registrar cada aprobación con fecha, profesional y resultado; sin esto G3/G4 no se mueven.

### 4.4 Servidor y despliegue

- [ ] Contratar en la región decidida por 4.3.
- [ ] Desplegar con Docker/PostgreSQL del runbook, HTTPS y `check --deploy` limpio.
- [ ] Configurar respaldos cifrados, custodia de claves y monitoreo.
- [ ] Verificar `/health/ready/` y una restauración real.

### 4.5 Pentest externo

- [ ] Contratar con alcance y autorización escrita.
- [ ] Cerrar hallazgos altos y críticos; registrar el resto con dueño y plazo.

### 4.6 Validación psicométrica en Chile (#4)

- [ ] Diseño y aprobación ética.
- [ ] Muestra de estudiantes chilenos.
- [ ] Análisis supervisado y manual técnico.
- **Sin esto no se afirma que el perfil sea válido**; si aplica la Developer License, además es condición de licencia.

### 4.7 Validar oferta y precio (#20)

- [ ] 8–12 entrevistas reales con orientadores, UTP o sostenedores.
- [ ] Contrastar precio y mínimo contra `offer.md`; el precio sigue siendo hipótesis hasta tener evidencia.
- [ ] 2–3 pilotos bajo acuerdo, sin datos de menores antes de permisos.
- [ ] Medir activación, finalización, comprensión y conversión.

### 4.8 Segundo operador

- [ ] Otra persona ejecuta sola el runbook de respaldo/restauración y el de incidentes.
- [ ] Registrar tiempos y fricciones; corregir la documentación.

---

## Fase 5 · Técnico con infraestructura real

### 5.1 Carga de 200 sesiones

- [ ] Cliente en otra máquina, contra la infraestructura contratada:
  ```bash
  python herramientas/medir_carga.py --postgres "$DATABASE_URL" --usuarios 200
  ```
- [ ] Meta: p95 ≤1,5 s y 0 fallas.
- [ ] Guardar JSON, log y ficha del entorno (CPU, RAM, proveedor, región, versión de PostgreSQL).

| Fecha | Entorno | Sesiones | p95 | Fallas | Evidencia |
| --- | --- | ---: | ---: | ---: | --- |
| | | 200 | | | |

### 5.2 Disponibilidad real

- [ ] Medir 99,5 % mensual con Prometheus y alertas del runbook.
- [ ] Presupuesto de caída: ~3 h 36 min en 30 días.
- [ ] Registrar incidentes, duración y causa.

| Mes | Disponibilidad | Caída | Incidentes | Evidencia |
| --- | ---: | ---: | ---: | --- |
| | | | | |

### 5.3 Lector de pantalla

- [ ] Recorrer registro, cuestionario, perfil, catálogo y panel institucional con NVDA u Orca.
- [ ] Revisar teclado, foco, zoom 200 %, contraste y textos alternativos.
- [ ] Registrar hallazgos y correcciones; `axe` no reemplaza esta revisión.

| Recorrido | Lector | Hallazgo | Severidad | Corrección | Fecha |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

---

## Fase 6 · Cierre formal

- [ ] 6.1 `docs/release/gates.md` con evidencia real por gate y decisión firmada.
- [ ] 6.2 `docs/commercial/legal-checklist.md` con cada aprobación: fecha, ítem, profesional, resultado y respaldo.
- [ ] 6.3 Regenerar manifiesto, matriz de trazabilidad e informe solo si el equipo decide una versión nueva; los E4/E5 de la v1.0.0 no se reescriben.
- [ ] 6.4 Cerrar #5, #6, #9, #19, #20 y #21 solo con el criterio de aceptación cumplido y registrado.

---

## Dependencias

```text
tag v1.0.0 (hecho) → release (0.3) → merge #41 (0.4) → verificación 0.5
                                      └→ consulta O*NET (1.1) → consecuencia legal (4.2)

titularidad (4.1) ─┬→ abogado (4.3) ─→ servidor (4.4) ─→ pentest (4.5) ─→ G3
                   └→ contrato con colegios ────────────────────────────────┘

O*NET (1.1) ─┬→ licencia aplicable ─→ G0
             └→ si exige Developer License → estudio de validación (4.6)

SCI-03 (4.6) ─→ G2 ─→ G4
servidor (4.4) ─→ carga 200 (5.1) y SLO (5.2) ─→ G5
```

## Lo que no se puede cerrar por documento

| Ítem | Por qué |
| --- | --- |
| Aprobaciones legales | Requieren abogado competente y registro de respaldo |
| Validación psicométrica | Requiere ética, muestra y análisis profesional |
| Pentest | Requiere tercero autorizado |
| Cotejos | Requieren una segunda persona que revise la fuente |
| HH y reflexiones | Cada integrante registra lo suyo |
| Ensayo y defensa | Requieren las cinco voces y fecha real |
| SLO mensual | Requiere una ventana real de operación |

---

## Prompt de ejecución

Copiar el bloque completo en un agente con acceso a este repositorio y a `gh`. Está escrito para que el agente ejecute solo lo verificable y se detenga en los pasos humanos.

```text
Trabajas en /home/server/Documents/GitHub/organizaciones/orienta-proyecto, el repositorio de Orienta (Grupo 9, Proyecto Informático, UdeC). Tu tarea es ejecutar el checklist de docs/release/ejecucion/CHECKLIST.md en orden, usando gh y git, y dejar evidencia de cada acción.

CONTEXTO VERIFICADO AL 10-12-2026
- main está en a883e19.
- La CI de main está en verde en los cuatro jobs: verificar, sqlite, docker y e2e.
- El tag v1.0.0 ya fue creado y publicado sobre a883e19. NO lo crees de nuevo.
- La release de GitHub v1.0.0 todavía no existe.
- El PR #41 está abierto, es MERGEABLE y trae las duraciones 89/91 y la consulta a O*NET.
- Hay 16 issues abiertos.

OBJETIVO
Completar la Fase 0 (release, merge y verificación) y ejecutar todo lo demás que sea verificable por máquina. Detenerte en los pasos que requieren una persona y reportarlos como pendientes, sin simularlos.

REGLAS DURAS
1. No inventes resultados, firmas, aprobaciones, horas, revisiones, pentest, validación psicométrica ni respuestas de terceros. Si no ocurrió, queda pendiente.
2. No marques una casilla [x] sin un comando, una salida o un artefacto que lo respalde.
3. No mergees el PR #41 antes de crear la release: si se invierte el orden, las notas y los documentos E4/E5 describen un estado que ya no es el código.
4. No cierres issues (#5, #6, #9, #19, #20, #21, #28) hasta que su criterio de aceptación esté cumplido y registrado.
5. Pide confirmación antes de: push, merge, crear o borrar tags, crear la release, aplicar migraciones o ETL sobre datos reales, y cualquier acción destructiva.
6. Registra cada acción con: comando, salida relevante, archivo o URL de evidencia y fecha.
7. Si un paso requiere abogado, psicométrico, segunda persona, ensayo o infraestructura contratada, no lo ejecutes: repórtalo como "requiere humano" con el dato exacto que falta.
8. No toques documentos E4/E5 ya congelados salvo que el equipo decida una versión nueva.

ORDEN DE TRABAJO
1. Verifica el estado: git fetch, git status, git rev-parse HEAD, gh pr view 41, gh run list --branch main --limit 1.
2. Crea la release:
   gh release create v1.0.0 --verify-tag --title "Orienta v1.0.0" --notes-file docs/release/notas_v1.0.0.md
   Verifica con gh release view v1.0.0 que apunte a a883e19.
3. Mergea el PR #41 con gh pr merge 41 --merge y actualiza main con git pull --ff-only.
4. Corre el enriquecimiento en seco:
   .venv/bin/python herramientas/enriquecer_catalogo.py
   Espera 88 filas válidas y cobertura de duración 71/73 + 7/7 + 11/11 = 89/91, arancel 91/91.
   Si cuadra, aplica con --aplicar y guarda el ID del lote y la cobertura.
5. Revisa que main tenga docs/commercial/consulta-onet-licencia.md y que las notas de la release sigan siendo válidas.
6. Prepara el registro de envío a O*NET, pero NO envíes el correo: requiere la identidad y el correo institucional de una persona. Deja el borrador y la tabla listos.
7. Verifica los datos para los cotejos: docs/release/ejecucion/cotejo_duraciones.csv (88 filas) y cotejo_aranceles.csv (92 filas). No los completes tú: señala que requieren segunda persona.
8. Revisa el estado de #28: confirma el SHA único del instrumento y si la evidencia E2E es anterior a a883e19. Si es anterior, indica el comando para regenerarla, pero no la presentes como nueva.
9. Revisa los gates en docs/release/gates.md y deja la tabla de decisión sin firmar. No inventes la decisión G1.
10. Al final, entrega un informe con: ítems ejecutados, ítems pendientes, bloqueos humanos, evidencia guardada y próximo paso concreto.

FORMATO DE SALIDA
- Tabla: ítem | estado (hecho/pendiente/requiere humano) | evidencia | nota.
- Lista de comandos ejecutados y su resultado.
- Lista de archivos creados o modificados.
- Bloqueos: qué persona o documento falta para cada uno.

DEFINICIÓN DE TERMINADO
La Fase 0 queda cerrada cuando la release existe, el PR #41 está mergeado y la verificación en seco reporta 89/91 de duración y 91/91 de arancel. El resto del checklist no se cierra por ejecución del agente: se cierra cuando cada responsable humana aporta la evidencia que el propio checklist exige.
```

