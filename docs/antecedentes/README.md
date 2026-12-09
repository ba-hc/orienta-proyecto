# Antecedentes E1/E2

Paquete documental del diseño previo. No es el producto actual, no acredita validación con personas y no sustituye la evidencia de E3/E4.

## Contenido

- [Cobertura de la rúbrica R2](Cobertura_Rubrica_R2.md) y [revisión del 27/10/2026](Revision_Rubrica_R2_2026-10-27.md).
- [Dossier de diseño E2](Dossier_E2_Completo.md), [guion del equipo](Guion_E2_Equipo.md) y [50 preguntas de defensa](Preguntas_Defensa_E2.md).
- [Matriz de decisión](Matriz_Decision_E2.csv) y [libro con fórmulas](Matriz_Decision_E2.xlsx).
- [Modelos y diagramas](modelos/), [mockups navegables](mockups/index.html) y [capturas](mockups/capturas/).
- [PoC sintética](poc/) y [evidencia histórica](evidencia/).
- [Inventario con hashes y permisos](INVENTARIO.md) y [procedencia de la recuperación](PROCEDENCIA_E2.md).

## Recuperación ACA-01

El 3/12/2026 se recuperó el material de diseño del repositorio privado `ba-hc/orienta-grupo9`, commit `a92f1fd3cfea061543cf14557320120793b32eb1` (27/10/2026). Se copiaron diagramas, modelos, mockups, la PoC y su evidencia. No se copiaron las diapositivas de entrega ni los duplicados PDF/DOCX: su contenido sustantivo está en los Markdown y su redistribución ampliaría la exposición de marca y metadatos sin aportar evidencia nueva.

Se conservaron los cuatro documentos que ya estaban versionados. En los tres Markdown se corrigieron enlaces locales; el texto histórico no se reescribió. Los 76 archivos restantes coinciden byte a byte con el origen. El detalle está en [PROCEDENCIA_E2.md](PROCEDENCIA_E2.md).

## Permisos

El repositorio sigue sin licencia declarada. Las categorías del inventario significan:

| Categoría | Alcance | Estado |
| --- | --- | --- |
| `equipo` | Documentos, código, matrices y decisiones elaboradas por el equipo | Sin licencia de redistribución verificada; decisión del propietario (D2) |
| `marca` | Diagramas, mockups, capturas e imágenes que pueden incluir la marca UdeC | Uso académico; permiso de marca no verificado (D7) |
| `sintetico` | Fixtures y reportes de la PoC con datos ficticios | Sin datos personales de participantes; no son un estudio |

La recuperación no concede permiso de reutilización. Las decisiones D1, D2 y D7 de [exposición y licencias](../H1/Exposicion_y_Licencias.md) siguen abiertas.

## Verificación

```bash
python3 herramientas/verificar_antecedentes.py
```

El verificador comprueba los hashes del inventario y los enlaces locales de este directorio. No vuelve a ejecutar la PoC ni los contratos SQLite de E2.
