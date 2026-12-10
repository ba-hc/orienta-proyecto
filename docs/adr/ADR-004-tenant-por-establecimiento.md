# ADR-004 · Tenant por establecimiento con agregados k ≥ 10

- **Estado:** aceptada
- **Fecha:** 2026-12-10
- **Issue:** PROD-02 (#8) · BIZ-02 (#20)

## Contexto

La oferta B2B (BIZ-02) vende a establecimientos: orientación necesita saber si su curso avanza, pero el estudiante, potencialmente menor de edad, no debe quedar expuesto ante su colegio. ENG-01 descartó una base por cliente por costo. Faltaban organizaciones, roles, invitaciones, cupos y reportes que no filtraran datos individuales.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Base o esquema por establecimiento | Aislamiento físico | Migraciones y respaldos ×N; caro para pilotos de 2–3 colegios |
| **B. Tenant lógico (`Organization`) con filtros obligatorios y 404 entre tenants** | Una base; pruebas negativas por vista; baja con un comando | Depende de que cada consulta filtre bien: se cubre con pruebas |
| C. La institución ve el avance individual por alias | Útil para seguimiento | Expone a menores ante su colegio; contradice la DPIA y PRODUCT.md |

## Decisión

Se adopta **B**, con estas reglas:

- **Roles:** `admin` y `orientador` por establecimiento (`Membership`), ambos con MFA obligatorio.
- **Invitaciones:** de un solo uso, con caducidad. Solo se guarda su hash.
- **Cupos:** se descuentan dentro de la transacción que consume la invitación.
- **Avance compartido:** el estudiante decide si comparte su avance (por defecto no) y puede cambiarlo.
- **Reportes:** muestran solo etapas completadas en agregados de autorizados, con k = 10 y supresión complementaria. No hay listas de alias, respuestas, perfiles ni ranking.
- **Exportación:** pasa por la cola durable (ADR-002) y se descarga con un enlace firmado de 15 minutos ligado al tenant.

## Consecuencias

- La matriz de roles está en [`docs/product/Matriz_Roles.md`](../product/Matriz_Roles.md) y cada «No» tiene una prueba.
- Con cursos de menos de 10 estudiantes que autoricen, el panel no muestra avance. Es intencional y se explica en pantalla.
- **Pendiente humano:** el contrato con cada establecimiento y su anexo de tratamiento de datos (BIZ-01) deben reflejar estas reglas antes de cualquier piloto real.
