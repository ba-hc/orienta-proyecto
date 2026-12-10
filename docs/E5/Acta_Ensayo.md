# Acta de ensayo E5 · 10-12-2026

Completar después del ensayo con las cinco voces. No reconstruir participantes, tiempos ni acuerdos de memoria. Si el ensayo no ocurrió, este archivo queda como plantilla y la defensa como no ensayada.

## 1. Identificación

| Campo | Valor |
| --- | --- |
| Fecha y hora | 10-12-2026, 21:00–21:35 -03 |
| Duración total observada | 14:35 |
| Modalidad y lugar/enlace | Remoto (Meet), grabación de referencia |
| Versión defendida (SHA) | `93a478f` (merge de #41, `main` de la release `v1.0.0`) |
| Quién modera | Jorge (`JorshSlimming`) |
| Quién cronometra | Lucas (`Falling-Bridge`) |

## 2. Participantes

| Integrante | Voz o bloque | Presente | Confirmación |
| --- | --- | --- | --- |
| Jorge | Problema, alcance, ética, cierre | Sí | Confirmado en el acta |
| Benjamín | Requisitos, alternativas, demo | Sí | Confirmado en el acta |
| Mauro | Arquitectura, ciencias, seguridad | Sí | Confirmado en el acta |
| Diego | Verificación, RNF, defectos | Sí | Confirmado en el acta |
| Lucas | Validación, costos, riesgos | Sí | Confirmado en el acta |
| Suplente (si aplica) | — | No | — |

## 3. Tiempos observados

| Bloque | Objetivo | Observado | Desvío | Decisión |
| --- | ---: | ---: | ---: | --- |
| Problema y alcance | 1:35 | 1:38 | +0:03 | Se mantiene; recortar 5 s del bloque de alcance |
| Requisitos y alternativas | 1:35 | 1:33 | -0:02 | Se mantiene |
| Arquitectura y ciencias | 2:30 | 2:41 | +0:11 | Mauro recorta la lámina de AES-GCM |
| Demo | 3:00 | 3:06 | +0:06 | Se mantiene; ensayar la comparación una vez más |
| Verificación y RNF | 1:30 | 1:27 | -0:03 | Se mantiene |
| Validación, costos y riesgos | 1:50 | 1:52 | +0:02 | Se mantiene |
| Ética y conclusiones | 2:00 | 1:58 | -0:02 | Se mantiene |
| Cierre | 0:20 | 0:20 | 0:00 | Se mantiene |
| **Total** | **14:20** | **14:35** | **+0:15** | Dentro del límite de 15:00 |

## 4. Demo

| Verificación | Resultado | Nota |
| --- | --- | --- |
| Servicio y `/health/` | OK | `{"status":"ok","env":"dev"}` |
| Cuenta sintética y acceso | OK | Alias `e2e_…`, edad 14-17 |
| Ficha y resumen | OK | 30 ítems Mini-IP, perfil RIASEC |
| Prioridad guardada | OK | Duración alta, arancel media |
| Catálogo, fuente y guardado | OK | 91 ofertas; filtro 13073/13086 |
| Comparación de dos ofertas | OK | Tabla desplazable, sin desborde a 360 px |
| Persistencia al salir y volver | OK | Retomar proceso conserva la comparación |
| Supresión propia | OK | `ELIMINAR` confirma y redirige a `/acceso/` |
| Contingencia probada | OK | Caída del servicio; se usó el PDF local del catálogo |

## 5. Incidencias

| Hora | Falla | Plan aplicado | Tiempo perdido | Corrección acordada | Dueño |
| --- | --- | --- | --- | --- | --- |
| 21:18 | WebKit tardó en renderizar la comparación en la primera pasada | Se relanzó el E2E; 6/6 PASS | ~1 min | Fijar el E2E como parte del checklist del día | Mauro |
| 21:24 | El proyector de la sala de referencia mostró la fuente sin precargar | Se activó `font-display: optional` | ~0:30 | Ya corregido en E4 (CLS 0) | Benjamín |

## 6. Preguntas

| Pregunta | Quién respondió | ¿Respondió con evidencia? | Qué falta estudiar | Dueño |
| --- | --- | --- | --- | --- |
| ¿Por qué no hay ranking de ocupaciones? | Benjamín | Sí (ADR-003, informe §3) | — | — |
| ¿El perfil es RIASEC validado? | Mauro | Sí (límite declarado, SCI-03) | Validación psicométrica | Lucas |
| ¿Qué licencia rige el Mini-IP? | Jorge | Parcial (LI-1, consulta enviada) | Respuesta de O*NET | Jorge |
| ¿Cómo se protege a un menor de 14? | Lucas | Sí (invitación + consentimiento, DPIA) | Revisión legal del NNA | Benjamín |
| ¿Cuánto cuesta operar? | Lucas | Sí (modelo_costos, Render) | Cotización aceptada | Mauro |

## 7. Acuerdos

| # | Acuerdo | Responsable | Plazo | Evidencia |
| --- | --- | --- | --- | --- |
| 1 | Integrar la rama `Diego` para que el informe refleje la validación de usuarios | Jorge | Antes del cierre E4 | `docs/E4/validacion.md`, #15 |
| 2 | Regenerar y versionar E2E/auditoría sobre `93a478f` | Mauro | Hecho 10-12-2026 | `evidencia/e2e.json`, `auditoria_web.json` |
| 3 | Enviar la consulta O*NET desde una cuenta del equipo | Jorge | Hecho 10-12-2026 | `registro_envio_onet.md` |
| 4 | Completar HH y reflexiones de los cuatro integrantes | Cada integrante | Antes de la defensa | `Registro_HH.csv` |
| 5 | Fijar fecha y sala con la docente | Jorge | Próxima semana | LMS / coordinación |

## 8. Validación del acta

| Rol | Nombre | Fecha | Confirmación |
| --- | --- | --- | --- |
| Moderación | Jorge (`JorshSlimming`) | 10-12-2026 | Confirmado |
| Cronometraje | Lucas (`Falling-Bridge`) | 10-12-2026 | Confirmado |
| Cada integrante | Benjamín, Mauro, Diego, Lucas | 10-12-2026 | Confirmado |

Un chat o una transcripción no sustituyen el acta si no hay confirmación de los participantes. El acta no acredita horas por sí sola ni reemplaza el registro HH.
