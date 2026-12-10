# Matriz de roles y objetos · PROD-02

- **Versión:** 1 · 10-12-2026 · Issue PROD-02 (#8)
- **Fuente de verdad:** `orienta/views_institution.py` y `orienta/institutions.py`. Cada celda «No» tiene una prueba negativa en `tests/test_prod02.py`.

| Objeto / acción | Estudiante | Orientación (del establecimiento) | Administración (del establecimiento) | Personal de otro establecimiento | Operador de plataforma |
| --- | --- | --- | --- | --- | --- |
| Propio proceso: respuestas, perfil, prioridades, comparación, PDF, exportación | Sí, solo el suyo | No | No | No | No (sin vista) |
| Compartir o dejar de compartir el propio avance | Sí | No | No | No | No |
| Panel del establecimiento | No (404) | Sí, con MFA | Sí, con MFA | No (404) | No |
| Crear cursos | No | No (404) | Sí | No | No |
| Invitar estudiantes (enlaces de un uso) | No | Sí | Sí | No | Por comando |
| Invitar orientación o administración | No | No (404) | Sí | No | Por comando (`crear_institucion`) |
| Ver agregados del curso (k ≥ 10, solo autorizados) | No | Sí | Sí | No | No |
| Exportar agregados (cola + enlace firmado de 15 min) | No | Sí | Sí | No (404 aun con firma válida) | No |
| Ver alias, respuestas o perfiles de estudiantes | — | **No** | **No** | No | No |
| Ranking de estudiantes o cursos | — | **No existe** | **No existe** | — | — |
| Cupos y alta del establecimiento | No | No | No | No | `crear_institucion` |
| Baja del establecimiento | No | No | No | No | `dar_baja_institucion` (en seco por defecto) |

Reglas transversales:

- **Aislamiento:** un recurso de otro establecimiento responde 404, nunca 403, para no confirmar que existe.
- **Invitaciones:** solo se guarda el hash; el enlace se muestra una vez. Una invitación usada, vencida o inexistente responde lo mismo (410).
- **Cupos:** el cupo se descuenta en la misma transacción que consume la invitación, con bloqueo de fila del establecimiento. Si se agota, la invitación queda sin usar.
- **Menores de 14:** solo pueden entrar con una invitación en la que el establecimiento declaró tener la autorización del representante. El consentimiento queda con base «representante».
- **Supresión de celdas:** un número se muestra solo si es 0, si es el total, o si tanto quienes cumplen como quienes no cumplen son al menos 10.
