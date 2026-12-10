# BIZ-01 · Checklist legal y de licencias antes de comercializar

- **Versión:** 1 · 10-12-2026 · Issue BIZ-01 (#19)
- **Estado:** el checklist está preparado. **Ningún ítem tiene aprobación de un profesional.** Este documento ordena preguntas y evidencia; no es asesoría legal.
- **Regla de bloqueo** (aceptación de BIZ-01): mientras los ítems marcados **Bloqueante** no estén aprobados por un profesional competente, no se venden licencias ni se cargan datos reales. Gate G4 en [`docs/release/gates.md`](../release/gates.md).

## 1. Titularidad y propiedad intelectual

| # | Ítem | Hechos verificados | Pregunta para el profesional | Estado |
| --- | --- | --- | --- | --- |
| PI-1 | Acuerdo de PI entre los cinco integrantes | El código tiene aportes de 5 cuentas (historial Git, PR #1–#36) | ¿Quién es titular? ¿Una sociedad, cesión, licencias cruzadas? | **Bloqueante** · pendiente |
| PI-2 | Normativa de la UdeC sobre obras de estudiantes en asignaturas | El proyecto nace en Proyecto Informático (DIICC) | ¿Aplica algún reglamento de PI de la UdeC que reclame derechos sobre obras de curso? | **Bloqueante** · pendiente |
| PI-3 | Licencia del repositorio (decisiones D1/D2 de H1) | Repositorio público sin licencia declarada (verificado el 23/11/2026). Sin licencia rigen todos los derechos reservados (Ley 17.336) | ¿Repositorio privado o licencia abierta? ¿Es compatible con vender? | Decisión del equipo · pendiente |
| PI-4 | Marca «Orienta» | Sin búsqueda en INAPI registrada | Búsqueda de anterioridad y solicitud en las clases 9, 41 y 42 | Pendiente |
| PI-5 | Uso del nombre y la identidad UdeC (D7) | La interfaz dice «Universidad de Concepción» en el pie y en el catálogo («Catálogo UdeC 2027»). Es uso nominativo de ofertas públicas | ¿Hace falta autorización o un descargo? ¿Qué uso de la marca UdeC está permitido? | **Bloqueante** para la oferta comercial · pendiente |

## 2. Licencias de contenido de terceros

| # | Contenido | Licencia y cumplimiento en el código | Riesgo abierto | Estado |
| --- | --- | --- | --- | --- |
| LI-1 | O*NET® Interest Profiler (Mini-IP) en español, 30 ítems sin modificar | O*NET Career Exploration Tools: opción 1 **CC BY-ND 4.0** (copiar sin modificar, con atribución, enlace a la licencia y sin redistribuir versiones modificadas). La atribución literal se muestra en la página del cuestionario y en el PDF (SCI-04, #36) | ¿Calcular el perfil y vincularlo a ocupaciones con mappings propios cuenta como versión «extendida»? Si es así, rige la opción 2 (**O*NET Tools Developer License**), que exige «validar todos los productos» que incorporen contenido de las herramientas, lo que se cruza con SCI-03. Confirmar además que la traducción oficial (*Mi Próximo Paso*) está cubierta | **Bloqueante** · consulta enviada el 10-12-2026 ([consulta-onet-licencia.md](consulta-onet-licencia.md); [registro](../release/ejecucion/registro_envio_onet.md)); respuesta pendiente |
| LI-2 | O*NET Database (DATA-02) | CC BY 4.0. La página de sugerencias muestra la atribución con versión y licencia del release cargado | Aún no hay un snapshot real cargado | Pendiente al importar |
| LI-3 | Oferta Admisión 2027 (DEMRE / Mineduc, PDF) | Datos públicos con fuente, fecha y SHA-256 por ficha | Confirmar los términos de reutilización de acceso.mineduc.cl | Pendiente |
| LI-4 | Aranceles 2026 (Decreto U. de C. 2025-158) | Documento público; extracto curado con SHA-256 y período | Sin riesgo identificado; confirmar con PI-5 | Pendiente |
| LI-5 | Tipografías Roboto y Poppins | Licencias en `docs/identidad/fuentes` | Ninguno conocido | Revisar |
| LI-6 | Dependencias de software | Django (BSD), cryptography (Apache-2.0/BSD), gunicorn (MIT), psycopg (LGPL-3.0, enlace dinámico), whitenoise (MIT), dj-database-url (BSD). El SBOM está en REL-01 | psycopg es LGPL: distribuirlo sin modificar es compatible con un producto propietario; confirmar | Revisar |

## 3. Datos personales y menores

| # | Ítem | Estado técnico | Pendiente | Estado |
| --- | --- | --- | --- | --- |
| DP-1 | DPIA | Borrador con inventario real ([DPIA](../privacy/DPIA_Inventario_Bases_Juridicas.md)) | Revisión profesional | **Bloqueante** |
| DP-2 | Aviso de privacidad `AVISO-2026-12-v1` | Publicado como borrador en `/privacidad/` | Identidad legal del responsable, canal de derechos, plazo de retención | **Bloqueante** |
| DP-3 | Régimen de NNA (Ley 19.628 modificada por la Ley 21.719, vigente desde el 15-10-2027 según la Ley 21.855; Ley 21.430) | Autorregistro solo desde los 14 años; menores de 14 solo con invitación que registra la autorización del representante | ¿Basta la declaración del establecimiento? ¿El perfil de intereses es dato sensible (menores de 16)? | **Bloqueante** |
| DP-4 | Contrato con establecimientos y anexo de encargo de tratamiento | El modelo técnico está en la [matriz de roles](../product/Matriz_Roles.md) | Redactar el contrato y el anexo (finalidad, instrucciones, subencargados, devolución y borrado; la baja está implementada en `dar_baja_institucion`) | **Bloqueante** |
| DP-5 | Subencargados y transferencia internacional | El hosting no está elegido. Render, por ejemplo, no tiene región en Sudamérica | Elegir proveedor y región; cláusulas de transferencia | **Bloqueante** |
| DP-6 | Retención | Configurable (`ORIENTA_RETENTION_DAYS`, provisional 365) | Plazo aprobado e informado en el aviso | Pendiente |

## 4. Comercial y tributario

| # | Ítem | Pendiente | Estado |
| --- | --- | --- | --- |
| CT-1 | Vehículo legal para facturar (persona jurídica, inicio de actividades en el SII) | Definir quién vende y cómo se reparten ingresos y responsabilidades (ligado a PI-1) | **Bloqueante** |
| CT-2 | Términos de uso | Borrador en `/terminos/` (no vigente) | Pendiente |
| CT-3 | Precio | CLP 6.000–8.000 por estudiante al año y mínimo de CLP 450.000 son **hipótesis** ([offer.md](offer.md)) | Validar con compradores (BIZ-02) |
| CT-4 | Ley del Consumidor (19.496) | Aplica si se vende directo a familias; la oferta actual es B2B | Confirmar |
| CT-5 | Facturación e IVA | Asesoría contable | Pendiente |

## 5. Registro de aprobaciones

| Fecha | Ítem | Profesional o instancia | Resultado | Respaldo (fuera de Git si es confidencial) |
| --- | --- | --- | --- | --- |
| 10-12-2026 | LI-1 | O*NET Customer Service (`onet@onetcenter.org`) — consulta enviada | **Enviada, sin respuesta.** Remitente Jorge Slimming; Message-ID `<CAFEmail-20261210-orienta-minip@orienta.udec.cl>`. LI-1 sigue bloqueante hasta la respuesta y su revisión legal. | `docs/release/ejecucion/registro_envio_onet.md`; `.eml` en el respaldo del equipo |
| — | — | — | Sin aprobaciones profesionales a la fecha | — |

No se publican contratos privados ni dictámenes en el repositorio. Aquí se registra solo la fecha, el ítem, el resultado y dónde está el respaldo.
