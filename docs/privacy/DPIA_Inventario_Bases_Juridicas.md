# Inventario de Datos Personales, Bases Jurídicas y DPIA (Orienta)

- **Normativa aplicable:** Ley N° 19.628, Ley N° 21.719 (Protección de Datos Personales, Chile) y Ley N° 21.430 (Garantías y Protección Integral de los Derechos de la Niñez y Adolescencia).
- **Estado de bloqueo:** **PROHIBIDO el uso de datos reales de estudiantes/NNA** hasta aprobación jurídica (`BIZ-01`) y cierre de controles críticos de este issue. Solo se opera con datos sintéticos.

## 1. Inventario de Tratamientos y Bases Jurídicas (Ley 21.719)

| Categoría de Dato | Ejemplos en el Sistema | Titular | Base Jurídica (Ley 21.719) | Plazo de Retención | Mecanismo de Supresión |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Identificación y Contacto** | Nombre, correo electrónico, hash de contraseña, `tenant_id` | Estudiante (14–18 años) / Apoderado / Staff | Consentimiento expreso, informado y específico (Art. 12) + Asentimiento/Autorización parental según tramo etario | Duración del año académico + 30 días de gracia | Borrado lógico inmediato (`tombstone`) + purga física programada a 30 días |
| **Preferencias Vocacionales** | Áreas de interés, prioridades de carreras UdeC 2027, carreras guardadas | Estudiante | Consentimiento expreso del titular (revocable en 1 clic) | Fin del proceso de admisión vigente | Anonimización irreversible o borrado en cascada |
| **Consentimiento y Auditoría** | Versión de política aceptada (`consent_version`), fecha/hora UTC, IP truncada, estado de revocación | Estudiante / Apoderado | Obligación legal y demostración de cumplimiento proactivo (Art. 14 ter) | 5 años (solo metadatos de prueba de consentimiento, sin payload vocacional) | Tombstone inmutable |
| **Analítica e Investigación** | Métricas agregadas de uso, encuestas de usabilidad reanalizadas | Población anonimizada | Interés legítimo / Fines estadísticos y científicos previa **anonimización irreversible** (Art. 3) | Indefinido (dato no personal tras disociación) | N/A (separado de BD transaccional) |

## 2. Evaluación de Impacto (DPIA) y Protección de NNA (Ley 21.430)
- **Evaluación de edad y asentimiento/consentimiento versionado:**
  - **Menores de 14 años:** Tratamiento bloqueado por defecto salvo autorización expresa verificable del padre, madre o representante legal (Art. 16 ter Ley 21.719 y principio de autonomía progresiva Ley 21.430).
  - **Adolescentes (14 a 17 años):** Requieren **asentimiento informado** en lenguaje claro adaptado a su edad (`version_politica_nna_v1`) más notificación/autorización parental según alcance definido por `BIZ-01`.
  - **Mayores de 18 años:** Consentimiento directo versionado (`version_politica_adulto_v1`).
- **Separación de Investigación:** Los datos exportados para análisis estadístico (`herramientas/reanalizar_encuestas.py`) se extraen exclusivamente desde vistas disociadas sin identificadores directos (`email`, `nombre`, `rut`) ni vinculación reversible con el `tenant_id` operacional.
- **Ejercicio de Derechos ARSOP+ (Acceso, Rectificación, Supresión, Oposición, Portabilidad):**
  - El usuario puede revocar su consentimiento y solicitar supresión inmediata desde su perfil (`/account/delete/`), generando un registro **tombstone** que bloquea re-procesamiento y purga las tablas transaccionales.

## 3. Bloqueos Explícitos Vigentes
1. **Bloqueo BIZ-01 (Revisión Jurídica):** Ningún establecimiento educacional puede cargar nóminas reales mientras `BIZ-01` no firme los textos finales de avisos de privacidad y formularios de asentimiento NNA.
2. **Bloqueo Técnico MFA/KMS:** El acceso de cuentas administrativas de producción permanece bloqueado hasta habilitar MFA obligatorio y gestión de llaves externa (KMS).