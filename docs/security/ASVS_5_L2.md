# Matriz OWASP ASVS 5.0 · nivel 2 objetivo · Orienta

- **Versión:** 2 · 10-12-2026 · Issue ENG-02 (#10) · PR #32
- **Alcance:** autoevaluación del equipo por capítulo. **No es una verificación ASVS independiente** ni recorre los 345 requisitos uno por uno. Una auditoría o prueba de penetración autorizada sigue pendiente (REL-01, gate G3).
- **Versión 1:** propuesta de @mauromg18 (`eb3d1f3`). Usaba la numeración de ASVS 4.0 y marcaba «Cumple» controles que no existían. Esta versión solo marca «Cumple» lo que tiene prueba en `tests/`.

Estados: **Cumple** (control implementado y probado), **Parcial** (falta una parte, indicada), **Pendiente** (no implementado), **N/A** (la función no existe en Orienta).

| Capítulo ASVS 5.0 | Estado | Evidencia | Brecha / bloqueo |
| --- | --- | --- | --- |
| V1 Encoding and Sanitization | Cumple | Autoescape de plantillas Django; ORM sin SQL dinámico; sin deserialización de datos del usuario | — |
| V2 Validation and Business Logic | Cumple | Formularios con rangos (0..4, 1..3), par distinto, doble revisión de mappings; `tests/test_workflow.py`, `tests/test_data02.py` | — |
| V3 Web Frontend Security | Cumple | CSP `default-src 'none'` sin inline, `X-Frame-Options: DENY`, COOP/CORP, `Permissions-Policy`, cookies `SameSite=Strict`; `test_security_headers_on_every_response` | — |
| V4 API and Web Service | N/A parcial | Sin API pública; endpoints JSON propios (`snapshot`, exportación) exigen sesión y propietario | — |
| V5 File Handling | N/A | No hay carga de archivos de usuarios; los importadores leen archivos locales del operador | — |
| V6 Authentication | Parcial | Contraseña ≥ 12 + lista común; límite persistente por IP/alias (`ThrottleTests`); TOTP obligatorio para personal con límite de 5 fallos en 15 min y 100 en 30 días (`MFATests`, corregido en `f087491`) | Sin verificación contra contraseñas filtradas; sin MFA opcional para estudiantes |
| V7 Session Management | Cumple | Sesión de 30 min que expira al cerrar; rotación al iniciar sesión y al verificar MFA; cookies `__Host-`, `Secure`, `HttpOnly` en prod | — |
| V8 Authorization | Cumple | Filtro por propietario en todas las vistas; 404 ante ID ajeno; personal separado; `test_cross_account_routes_return_404` | Matriz de roles institucionales probada en PROD-02 (`tests/test_prod02.py`) |
| V9 Self-contained Tokens | Cumple | Enlaces firmados con caducidad (`sign_link`/`read_link`); sin JWT | — |
| V10 OAuth and OIDC | N/A | Sin federación | — |
| V11 Cryptography | Parcial | AES-256-GCM con nonce aleatorio y AAD; PBKDF2 de Django; claves por entorno con validación de largo; rotación probada | **Sin KMS/HSM**: la clave vive en variables de entorno o secretos montados |
| V12 Secure Communication | Parcial | En prod: redirección HTTPS, HSTS 1 año, cookies `Secure`; `check --deploy` sin advertencias en CI | TLS lo termina el proxy del proveedor, que aún no se elige |
| V13 Configuration | Cumple | Falla cerrada sin secretos (`tests/test_entornos.py`); `DEBUG` imposible en prod; imagen sin privilegios; dependencias fijadas | SBOM y auditoría de dependencias en REL-01 |
| V14 Data Protection | Parcial | Minimización (sin datos civiles), `Cache-Control: no-store`, exportación, supresión, retención y lápidas | Plazo de retención y respaldos pendientes de aprobación legal |
| V15 Secure Coding and Architecture | Parcial | Monolito con dependencias mínimas; Ruff en CI; revisión por PR | Sin análisis estático de seguridad dedicado |
| V16 Security Logging and Error Handling | Cumple | Eventos sin identidad; correlación `X-Request-ID`; filtro de PII en todos los handlers; sin trazas al cliente | Centralización y alertas en ENG-03 |
| V17 WebRTC | N/A | Sin WebRTC | — |

## Hallazgos abiertos

| ID | Severidad | Descripción | Dueño | Estado |
| --- | --- | --- | --- | --- |
| SEC-01 | Media | La clave de cifrado no está en un KMS | ENG-02 / operación | Abierto: depende del proveedor |
| SEC-02 | Media | El tramo de edad es autodeclarado | BIZ-01 | Abierto: mitigado con invitación institucional |
| SEC-03 | Baja | Sin chequeo de contraseñas filtradas (k-anonymity) | ENG-02 | Abierto |
| SEC-04 | — | Falta prueba de penetración autorizada | REL-01 | Pendiente |

No hay hallazgos altos ni críticos conocidos. Eso no reemplaza una auditoría independiente.
