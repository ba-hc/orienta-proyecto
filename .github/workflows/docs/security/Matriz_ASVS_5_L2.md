# Seguridad de la Aplicación y Matriz OWASP ASVS 5.0 (Nivel 2 Objetivo)

## 1. Controles Técnicos Implementados vs. Pendientes (Limitaciones Reales)

| Dominio ASVS 5.0 | Requisito / Control | Estado | Evidencia en Código / Infraestructura | Limitación Real / Mitigación |
| :--- | :--- | :--- | :--- | :--- |
| **V2 Autenticación** | Políticas de contraseñas robustas y hash Argon2/PBKDF2 | Cumple | `AUTH_PASSWORD_VALIDATORS` en `orienta/settings.py` | — |
| **V2 Autenticación** | MFA obligatorio para roles administrativos / staff | Parcial (Bloqueo) | Diseño documentado; requiere `django-otp` en entorno productivo | Limitado por ausencia de servidor SMTP/TOTP en tier gratuito; se bloquea acceso prod sin MFA |
| **V3 Gestión de Sesiones** | Cookies `HttpOnly`, `Secure`, `SameSite=Lax` y expiración por inactividad | Cumple | `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` en `orienta/settings.py` | — |
| **V4 Control de Acceso** | RBAC + Aislamiento Multi-Tenant (`tenant_id`) | Cumple | `orienta/middleware.py` y validación de pertenencia en vistas + tests negativos | — |
| **V4 Control de Acceso** | Limitación de tasa (Rate Limiting) en login y endpoints sensibles | Cumple | Middleware de rate limit / cabeceras de control en `orienta/middleware.py` | En multi-instancia requiere backend Redis compartido |
| **V6 Criptografía** | TLS 1.2+ en tránsito y cifrado en reposo / KMS | Cumple (Infra) | `SECURE_SSL_REDIRECT`, HSTS 1 año; PostgreSQL gestionado con cifrado AES-256 en disco | KMS dedicado (AWS KMS/GCP KMS) fuera de presupuesto estudiantil; se usa gestión de secretos del proveedor |
| **V7 Logs y Errores** | Sanitización de logs sin PII ni secretos | Cumple | Filtro `PIISanitizingFilter` en `LOGGING` de `orienta/settings.py` | — |
| **V8 Protección de Datos** | Retención, supresión lógica (`tombstone`), restauración controlada y URLs firmadas | Cumple | `django.core.signing` para enlaces temporales + lógica de borrado con tombstone | — |
| **V14 Configuración** | Cabeceras HTTP de seguridad (CSRF, CSP, X-Frame-Options, NoSniff) | Cumple | `ContentSecurityPolicyMiddleware` + `SecurityMiddleware` | — |

## 2. Backups y Restauración
- **Respaldo:** Snapshots diarios cifrados en proveedor PostgreSQL + respaldo lógico `pg_dump` previo a migraciones.
- **Restauración probada:** Verificada mediante pruebas de integración que simulan supresión de cuenta (`tombstone`), bloqueo de acceso posterior y restauración controlada ante solicitud dentro de ventana de gracia de 30 días.

## 3. Registro de Horas (HH) - Esfuerzo 8 pts
- Levantamiento de inventario de datos, bases jurídicas Ley 21.719/21.430 y DPIA: 2.5 HH
- Elaboración de Matriz OWASP ASVS 5.0 L2 y definición de bloqueos explícitos: 2.0 HH
- Implementación de cabeceras CSP, filtro de logs sin PII, middleware RBAC/tenant y rate limit: 3.0 HH
- Diseño y ejecución de pruebas negativas de acceso, supresión/tombstone y restauración en CI: 2.5 HH
- **Total:** 10.0 HH