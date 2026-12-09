# Manual Técnico — Scoring O*NET® Interest Profiler™ (Mini-IP)

- **Instrumento:** O*NET® Interest Profiler™ Mini-IP en español (`ONET-MINI-IP-ES-V1`), 30 ítems, escala Likert `0..4` (`0`: *Me disgusta mucho*, `1`: *Me disgusta*, `2`: *No estoy seguro*, `3`: *Me gusta*, `4`: *Me gusta mucho*).
- **Atribución y licencia:** CC BY-ND 4.0 (O*NET Interest Profiler Short Form / Mini-IP; atribución requerida, sin modificaciones).
- **Integridad del artefacto:** `data/instrumento_mini_ip_es_v1.json` verificado mediante SHA-256 `a7c1f6a7a5a9f7560a45fd58fef1bca583fb24a9ec2214581bd5780ba1d44d7e` (normalizado a `LF`).
- **Versión de scoring:** `RIASEC-SUM-V1`.
- **Alcance de validación:** Este manual documenta las reglas deterministas del motor de puntuación, persistencia y compatibilidad retroactiva; **no** certifica por sí solo la validación psicométrica empírica en población chilena (ver `docs/science/protocol.md`).

## 1. Reglas de puntuación determinista

1. **Validación estricta de entrada:** Exige exactamente los 30 ítems (`1..30`) con valores enteros `int` (excluyendo `bool`) dentro del rango `0..4`. Cualquier ítem faltante o valor fuera de rango lanza `RiasecValidationError` sin generar perfil.
2. **Asignación por dimensión:** Los 30 ítems siguen el ciclo canónico `R, I, A, S, E, C` (`(item_id - 1) % 6` en orden `R -> I -> A -> S -> E -> C`), asignando 5 ítems por dimensión.
3. **Puntajes brutos:** Cada escala (`R`, `I`, `A`, `S`, `E`, `C`) corresponde a la suma simple de sus 5 ítems, con rango teórico `0..20`.
4. **Orden y empates explícitos:** Las dimensiones se ordenan de mayor a menor puntaje usando el orden canónico `R-I-A-S-E-C` para romper empates en el ordenamiento, pero los grupos empatados (`ties`) se registran de forma explícita y **nunca** se declara un ganador único artificial.

## 2. Persistencia cifrada, reanudación e idempotencia

- **Cifrado por respuesta:** Cada ítem se cifra con `AES-256-GCM` (`12` bytes de nonce + ciphertext/tag) usando AAD vinculada a `process_id:item:instrument_version`.
- **Reanudación parcial:** `save_riasec_progress` guarda avances parciales (`1..29` ítems) dentro de `transaction.atomic()` con bloqueo `select_for_update()` sobre `Process`, sin materializar `RiasecResult` hasta completar los 30 ítems.
- **Finalización idempotente:** `finalize_riasec_attempt` verifica los 30 ítems cifrados y persiste `RiasecResult` con restricción única de `idempotency_key` y cotas `0..20` en base de datos. Reenviar el mismo intento devuelve el registro existente sin duplicados.

## 3. Compatibilidad retroactiva con `ORIENTA-EXPLORA-1`

- Los procesos históricos de 12 ítems conservan `instrument_version="ORIENTA-EXPLORA-1"` y `scoring_version="LEGACY-12-V1"`.
- Las funciones `encrypt_response`, `decrypt_response` y `summarize` continúan operando para los procesos de 12 ítems sin conversión silenciosa ni sobrescritura.
