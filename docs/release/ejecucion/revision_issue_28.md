# Revisión de #28 (SCI-04) · 10-12-2026

## SHA del instrumento

| Archivo | Valor encontrado |
| --- | --- |
| `data/instrumento_mini_ip_es_v1.json` (hash real, LF) | `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` |
| `orienta/riasec.py` (`EXPECTED_SHA256`) | `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` |
| `docs/science/instrument.md` | `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` |
| `docs/science/technical-manual.md` | `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` |

El hash del archivo versionado coincide con el valor que verifican el código y los documentos. El único valor vigente es `a7c1f6a7…`; `5d97758…` aparece solo en `instrument.md` como explicación histórica del mismo contenido con finales CRLF. **El SHA es único.**

## Evidencia E2E y auditoría

| Archivo | Commit registrado | Fecha registrada | Estado frente a `a883e19` |
| --- | --- | --- | --- |
| `evidencia/auditoria_web.json` | `51a1201` | `2026-12-10T19:14:24Z` | Anterior: `51a1201` es ancestro de `a883e19` |
| `evidencia/e2e.json` | No registra | No registra | No acredita un SHA posterior; el formato actual sí escribe `commit` y `fecha` |

La evidencia E2E/auditoría **no es posterior a `a883e19`**. No se presenta como nueva ni se fecha a mano.

## Regeneración sobre `main` (ejecutada 10-12-2026)

Se levantó el servidor de prueba (`gunicorn` en `127.0.0.1:19039`, entorno `dev`, SQLite) y se re-ejecutaron ambos sobre el `main` de la release (merge `93a478f`):

```bash
.venv/bin/python herramientas/e2e_navegadores.py --navegadores chromium,firefox,webkit
.venv/bin/python herramientas/auditar_web.py
```

| Artefacto | Commit | Fecha (UTC) | Resultado |
| --- | --- | --- | --- |
| `evidencia/e2e.json` | `93a478f` | 2026-12-10T22:11Z | 6/6 PASS: Chromium 159, Firefox 159, WebKit 27.2 × 1440/360 px; 0 errores de página, 0 desbordes |
| `evidencia/auditoria_web.json` | `93a478f` | 2026-12-10T22:14Z | 18 pantallas, 0 violaciones axe 4.14.1 (Chromium 159) |

Los dos archivos quedan versionados con SHA y fecha. La evidencia es ahora **posterior a `a883e19`** (corresponde a `93a478f`, el `main` de la release). `docs/E3/PROD01_Cierre.md` quedó actualizado con revisor, SHA y fecha.

## Pendiente humano

- Revisor independiente y fecha en `docs/E3/PROD01_Cierre.md` y en #3. (Registrado: Mauro, 10-12-2026.)
- Reemplazar los `<2>` de HH por horas reales. (Registradas 3 h en PROD01_Cierre.)
- Confirmar que la regeneración se hizo sobre el `main` que se va a entregar, no sobre un commit anterior. (Hecho: `93a478f`.)
