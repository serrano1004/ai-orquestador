# Referencia: parámetros de respaldo y traspaso

## `router_settings` (en `litellm/config.yaml`)

| Parámetro | Valor | Efecto |
|---|---|---|
| `num_retries` | 1 | Un reintento por error |
| `AuthenticationErrorRetries` | 0 | No reintenta; pasa al respaldo |
| `BadRequestErrorRetries` | 0 | Ídem |
| `NotFoundErrorRetries` | 0 | Ídem |
| `RateLimitErrorRetries` | 1 | |
| `TimeoutErrorRetries` | 1 | |
| `allowed_fails` | 2 | Fallos seguidos antes del cooldown |
| `cooldown_time` | 120 | Segundos fuera tras superar `allowed_fails` |

Las cadenas de respaldo están en `router_settings.fallbacks`.

## Variables del traspaso de contexto

Definidas en `docker-compose.yml`, implementadas en `infrastructure/litellm/handoff_hook.py`.

| Variable | Valor por defecto | Significado |
|---|---|---|
| `HANDOFF_ENABLED` | `true` | Activa el resumen |
| `HANDOFF_PRIMARY_MODELS` | Nemotron Ultra y VL (NVIDIA y OpenRouter) y los de pago (fijado en `docker-compose.yml`) | Modelos de contexto grande que no se resumen |
| `HANDOFF_SUMMARY_MODEL` | `nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b` | Quién escribe el resumen |
| `HANDOFF_THRESHOLD_CHARS` | `2000000` | Tamaño del historial a partir del cual se resume |
| `HANDOFF_KEEP_LAST` | `6` | Mensajes recientes que se conservan literales |

Marca en el registro: `HANDOFF model=... chars X -> Y`.

## Estado de verificación

| Afirmación | Estado |
|---|---|
| Un grupo con clave inválida pasó al respaldo (`x-litellm-attempted-fallbacks: 1`) | Verificado en un contenedor aislado (2026-11-24) |
| Cada cadena de producción con su primario roto | **No probado una a una** |
| El resumen con `nvidia-nemotron` en una sesión larga | **No probado** (antes usaba Gemini, ya retirado) |
| Umbral de compactación automática de Kilo (`compaction.auto`) | **Desconocido**: no está documentado |
