# Inventario del paquete de antecedentes

Corte: 03/12/2026. Cubre 79 activos de diseño E2. No incluye los documentos de índice (`README.md`, `PROCEDENCIA_E2.md`, este archivo) ni el verificador.

El detalle por archivo está en [INVENTARIO.csv](INVENTARIO.csv). Cada fila registra ruta, tamaño, SHA-256, ruta de origen en `ba-hc/orienta-grupo9` (commit `a92f1fd…`), estado, categoría, permiso y una nota cuando el archivo no coincide byte a byte con el origen.

## Resumen

| Dimensión | Valor | Archivos |
| --- | --- | ---: |
| Estado | Ya versionados antes de ACA-01 | 4 |
| Estado | Recuperados en ACA-01 | 75 |
| Categoría | Documentos | 5 |
| Categoría | Matriz de decisión | 2 |
| Categoría | Modelos y diagramas | 18 |
| Categoría | Mockups y capturas | 25 |
| Categoría | PoC | 18 |
| Categoría | Evidencia | 10 |
| Categoría | Decisiones | 1 |
| Permiso | `equipo` | 29 |
| Permiso | `marca` | 35 |
| Permiso | `sintetico` | 15 |

Tamaño total: 5.340.691 bytes (5,3 MB). Setenta y seis archivos coinciden byte a byte con el origen; tres Markdown se editaron solo para corregir enlaces locales.

## Cómo leer los permisos

- `equipo`: material elaborado por el equipo. No hay licencia de redistribución declarada; la decisión sigue en D2.
- `marca`: diagramas, mockups o capturas que pueden incluir la marca UdeC. El uso es académico y no implica patrocinio; el permiso sigue en D7.
- `sintetico`: fixtures y reportes de la PoC con datos ficticios. No son participantes ni un estudio de usuarios.

Las categorías no son un dictamen legal. La exposición y las decisiones pendientes están en [Exposición y licencias](../H1/Exposicion_y_Licencias.md).

## Reproducir la verificación

```bash
python3 herramientas/verificar_antecedentes.py
```

Comprueba existencia, tamaño y SHA-256 de cada fila, y los enlaces locales de los Markdown del paquete. No reejecuta la PoC, los contratos SQLite ni ninguna prueba de E3.
