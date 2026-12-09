# Matriz de riesgos E4

Probabilidad e impacto son juicios ordinales (`A` alto, `M` medio, `B` bajo), no frecuencias observadas. «Dueño de respuesta» indica el rol que coordina; no acredita aceptación personal ni horas.

| ID | Categoría | Riesgo y disparador | P | I | Mitigación o acción | Estado / residual | Dueño |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Datos | El catálogo mezcla períodos o publica un atributo sin ciclo | A | A | Snapshot 2027, campos no verificados ausentes, fuente por campo | Materializado: páginas sin vigencia explícita; 3 planes requieren confirmación | Datos |
| R02 | Validación | No hay sesiones externas de uso | A | A | Protocolo y planilla listos; encuesta E1 como antecedente, no como usabilidad | Abierto: la encuesta no demuestra adopción | QA / gestión |
| R03 | Legal/ética | Uso de datos de menores sin protocolo ni entorno cerrado | M | A | Demo sintética, sin RUT; gates de TLS, cifrado y consentimiento | Abierto: no habilitar piloto por tener demo | Datos / privacidad |
| R04 | Técnica | SQLite bajo 50 sesiones presenta bloqueos o p95 > 1 s | M | A | Transacciones, índices y constraints; carga 50 VU/600 s | Medición local archivada; PostgreSQL sin repetir | Arquitectura |
| R05 | Seguridad | Un formulario legítimo devuelve 403 por CSRF | M | A | Política same-origin y pruebas negativas | Corregido y verificado en E3; vigilar cambios de proxy | Arquitectura / QA |
| R06 | Terceros | Una fuente oficial rechaza la descarga o cambia | A | M | PDF descargado con hash; extractos verificables; no depender de red en demo | Materializado: 403 en HTML; mitigado con copia local | Operación / datos |
| R07 | Equipo | Contribución, HH o actas sin evidencia | M | A | Separar asignación de autoría; plantillas sin firmas; registro por integrante | Abierto: faltan HH, actas y reflexiones | Gestión |
| R08 | Calendario | E3/E4 llegan después de la semana de referencia | A | A | Guion y reserva técnica; recorte de Could/Won't | Atraso documental materializado; fecha oficial por confirmar | Gestión |
| R09 | Accesibilidad | Etiqueta visible no coincide con el nombre accesible | M | M | Texto visible en `aria-label`; revisión automática | Corregido en E3; revisión manual pendiente | QA |
| R10 | Continuidad | No hay responsable ni acuerdo para el período siguiente | M | A | Runbook local, retiro y eliminación; cotización previa | Abierto: demo académica no acredita operación | Operación |
| R11 | Derechos E2 | El paquete recuperado amplía exposición de marca o metadatos | M | M | Se excluyeron diapositivas y duplicados PDF/DOCX; inventario con permisos | Residual: sin licencia; marca UdeC no verificada | Gestión / propietario |
| R12 | Informe E4 | Faltan capítulos, revisión cruzada o evidencia de otras issues | A | A | Matriz R4 y manifiesto; marcar pendientes sin inventar resultados | Abierto: depende de ACA-02/03 y evidencia técnica | Gestión |
| R13 | Defensa E5 | La demo falla o solo la opera una persona | M | A | Entorno alternativo, datos sintéticos, guion y checklist | Abierto: no hay ensayo cronometrado | Todos |
| R14 | Instrumento | Se presenta la ficha de 12 ítems como Mini-IP o RIASEC validado | M | A | Declarar límite en SRS, informe y defensa; no cerrar SCI-01/03 sin derechos y validación | Abierto: decisión externa | Ciencias / propietario |

## Riesgos cerrados o con residual bajo

- R05 y R09 tuvieron corrección técnica en E3; su residual es de regresión, no de diseño.
- R06 se mitigó con una copia local del PDF y extractos; no se declara licencia de redistribución.
- R11 se redujo al excluir material redundante; no se resolvió la licencia.

## Revisión

La matriz debe revisarse con el equipo antes de E4. Cada dueño debe aceptar el rol, indicar una acción con fecha y registrar el residual. Una celda sin aceptación es una propuesta, no un compromiso.
