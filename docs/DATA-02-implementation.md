# DATA-02 integrado en Orienta

## Alcance de los cambios

- Snapshot O*NET versionado con URL oficial, versión, licencia, fecha, SHA-256 del archivo fuente y SHA-256 del JSON normalizado.
- Catálogo de familias y ocupaciones; una ocupación puede pertenecer a varias familias.
- Correspondencias M:N entre carrera y ocupación, con enlaces opcionales a ofertas concretas.
- Justificación, referencia documental y nivel de confianza en cada correspondencia.
- Revisión en dos etapas por usuarios `is_staff` distintos del autor. Una sola revisión no publica; cualquier rechazo impide la aprobación.
- Catálogo navegable, detalle de ocupación, cola de revisión y cobertura regional.
- Pearson implementado como utilidad aislada para perfiles RIASEC completos. No se conecta al cuestionario existente.
- Vista `/ocupaciones/sugerencias/`: el usuario ingresa explícitamente un perfil RIASEC de seis valores (de un instrumento externo) y recibe ocupaciones afines con correlación de Pearson, familia, versión O*NET, evidencia, justificación, doble revisión y ofertas asociadas. Si el perfil es plano, incompleto o no numérico, o no hay mappings aprobados de confianza alta con perfil completo, no se muestra ranking: se explica el motivo y se ofrece la navegación manual.
- Empates: los puntajes idénticos se marcan como empate (`tied`, `has_ties`) y el orden entre ellos es determinista por código de ocupación, sin implicar preferencia.
- Diversidad: se prioriza una opción por familia ocupacional; las repetidas de familia solo completan los cupos restantes.
- Catálogo de ocupaciones paginado (50 por página) para que el catálogo completo sea accesible, con filtros por texto y familia.

## Compatibilidad con el cuestionario actual

`ORIENTA-EXPLORA-1` contiene seis dimensiones propias (`Investigar`, `Construir`, `Crear`, `Acompañar`, `Organizar` y `Participar`) y el README del proyecto indica que la ficha actual es original y no psicométrica. Por tanto, **no se interpreta como RIASEC** y no se usa para calcular correlaciones ni sugerencias automáticas.

La función `orienta.riasec.pearson_affinity` solo admite un perfil RIASEC explícito de seis dimensiones. Rechaza dimensiones faltantes, valores no numéricos/no finitos y perfiles planos. `build_suggestions` exige mapping aprobado, versión O*NET vigente, perfil ocupacional completo y confianza alta. Los mappings de confianza media/baja siguen disponibles para navegación manual, pero no se fuerzan a un ranking.

## Separación entre perfil psicométrico y prioridades académicas

La vista de sugerencias solo recibe el perfil RIASEC ingresado en el formulario. No lee `InterestResponse` (ficha ORIENTA-EXPLORA-1) ni `Priority` (duración, arancel, empleabilidad); un test lo verifica sobre el código de la vista. Las prioridades académicas siguen operando únicamente en el comparador de ofertas. Ningún modelo ni regla de DATA-02 usa género ni nivel de ingresos.

## Archivos integrados

- `orienta/models.py`: modelos DATA-02 y región opcional en `Campus`.
- `orienta/migrations/0003_data02_occupation_mapping.py`: migración nueva, sin modificar migraciones previas.
- `orienta/occupation_import.py`: validación e importación offline de snapshot y propuestas.
- `orienta/occupations.py`: doble revisión, cobertura regional y sugerencias.
- `orienta/riasec.py`: Pearson puro, sin dependencia de Django.
- `orienta/management/commands/import_onet_snapshot.py`: importador de versión O*NET.
- `orienta/management/commands/import_career_occupation_mappings.py`: importador de mappings.
- `orienta/views.py`, `orienta/urls.py`: catálogo, detalle, revisión staff y cobertura.
- `templates/orienta/occupation_*.html`, `mapping_review_queue.html`, `regional_coverage.html`.
- `tests/test_data02.py`: fixtures sintéticas para reglas de importación, doble revisión, cobertura regional, sugerencias (diversidad, empates, determinismo, trazabilidad, perfil plano/incompleto), vista de sugerencias, paginación, comandos de importación y validación de entradas inválidas.
- `templates/orienta/occupation_suggestions.html`: vista de sugerencias.

## Importar O*NET

Primero se debe descargar manualmente una versión de O*NET cuya licencia y condiciones de uso sean compatibles con el proyecto. Conservar el archivo original sin modificar y preparar un JSON normalizado. No se incluyen datos reales ni correspondencias inventadas.

Estructura mínima:

