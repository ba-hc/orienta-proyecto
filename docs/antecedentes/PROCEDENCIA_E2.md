# Procedencia del paquete E2 recuperado

Registro de la recuperación ejecutada en ACA-01. No es un dictamen legal ni una licencia.

## 1. Origen

| Dato | Valor |
| --- | --- |
| Repositorio | `ba-hc/orienta-grupo9` (privado) |
| Rama | `main` |
| Commit | `a92f1fd3cfea061543cf14557320120793b32eb1` |
| Fecha del commit | 27/10/2026 10:59:48 -03:00 |
| Método | clon superficial con `--filter=blob:none --sparse`; copia de rutas seleccionadas |
| Fecha de la copia | 03/12/2026 |
| Autorización | issue ACA-01, asignada a Jorge; el repositorio de origen y el de destino pertenecen a `ba-hc` y la cuenta usada tiene permiso de escritura |

La autorización cubre la recuperación técnica. No se interpreta como permiso de redistribución ni como aprobación de la marca UdeC.

## 2. Alcance copiado

| Origen | Destino | Archivos |
| --- | --- | ---: |
| `entregas/E2/` sin `README.md`, sin los formatos DOCX/PDF y sin `Resumen_Que_Se_Hizo` | `docs/antecedentes/` | 56 |
| `integrantes/diego-gutierrez/Matriz_Decision_E2.csv` y `.xlsx` | `docs/antecedentes/` | 2 |
| `integrantes/benjamin-henriquez/03_Diagramas/C4_L1_Contexto.{dot,png,svg}` | `docs/antecedentes/modelos/` | 3 |
| `integrantes/benjamin-henriquez/04_PoC/` sin caché de Python | `docs/antecedentes/poc/` | 18 |

Total de activos inventariados: **79**. Los documentos de índice y el verificador se crearon en ACA-01 y no forman parte del conteo de activos recuperados. El inventario excluye `INVENTARIO.csv` porque se describe a sí mismo.

### Exclusiones deliberadas

- Diapositivas de entrega y exposición (`Orienta_E2_Grupo9.pptx/.pdf`, `Orienta_E2_Exposicion_10_min.pptx/.pdf`). Se conservan en el checkout privado.
- Duplicados DOCX/PDF de Cobertura, Dossier, Guion, Preguntas y Revisión. El contenido queda en sus Markdown.
- `Resumen_Que_Se_Hizo` y `README.md` del paquete original: no aportan evidencia adicional y el README apuntaba a rutas del repositorio de origen.

Las tres exclusiones evitan duplicar marca, metadatos de autoría y enlaces que no aplican a este repositorio. No se alteró el contenido histórico de los Markdown conservados.

## 3. Verificación de integridad

| Resultado | Cantidad |
| --- | ---: |
| Archivos inventariados | 79 |
| Coinciden byte a byte con el origen | 76 |
| Markdown editados para corregir enlaces | 3 |
| Archivos sin origen verificable | 0 |

Los tres Markdown editados son [Cobertura_Rubrica_R2](Cobertura_Rubrica_R2.md), [Dossier_E2_Completo](Dossier_E2_Completo.md) y [Revision_Rubrica_R2_2026-10-27](Revision_Rubrica_R2_2026-10-27.md). Los cambios se limitan a rutas locales; el texto de diseño no se reescribió. Sus hashes actuales están en [INVENTARIO.csv](INVENTARIO.csv).

## 4. Derechos y límites

- El repositorio `ba-hc/orienta-proyecto` es público y no declara licencia. La copia no cambia esa situación.
- La marca UdeC no tiene permiso de uso verificado; los diagramas y capturas se conservan con fines académicos y sin afirmar patrocinio.
- No se auditó el EXIF de las imágenes ni los metadatos del libro XLSX. La exclusión de PDF/DOCX reduce, pero no elimina, ese riesgo.
- La PoC y sus reportes son históricos: 15 contratos HTTP/criptográficos y 23 contratos SQLite. No se reejecutaron en ACA-01 y no demuestran PostgreSQL ni el MVP.
- No se copiaron datos personales, credenciales, bases de ejecución ni secretos. Los fixtures son sintéticos.
- Las decisiones D1, D2, D7 y D8 de [exposición y licencias](../H1/Exposicion_y_Licencias.md) se actualizan solo en lo relativo a la recuperación; las decisiones de visibilidad, licencia y marca siguen pendientes.
