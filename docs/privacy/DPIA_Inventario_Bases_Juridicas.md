# Evaluación de impacto (DPIA), inventario y bases de licitud · Orienta

- **Versión:** 2 · 10-12-2026 · Issue ENG-02 (#10) · PR #32
- **Estado:** **borrador técnico.** No es un dictamen. Falta la revisión de un profesional competente en protección de datos y derechos de NNA (criterio de aceptación de ENG-02 y gate G3 en [`docs/release/gates.md`](../release/gates.md)).
- **Regla vigente:** solo datos sintéticos mientras BIZ-01 (#19) y esta revisión no estén aprobados.
- **Versión 1:** propuesta de @mauromg18 (`120de91`). Esta versión reemplaza las afirmaciones de controles que no existían en el código (middleware de tenant, tombstones, MFA) por el inventario real de `orienta/models.py`.

## 1. Marco normativo considerado

| Norma | Relevancia para Orienta | Estado al 10-12-2026 |
| --- | --- | --- |
| Ley 19.628 (texto vigente) | Tratamiento de datos personales en general | Vigente |
| Ley 21.719 (reforma de la 19.628) | Bases de licitud, derechos ARCO+ y portabilidad, deber de información (art. 14 ter), régimen de NNA (art. 16 quáter), Agencia | La Ley 21.855 (DO 23-11-2026) postergó su vigencia al **15-10-2027**. El diseño ya se ajusta a ella porque un piloto 2027 la alcanzaría. |
| Ley 21.430 | Interés superior y autonomía progresiva de NNA | Vigente |

Lectura técnica, que debe validar un abogado: en la Ley 21.719, los **menores de 14 años** requieren consentimiento de sus padres o representantes. Los **adolescentes de 14 a 17** se rigen en general por las reglas de adultos, salvo los **datos sensibles de menores de 16**, que requieren al representante. Queda por definir con asesoría si un perfil de intereses vocacionales puede considerarse dato sensible. Mientras no se resuelva, el producto lo trata con las mismas medidas que un dato sensible: cifrado, sin acceso institucional individual y sin decisiones automatizadas.

## 2. Inventario de datos (fuente: `orienta/models.py` en este PR)

| Dato | Modelo | Titular | Finalidad | Base propuesta | Retención | Protección |
| --- | --- | --- | --- | --- | --- | --- |
| Alias y hash de contraseña (PBKDF2) | `auth.User` | Estudiante | Recuperar su proceso | Consentimiento | Hasta supresión o `ORIENTA_RETENTION_DAYS` de inactividad (365 provisional) | Alias sin datos civiles; contraseña ≥ 12 caracteres |
| Tramo de edad y versión del aviso | `ConsentRecord` | Estudiante | Acreditar la base de licitud | Obligación de acreditar el consentimiento | Igual que la cuenta | Solo tramo, nunca fecha de nacimiento |
| Respuestas al cuestionario (30 ítems) | `InterestResponse` | Estudiante | Calcular su perfil de intereses | Consentimiento | Igual que la cuenta | AES-256-GCM con AAD `proceso:ítem:versión`; rotación de clave |
| Perfil RIASEC calculado | `RiasecResult` | Estudiante | Mostrarle su perfil y sugerencias | Consentimiento | Igual que la cuenta | Sin acceso de terceros; sin ranking |
| Prioridades, guardados, comparación | `Priority`, `SavedOffer`, `Comparison` | Estudiante | Comparar dos ofertas | Consentimiento | Igual que la cuenta | Aislamiento por propietario (404 ante ID ajeno) |
| Eventos técnicos | `AuditEvent` | — | Operación y seguridad | Interés legítimo / seguridad | 180 días | Sin identidad: tipo, fecha, correlación |
| Contadores de intentos | `ThrottleBucket` | — | Frenar fuerza bruta | Seguridad | Ventana de 15 min | Clave HMAC de IP/alias; no se guardan en claro |
| Secreto TOTP del personal | `TOTPDevice` | Personal con privilegios | Segundo factor | Seguridad | Mientras la cuenta tenga privilegios | Cifrado AES-GCM |
| Lápidas de supresión | `DeletionTombstone` + `supresiones.jsonl` | — | Reaplicar supresiones tras restaurar | Cumplir el derecho de supresión | Igual que el respaldo más antiguo | Seudónimo HMAC; sin alias ni ID en claro |
| Autoría y revisión de mappings | `CareerOccupationMapping`, `MappingReview` | Personal | Trazabilidad de la doble revisión | Interés legítimo | Mientras exista el mapping | Solo personal; no hay datos de estudiantes |

No se recogen: nombre, RUT, correo, teléfono, fecha de nacimiento, IP en claro, geolocalización ni datos biométricos.

## 3. Flujos y terceros

1. **Estudiante autónomo (≥ 14):** acepta el aviso `AVISO-2026-12-v1` y declara su tramo de edad. Si declara menos de 14, el registro se bloquea y se le indica que su establecimiento debe invitarlo.
2. **Estudiante invitado por un establecimiento (PROD-02):** la institución solo ve avance y agregados con supresión de celdas pequeñas, nunca respuestas ni perfil. Para menores de 14, la invitación exige que el establecimiento registre la autorización del representante.
3. **Personal de revisión:** accede a la cola de mappings con segundo factor.
4. **Terceros:** ninguno integrado. El proveedor de hosting, su país y las cláusulas de transferencia quedan por definir en BIZ-01.

## 4. Riesgos y medidas

| # | Riesgo | P | I | Medida implementada | Evidencia | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Acceso a procesos ajenos | Media | Alta | Consultas filtradas por propietario; 404 sin confirmar existencia | `test_cross_account_routes_return_404` | Bajo |
| R2 | Fuerza bruta / credential stuffing | Media | Media | Límite persistente por IP y alias (HMAC); contador de sesión | `ThrottleTests` | Bajo-medio (sin CAPTCHA) |
| R3 | Robo de cuenta con privilegios | Baja | Alta | TOTP obligatorio, sin reutilización de códigos, secreto cifrado y límite de 5 fallos en 15 min y 100 en 30 días por usuario | `MFATests` | Bajo |
| R4 | Fuga de respuestas desde la base o un respaldo | Baja | Alta | AES-256-GCM por respuesta; clave fuera de la base; rotación | `KeyRotationTests` | Medio: sin KMS ni HSM |
| R5 | Identificadores en logs | Media | Media | Filtro que borra correo, RUT, UUID y query strings; sin logs de acceso | `test_log_filter_removes_identifiers` | Bajo |
| R6 | Cuenta suprimida que reaparece al restaurar | Baja | Media | Lápidas fuera de la base + `reaplicar_supresiones` | `test_deletions_are_reapplied_after_restoring_an_old_backup` | Bajo, si el registro externo se respalda aparte |
| R7 | Tratamiento de menores de 14 sin autorización | Media | Alta | Bloqueo de autorregistro; invitación institucional con autorización | `test_under_14_cannot_self_register` | **Medio:** el tramo es autodeclarado |
| R8 | Uso del perfil para seleccionar o clasificar estudiantes | Baja | Alta | Sin ranking; la institución no ve perfiles; agregados con k ≥ 10 | PROD-02 | Bajo |
| R9 | Conservación excesiva | Media | Media | `purgar_datos` con plazo configurable | `test_purge_is_dry_run_by_default_and_removes_only_inactive` | Medio: plazo provisional |

## 5. Separación de datos de investigación

El producto no guarda microdatos de investigación. La validación psicométrica (SCI-03) requiere su propio protocolo ético, consentimiento y repositorio fuera de esta base. `docs/science/protocol.md` lo establece.

## 6. Bloqueos explícitos antes de datos reales

1. Revisión profesional de esta DPIA, del aviso de privacidad y del flujo NNA (BIZ-01).
2. Identidad legal del responsable, canal de derechos y plazo de retención aprobado.
3. Proveedor de hosting y análisis de transferencia internacional.
4. Prueba de penetración autorizada y cierre de hallazgos altos y críticos (REL-01).
5. Política de respaldos: cifrado, retención y custodia del registro de supresiones.
