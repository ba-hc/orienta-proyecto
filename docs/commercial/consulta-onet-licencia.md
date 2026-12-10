# BIZ-01 · Consulta a O*NET sobre la licencia aplicable al Mini-IP

- **Estado:** **enviado** el 10-12-2026 desde `slimmingjorge@gmail.com`; respuesta pendiente. Registro del envío en [`../release/ejecucion/registro_envio_onet.md`](../release/ejecucion/registro_envio_onet.md).
- **Ítem asociado:** LI-1 de [`legal-checklist.md`](legal-checklist.md) (BIZ-01, #19); instrumento documentado en SCI-01 (#2).
- **Destinatario:** O*NET Customer Service, National Center for O*NET Development — `onet@onetcenter.org` (publicado en <https://www.onetcenter.org/contact.html>). Alternativa: formulario de contacto del mismo sitio.
- **Qué decide esta consulta:** si basta la opción 1 (CC BY-ND 4.0, copiar sin modificar) o si rige la opción 2 (*O*NET Tools Developer License*) por puntuar con software propio, usar solo el Mini-IP de 30 ítems o vincular el perfil con ocupaciones. Hasta tener respuesta, LI-1 sigue **bloqueante** y no se comercializa.
- **Antes de enviar:** completar los datos entre corchetes, enviar desde una cuenta del equipo y guardar la respuesta (fecha, remitente y texto) en el respaldo del checklist. El registro de desarrollador de O*NET (`/register`) es opcional según la propia página de licencias; no reemplaza esta consulta.

## Hechos que describe la consulta (verificados en el código)

- Los 30 ítems del Mini-IP en español se tomaron textualmente de *Mi Próximo Paso*, sin cambiar redacción, orden (ciclo R-I-A-S-E-C) ni escala 0–4. Artefacto: `data/instrumento_mini_ip_es_v1.json`, versión interna `ONET-MINI-IP-ES-V1`.
- El puntaje lo calcula software propio como suma de los 5 ítems de cada dimensión (rango 0–20); al editar respuestas se recalcula sobre los mismos 30 ítems. El perfil se muestra en pantalla y en un PDF descargable, con la atribución literal de la opción 1.
- Es un prototipo académico (Grupo 9, Proyecto Informático, UdeC; repositorio público). Sin validación psicométrica en Chile (SCI-03 pendiente) y sin uso comercial a la fecha.
- Uso futuro evaluado, aún no implementado con datos reales: correlacionar el perfil RIASEC propio con perfiles ocupacionales de la O*NET Database (licencia separada) y mostrar correspondencias carrera–ocupación curadas por el equipo. Ningún ítem cambiaría en ese paso.
- Comercialización evaluada, no decidida: venta B2B a colegios en Chile. La entidad legal vendedora aún no está definida (PI-1/CT-1).

## Texto listo para enviar

**Para:** onet@onetcenter.org
**Asunto:** Which O*NET Career Exploration Tools license applies to verbatim Spanish Mini-IP use with our own scoring software? (Chilean academic project, possible future commercial use)

> Dear O*NET Customer Service team,
>
> We are writing from the Universidad de Concepción (Chile) to confirm which license applies to our intended use of the O*NET® Interest Profiler Mini-IP, before any commercial release. We have reviewed the O*NET® Career Exploration Tools Content License page (`https://www.onetcenter.org/license_tools.html`), which offers two options: (1) CC BY-ND 4.0 for copying the Tools verbatim without redistributing modified or extended versions, and (2) the O*NET Tools Developer License for modifying, editing, or extending the Tools.
>
> **Our current use**
> - We reproduce the 30-item Mini-IP in Spanish, taken verbatim from Mi Próximo Paso. We have not changed any item wording, order (R-I-A-S-E-C cycle), or the 0–4 response scale.
> - Our own web application stores the responses and computes the score as the sum of the five items in each of the six RIASEC scales (0–20). If a user edits an answer, the profile is recalculated from the same 30 items. The profile is shown on screen and exported in a PDF report.
> - The page and the PDF display this attribution: "This page includes information from the O*NET Career Exploration Tools by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY-ND 4.0 license. O*NET® is a trademark of USDOL/ETA."
> - To date this is an academic prototype (Universidad de Concepción, student project; source code: https://github.com/ba-hc/orienta-proyecto). It has not been psychometrically validated in Chile and is not sold.
> - A future step we are evaluating — not yet implemented with real data — would keep the items unchanged and additionally correlate the user's RIASEC profile with O*NET occupational profiles from the O*NET Database (which we understand is licensed separately), and display career–occupation links curated by our team.
> - We are also evaluating, but have not decided on, a paid B2B offer to schools in Chile. Our legal selling entity is not yet defined.
>
> **Our questions**
> 1. Does verbatim reproduction plus computing the standard sum scores in our own software, displaying the resulting profile, and recalculating it when answers change still fall under Option 1 (CC BY-ND 4.0), or does scoring/presentation make ours an "extended version" that requires the Developer License?
> 2. The Developer License (§3(b)(2)) states that "a modification that only relates to the software in order to develop or integrate the tools as a part or component of Your system is not a modification under this clause." Does implementing the 30 verbatim items in our own application with our own scoring code fall under that software-integration exception? If not entirely, which element crosses the line: the scoring, storing answers, the PDF export, or linking results to occupations?
> 3. We use only the official 30-item Mini-IP, not the full Interest Profiler. Section 3(b)(2) requires a Validation Study if one "only use[s] a part of" the Licensed Material. Is using the official Mini-IP short form itself a "use of only a part" under the Developer License, or is the Mini-IP meant to be usable standalone under CC BY-ND 4.0?
> 4. Would the future step described above (unchanged items; our own correlation of the user's profile with O*NET Database occupational profiles, plus our curated links) change the license determination for the Tools themselves?
> 5. If the Developer License applies, §3(b) requires a Validation Study consistent with the *Standards for Educational and Psychological Testing* (AERA/APA/NCME). For verbatim items used in Spanish with Chilean secondary students: (a) does the existing O*NET validation of the Spanish Mini-IP cover this use as-is, or is a local validation expected before an academic pilot, and before commercial use? (b) What scope of validation would satisfy §3(b) in a case where items, purpose, and scoring are unchanged? (c) Which parts of §3(b)(3) notices (launch screens, README, modification description) would then be required, given that we make no modifications to the items?
> 6. Both license options appear royalty-free. Please confirm that no fee, approval, or prior permission is required for paid use in Chile beyond complying with the applicable license, and that developer registration (`/register`, described on the license page as optional) is not a condition of either license.
> 7. Please confirm that the official Spanish Mini-IP published by Mi Próximo Paso is covered by the same Tools licenses, and that verbatim redistribution from Chile is permitted under CC BY-ND 4.0. Are there any additional restrictions on the Spanish version?
>
> We are not requesting legal advice; we are asking for the licensor's determination of which license covers the uses described, so we can comply before any wider or commercial release. If customer service is not the right office for this determination, we would appreciate a referral to the appropriate contact at the National Center for O*NET Development or USDOL/ETA.
>
> Thank you for your guidance.
>
> Jorge Slimming
> Jefe de proyecto / Product Owner, Grupo 9 — Proyecto Informático
> Grupo 9 — Proyecto Informático, Departamento de Ingeniería Informática y Ciencias de la Computación, Universidad de Concepción
> slimmingjorge@gmail.com
> Country: Chile

## Al recibir la respuesta

| Si la respuesta es… | Acción inmediata |
| --- | --- |
| Opción 1 (CC BY-ND 4.0) alcanza para el uso descrito | Mantener atribución actual y no redistribuir versiones modificadas; registrar la respuesta en LI-1 (el resto del gate legal sigue pendiente) |
| Rige la Developer License | Implementar los avisos de §3(b)(3) y definir con SCI-03 el estudio de validación exigible antes de piloto o venta, según lo que responda O*NET |
| Solo el paso futuro (ocupaciones) exige la Developer License | Separar hitos: el cuestionario puede seguir bajo la opción 1; el ranking de ocupaciones no se libera hasta cumplir la opción 2 |

En todos los casos: anotar fecha, remitente y alcance de la respuesta en el registro de aprobaciones de [`legal-checklist.md`](legal-checklist.md). **Un correo enviado no aprueba nada**: LI-1 se mantiene bloqueante hasta la respuesta y su revisión legal.
