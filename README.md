# Orienta · v1.0.0

Aplicación web para que estudiantes de enseñanza media exploren sus intereses, ordenen prioridades y comparen dos ofertas de educación superior con datos oficiales y verificables, **sin ranking ni recomendación automática**. Incluye un panel para establecimientos que muestra solo avance agregado y protegido.

Proyecto Informático, Grupo 9, DIICC, Universidad de Concepción. Repositorio independiente del antecedente [orienta-grupo9](https://github.com/ba-hc/orienta-grupo9) ([procedencia](PROCEDENCIA.md)). El repositorio no declara licencia: la visibilidad pública no concede permiso de reutilización.

## Estado

| Ámbito | Estado | Detalle |
| --- | --- | --- |
| Software | **Listo para producción con datos sintéticos** (release [`v1.0.0`](https://github.com/ba-hc/orienta-proyecto/releases/tag/v1.0.0), [notas](docs/release/notas_v1.0.0.md)) | CI en verde en `main`: PostgreSQL 17, SQLite, Docker y E2E del estudiante y del panel institucional en Chromium, Firefox y WebKit ([QA](docs/qa/QA_Gates_Report.md)) |
| Validación con usuarios | **Pendiente** por decisión del coordinador | Protocolo listo en [docs/E4/validacion.md](docs/E4/validacion.md) ([#15](https://github.com/ba-hc/orienta-proyecto/issues/15)) |
| Validación psicométrica chilena | Bloqueada | SCI-03 ([#4](https://github.com/ba-hc/orienta-proyecto/issues/4)) |
| Lanzamiento comercial y datos reales | **NO-GO** | [Gates G0–G5](docs/release/gates.md) y [checklist legal](docs/commercial/legal-checklist.md), sin aprobaciones profesionales |

Mientras los gates G3 y G4 sigan cerrados, **no se cargan datos personales reales**.

## Qué falta

El código de la v1.0.0 está terminado. Lo pendiente depende de personas, de asesoría o de una infraestructura que aún no existe, y está detallado en cada issue.

**Entrega académica E4/E5 (equipo)**

- Validación con usuarios ([#15](https://github.com/ba-hc/orienta-proyecto/issues/15)). El commit con resultados está en la rama `Diego`, sin integrar.
- Horas reales, actas, bitácora y reflexiones ([#16](https://github.com/ba-hc/orienta-proyecto/issues/16)).
- Aprobación cruzada del SRS y de los ADR ([#14](https://github.com/ba-hc/orienta-proyecto/issues/14)) y revisión de cada capítulo del informe por su autor ([#17](https://github.com/ba-hc/orienta-proyecto/issues/17)).
- Ensayo de la defensa con acta ([#18](https://github.com/ba-hc/orienta-proyecto/issues/18)).
- Instalación desde cero y uso del runbook por un segundo integrante ([#9](https://github.com/ba-hc/orienta-proyecto/issues/9), [#11](https://github.com/ba-hc/orienta-proyecto/issues/11)) y revisor registrado de SCI-04 ([#28](https://github.com/ba-hc/orienta-proyecto/issues/28)).
- Confirmar las definiciones G0–G5 y registrar la decisión G1 ([#21](https://github.com/ba-hc/orienta-proyecto/issues/21)).

**Para vender ([#19](https://github.com/ba-hc/orienta-proyecto/issues/19), [#20](https://github.com/ba-hc/orienta-proyecto/issues/20))**

- Acuerdo de titularidad entre los cinco integrantes y vehículo legal para facturar.
- Consulta a O*NET sobre si el cálculo del perfil y las sugerencias requieren la Developer License: borrador preparado en [`docs/commercial/consulta-onet-licencia.md`](docs/commercial/consulta-onet-licencia.md), aún sin enviar.
- Revisión legal del aviso de privacidad, los términos, la DPIA, el contrato y el anexo de tratamiento.
- Hosting con TLS en la región decidida, pentest y segundo operador.
- Validación de la oferta y del precio con establecimientos reales.
- Validación psicométrica en Chile ([#4](https://github.com/ba-hc/orienta-proyecto/issues/4)).

**Técnico, con la infraestructura contratada ([#12](https://github.com/ba-hc/orienta-proyecto/issues/12))**

- Repetir la carga de 200 sesiones, con el cliente en otra máquina.
- Medir el SLO de 99,5 % mensual en una ventana real.
- Revisión manual con lector de pantalla.

**Datos ([#5](https://github.com/ba-hc/orienta-proyecto/issues/5), [#6](https://github.com/ba-hc/orienta-proyecto/issues/6))**

- Duración de carrera: hay 89 de 91 ofertas. Faltan Traducción/Interpretación (13058) e Ingeniería Civil Primer Año Común (13068), sin duración nominal única en la ficha.
- Puntajes RIASEC de O*NET por ocupación y mapping del catálogo nacional.
- Cotejo humano del extracto de aranceles contra el decreto en PDF.

## Qué hace

- **Estudiante:**
  - Crea una cuenta con alias y tramo de edad, sin nombre, RUT, correo ni fecha de nacimiento.
  - Responde el cuestionario O*NET® Interest Profiler (Mini-IP) en español, sin modificaciones (30 ítems, perfil RIASEC 0–20, atribución CC BY-ND 4.0).
  - Ve ocupaciones afines, solo con correspondencias aprobadas por doble revisión.
  - Define prioridades y explora el catálogo UdeC 2027 (91 ofertas, 3 campus, arancel 2026 oficial).
  - Guarda ofertas, compara dos y descarga su informe PDF y sus datos. Puede eliminar su cuenta.
- **Establecimiento:**
  - Cursos, invitaciones de un solo uso y cupos.
  - Avance agregado de quienes autorizan compartirlo, solo con k ≥ 10.
  - Exportación CSV.
  - Personal con segundo factor.
- **Operación:**
  - Cola durable y `/health/ready/`.
  - Métricas Prometheus y alertas.
  - Respaldos cifrados con restauración que reaplica las supresiones.
  - [Runbook](docs/operations/runbook.md).

## Despliegue con Docker y PostgreSQL

`DJANGO_ENV` selecciona el entorno (`dev`, `ci`, `staging`, `prod`). En `staging` y `prod` el proceso **no arranca** sin `DJANGO_SECRET_KEY`, `ORIENTA_PAYLOAD_KEY`, `DJANGO_ALLOWED_HOSTS` y una `DATABASE_URL` de PostgreSQL ([ADR-001](docs/adr/ADR-001-postgresql-y-entornos.md)).

```bash
cp .env.example .env                     # completar los secretos según los comentarios
docker compose up --build -d db
docker compose run --rm web release      # migraciones + catálogo (idempotente)
docker compose up -d web worker          # http://localhost:8000/acceso/
docker compose run --rm web manage crear_institucion demo "Colegio Demo" --cupos 50 --url-base http://localhost:8000
```

La imagen corre sin privilegios, sirve los estáticos con WhiteNoise y expone `/health/` y `/health/ready/`. En producción va detrás de un proxy TLS (`DJANGO_SECRET_KEY` de 50 caracteres o más, `DJANGO_SECURE_SSL_REDIRECT=true`, `DJANGO_BEHIND_TLS_PROXY=true`). Respaldos, alertas, rotación de secretos y baja de establecimientos: [runbook](docs/operations/runbook.md).

## Desarrollo local

Requiere Python 3.13 o 3.14.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-lock.txt
.venv/bin/python herramientas/inicializar.py          # claves locales fuera de Git
.venv/bin/python manage.py migrate --noinput
.venv/bin/python herramientas/importar_catalogo.py data/catalogo_udec_2027.json --aplicar
.venv/bin/python herramientas/enriquecer_catalogo.py --aplicar
.venv/bin/gunicorn orienta.wsgi:application --bind 127.0.0.1:19039 --workers 1 --threads 8
```

Abrir http://127.0.0.1:19039/acceso/. En `dev` se usa SQLite salvo que definas `DATABASE_URL`, y los trabajos de la cola se procesan en la misma petición. Usa solo datos de prueba.

## Verificación

```bash
.venv/bin/ruff check orienta tests herramientas manage.py && .venv/bin/ruff format --check orienta tests herramientas manage.py
.venv/bin/python manage.py check && .venv/bin/python manage.py makemigrations --check --dry-run
.venv/bin/coverage run --branch --source=orienta manage.py test tests --noinput && .venv/bin/coverage report
DJANGO_ENV=ci DATABASE_URL=postgres://… .venv/bin/python manage.py test tests --noinput   # misma suite en PostgreSQL
.venv/bin/python herramientas/e2e_navegadores.py --navegadores chromium,firefox,webkit
.venv/bin/python herramientas/e2e_institucional.py --navegadores chromium,firefox,webkit
.venv/bin/python herramientas/medir_carga.py --postgres postgres://usuario:clave@host/postgres --usuarios 50
ORIENTA_SIMULACRO_ADMIN_URL=postgres://… .venv/bin/python herramientas/simulacro_restauracion_pg.py
```

La [CI](https://github.com/ba-hc/orienta-proyecto/actions) ejecuta cuatro jobs:

- `verificar` (obligatorio en `main`): análisis, suite y cobertura sobre PostgreSQL 17, rollback de esquema, importación y `check --deploy`.
- `sqlite`.
- `docker`: build, release, cola, respaldo, restauración y alertas.
- `e2e`: recorrido del estudiante en tres motores a 360 y 1440 px, recorrido del panel institucional en tres motores, y axe.

La matriz de los 21 RNF con SHA, fecha y entorno está en [docs/qa/traceability.csv](docs/qa/traceability.csv).

## Documentación

| Tema | Documento |
| --- | --- |
| Informe final E4 | [Markdown](docs/E4/Informe_Final.md) · [DOCX](docs/E4/Informe_Final.docx) · [PDF](docs/E4/Informe_Final.pdf) |
| Requisitos | [SRS v3.0](docs/E4/SRS_v3_Final.md) · [SRS E3](docs/E3/SRS_IEEE830_E3.md) |
| Decisiones | [ADR-001..004](docs/adr/) · [diagramas E4](docs/modelos/) |
| Calidad | [QA_Gates_Report](docs/qa/QA_Gates_Report.md) · [evidencia](evidencia/) |
| Privacidad y seguridad | [DPIA](docs/privacy/DPIA_Inventario_Bases_Juridicas.md) · [ASVS 5.0](docs/security/ASVS_5_L2.md) · [matriz de roles](docs/product/Matriz_Roles.md) |
| Operación | [Runbook](docs/operations/runbook.md) |
| Comercial y legal | [Checklist legal](docs/commercial/legal-checklist.md) · [oferta](docs/commercial/offer.md) · [costos](docs/commercial/modelo_costos.md) · [onboarding](docs/commercial/onboarding_y_soporte.md) |
| Release | [Notas v1.0.0](docs/release/notas_v1.0.0.md) · [Gates G0–G5](docs/release/gates.md) · [SBOM](docs/release/sbom-runtime.cdx.json) · [CHANGELOG](CHANGELOG.md) |
| Defensa E5 | [docs/E5](docs/E5/README.md) · [cambios desde las láminas](docs/E5/Actualizacion_v1.md) |
| Instrumento | [instrument.md](docs/science/instrument.md) · [manual técnico](docs/science/technical-manual.md) · [protocolo SCI-03](docs/science/protocol.md) |
| Ocupaciones (DATA-02) | [DATA-02-implementation.md](docs/DATA-02-implementation.md) |

## Antecedentes académicos

- E1 (SRS y problema) y E2 (diseño, mockups y PoC) se conservan como historia en [docs/antecedentes](docs/antecedentes/README.md) y [docs/fuentes](docs/fuentes/).
- El paquete E3 (corte `e04eb2d`) está en [entrega/](entrega/) y [docs/E3](docs/E3/).
- La regularización H1 está en [docs/H1](docs/H1/README.md).
- La guía de trabajo con asistencia de IA está en [docs/AGENT_SETUP.md](docs/AGENT_SETUP.md).

Las evidencias de E3 (SQLite) no se reutilizan como evidencia de E4.

## Lo que este repositorio no afirma

- Que exista validación con usuarios, validación psicométrica en Chile, aprobación docente o aprobación legal.
- Que el perfil de intereses sea un diagnóstico.
- Que la carga de 200 sesiones cumpla el objetivo comercial: no lo cumple en la medición local.
- Que el precio de referencia esté validado.

No se generaron respuestas, firmas, horas ni sesiones ficticias.
