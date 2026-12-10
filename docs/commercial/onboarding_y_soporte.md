# Onboarding de establecimientos y soporte

- **Versión:** 1 · 10-12-2026 · Issue BIZ-02 (#20)
- **Estado:** procedimiento listo y ejecutable con las herramientas del producto. **No hay SLA comprometido ni equipo de soporte contratado.** Los tiempos de respuesta son objetivos de diseño.

## 1. Requisitos antes del primer estudiante

1. Contrato y anexo de tratamiento de datos firmados (BIZ-01, DP-4).
2. Gates G3 abiertos según [`docs/release/gates.md`](../release/gates.md).
3. El establecimiento designa a su administración y define sus cursos.
4. Para estudiantes menores de 14 años, el establecimiento obtiene y conserva la autorización escrita de su representante legal. Orienta solo registra que el establecimiento declaró tenerla.

## 2. Pasos de alta (operador de plataforma)

```bash
docker compose run --rm web manage crear_institucion <slug> "<Nombre>" --cupos <N> --url-base https://<dominio>
```

El comando imprime **una** invitación de administración (válida 7 días, un uso). Se entrega por un canal seguro.

## 3. Pasos del establecimiento

1. La administración acepta la invitación, crea su cuenta y configura el segundo factor (TOTP).
2. Crea los cursos en su panel (`/institucion/<slug>/`).
3. En cada curso genera los enlaces de estudiantes (de 1 a 200, vigencia de 1 a 60 días). Para menores de 14 marca la casilla de autorización. Los enlaces se muestran **una sola vez**.
4. Distribuye cada enlace a una sola persona. El estudiante crea su alias y decide si comparte su avance.
5. Sigue el avance agregado del curso y exporta el CSV cuando lo necesite.

## 4. Capacitación sugerida (45 min)

| Bloque | Min | Contenido |
| --- | --- | --- |
| Qué es y qué no es Orienta | 10 | Sin diagnóstico ni ranking; perfil orientativo; datos con fuente |
| Recorrido del estudiante | 15 | Cuestionario, prioridades, catálogo, comparación, informe |
| Panel y privacidad | 15 | Invitaciones, cupos, k ≥ 10, qué no se ve y por qué |
| Preguntas | 5 | |

## 5. Niveles de soporte (propuesta)

| Nivel | Ejemplos | Objetivo de primera respuesta | Quién |
| --- | --- | --- | --- |
| N1 | Uso, enlaces vencidos, olvido de contraseña (no hay recuperación por correo: el estudiante crea un proceso nuevo) | 1 día hábil | Soporte |
| N2 | Errores, acceso del personal, reportes que no se generan (DLQ) | 4 horas hábiles | Responsable técnico |
| N3 | Caída, sospecha de incidente de datos | 1 hora; según el runbook (§10) | Responsable técnico y de datos |

## 6. Métricas del piloto

| Métrica | Fuente en el producto | Cómo se calcula |
| --- | --- | --- |
| Activación | `Enrollment` / invitaciones emitidas | Estudiantes vinculados / enlaces entregados |
| Finalización | Agregado del panel («Completó el cuestionario») | Solo estudiantes que autorizan; k ≥ 10 |
| Comprensión | Validación con usuarios (ACA-03) | **Pendiente**: requiere sesiones reales |
| Conversión | Registro comercial fuera del producto | Pilotos → contratos |
| Incidencias | `AuditEvent`, DLQ, alertas | Conteo mensual por severidad |

## 7. Baja

Al terminar el contrato:

```bash
manage dar_baja_institucion <slug>            # en seco
manage dar_baja_institucion <slug> --aplicar  # suprime estudiantes invitados, cursos, invitaciones y personal
```

Si el contrato lo indica, se usa `--conservar-estudiantes` para desvincular sin borrar.