```json
{
  "schema": 1,
  "release": {
    "provider": "O*NET",
    "version": "VERSION_REAL",
    "source_url": "https://www.onetcenter.org/ARCHIVO_OFICIAL",
    "license_name": "LICENCIA_REAL",
    "license_url": "https://URL_REAL_DE_LA_LICENCIA",
    "retrieved_on": "AAAA-MM-DD",
    "sha256": "SHA256_DEL_ARCHIVO_ORIGINAL"
  },
  "families": [
    {"code": "CODIGO_FAMILIA", "title": "Nombre oficial"}
  ],
  "occupations": [
    {"code": "CODIGO_OCUPACION", "title": "Nombre oficial", "description": ""}
  ],
  "memberships": [
    {"occupation_code": "CODIGO_OCUPACION", "family_code": "CODIGO_FAMILIA"}
  ],
  "profiles": []
}
```

Cada fila de `profiles` debe contener `occupation_code`, `dimension` (R/I/A/S/E/C), `value`, `source_url` y `source_reference`, con puntuaciones realmente obtenidas de una fuente permitida. No inventar perfiles. El hash del JSON normalizado se guarda por separado del hash del archivo original para detectar cambios entre importaciones. La activación de versión es explícita:

```bash
python manage.py import_onet_snapshot data/onet_normalizado.json --source-file data/onet_original.zip
python manage.py import_onet_snapshot data/onet_normalizado.json --source-file data/onet_original.zip --activate
```

La primera orden importa sin activar. La segunda activa esa versión y desactiva la anterior. El JSON normalizado debe haber sido elaborado desde el archivo original y su transformación debe quedar documentada; el hash por sí solo no demuestra que el proceso de normalización sea correcto.

## Importar propuestas de correspondencia

Preparar un JSON revisado por el equipo:

```json
{
  "schema": 1,
  "mappings": [
    {
      "career": "NOMBRE_EXACTO_DE_Career",
      "occupation_code": "CODIGO_ONET",
      "rationale": "Justificación específica basada en el plan de estudios y tareas ocupacionales.",
      "evidence_url": "https://FUENTE_INSTITUCIONAL",
      "evidence_title": "Título de la fuente",
      "evidence_reference": "Página, sección o tabla",
      "confidence": "high",
      "offer_codes": [{"code": "CODIGO_OFERTA", "cycle": 2027}]
    }
  ]
}
```

`confidence` admite `high`, `medium` y `low`. Todas las propuestas quedan `pending`; no se aprueban durante la importación. Se puede registrar el alias del responsable:

```bash
python manage.py import_career_occupation_mappings data/mappings_curados.json --created-by ALIAS
```

Un usuario administrador debe tener `is_staff=True` para acceder a `/ocupaciones/revisiones/`. El creador no puede revisar su propia propuesta. Se requieren dos cuentas revisoras diferentes. El catálogo público autenticado solo muestra mappings aprobados.

## Cobertura regional

El campo `Campus.region` se deja vacío por defecto. Completarlo solo después de verificar la región de cada campus. La tabla agrupa los campus no verificados como `Sin región`; no se asignan regiones por suposición. Una oferta se cuenta como cubierta solo cuando tiene un `MappingOffer` asociado a un mapping aprobado.

## Migración y verificación local

Desde la raíz del proyecto, con el entorno del README instalado:

```bash
python manage.py migrate --noinput
python manage.py check
python manage.py test tests --noinput
ruff check orienta tests herramientas manage.py
ruff format --check orienta tests herramientas manage.py
```

La migración `0003` ya está incluida. Revisar sus operaciones antes de aplicarla en una base de datos con información importante. Realizar respaldo de la base local antes de migrar.

## Pendientes para cerrar el issue

Estos puntos requieren datos o trabajo humano real y no se resuelven con código:

1. Descargar y registrar una versión O*NET real, revisar su licencia y conservar el archivo original.
2. Normalizar e importar el catálogo completo, comprobando cantidades y códigos contra la fuente.
3. Curar las relaciones carrera–ocupación con evidencia específica y doble revisión independiente de dos personas distintas del autor.
4. Asociar ofertas UdeC concretas y completar `Campus.region` con fuente verificable; mientras tanto el informe regional agrupa todo como "Sin región".
5. Importar perfiles ocupacionales solo si la fuente/licencia entrega dimensiones comparables; no inferirlos desde los nombres de ocupación.
6. Acordar con SCI-01/02 un instrumento RIASEC válido. La vista de sugerencias acepta un perfil ingresado a mano, pero Orienta aún no tiene instrumento propio ni se conecta ORIENTA-EXPLORA-1 a RIASEC.
7. Abrir el PR y registrar su SHA, la revisión independiente, las horas-hombre reales y las limitaciones. No se registró ninguna en este repositorio.
8. Ejecutar las pruebas y la revisión de seguridad en GitHub Actions. Esta copia local no publica cambios.

Este código prepara la infraestructura técnica, pero no constituye por sí solo una validación académica de los mappings ni evidencia de revisión humana real.
