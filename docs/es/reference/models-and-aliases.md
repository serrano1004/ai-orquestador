# Referencia: modelos y alias

Fuente: `infrastructure/litellm/config.yaml`. Estados con fecha; los límites de los proveedores cambian y no los controla este proyecto.

## Alias definidos

| Alias | Modelo | Clave necesaria | Estado (2026-11-24 salvo indicación) |
|---|---|---|---|
| `nvidia-ultra` | NVIDIA `nemotron-3-ultra-550b-a55b` | `NVIDIA_API_KEY` | Chat 0,7 a 1,8 s. Llamadas a herramientas: OK. **Contexto de 1M no verificado** |
| `nvidia-vl` | NVIDIA `nemotron-3.5-super-vl-120b-a12b` | `NVIDIA_API_KEY` | Chat y herramientas: OK. **Imágenes no probadas** |
| `nvidia-nemotron` | NVIDIA `nemotron-3.5-lightning-30b-a3b` | `NVIDIA_API_KEY` | Chat 0,35 s. Herramientas: OK |
| `groq-gpt-oss` | Groq `openai/gpt-oss-120b` | `GROQ_API_KEY` | OK. Plan gratuito: 8000 TPM, no apto como modelo principal de Kilo |
| `cf-gpt-oss` | Cloudflare `@cf/openai/gpt-oss-120b` | `CLOUDFLARE_API_KEY` y `CLOUDFLARE_ACCOUNT_ID` | Respuestas simples: OK. **Falla en bucles de agente** (400 del adaptador) |
| `openrouter-ultra`, `openrouter-vl` | OpenRouter, Nemotron Ultra y VL `:free` | `OPENROUTER_API_KEY` | Chat y herramientas: OK (2026-12-22). Último respaldo; 50 peticiones al día sin créditos comprados |
| `deepseek` | DeepSeek `deepseek-flash` (**de pago**) | `DEEPSEEK_API_KEY` | **No probado** (sin clave). A mano, o último respaldo con `RESPALDO_DE_PAGO` |
| `local` | `qwen3.5:4b` en Ollama | Sin clave; `OLLAMA_API_BASE` | Último recurso, lento: en CPU lee 15.500 tokens en unos 3 min y escribe 3,7 tokens/s. Usa herramientas. No probado completando un trabajo entero; `qwen3.5:9b` da mejor código pero es unas 1,5 veces más lento. |
| `anthropic`, `openai`, `gemini` | Claude Sonnet 5.6, GPT-6.1 Terra, Gemini 3.8 Flash (**de pago**) | `<PROVEEDOR>_API_KEY` | **No probados** (sin clave). El camino de respaldo se probó con un modelo gratuito en su lugar (2026-12-22) |

## Grupos

El gateway quita al arrancar los modelos sin clave; si falta el primario, el grupo pasa al siguiente. Los de pago activados van al final.

| Grupo | Primario | Respaldo | Lo usan |
|---|---|---|---|
| `smart` | pasa a `code` o a `review` según la tarea | el del grupo elegido | developer, tester |
| `code` | `nvidia-vl` | `nvidia-nemotron`, `openrouter-vl` | código |
| `review` | `nvidia-ultra` | `nvidia-vl`, `openrouter-ultra` | coordinator, architect, reviewer |
| `design` | `nvidia-ultra` | `nvidia-vl`, `openrouter-ultra` | designer |
| `fast` | `groq-gpt-oss` | `cf-gpt-oss`, `nvidia-nemotron` | modelo auxiliar de Kilo (títulos, resúmenes) |
| `auto` | `nvidia-ultra` | `nvidia-nemotron`, `cf-gpt-oss`, `openrouter-ultra` | uso general |

## Resultados de la batería de pruebas (2026-11-24)

Nueve pruebas: código, llamada a herramienta, JSON, razonamiento, español con restricciones, localizar un bug, bucle de agente de tres herramientas, muchas reglas a la vez y refactor. Una sola ejecución por modelo, así que **pequeñas diferencias no son concluyentes**.

| Modelo | Aciertos | Tiempo total |
|---|---|---|
| `nvidia-ultra` | 9 de 9 | 139 s |
| `nvidia-nemotron` | 9 de 9 | 48 s |
| `copilot-sonnet` (retirado) | 8 de 9 | 18 s |
| `groq-gpt-oss` | 8 de 9 | 10 s |
| `nvidia-vl` | 8 de 9 | 142 s |
| `cf-gpt-oss` | 7 de 9 | 46 s |

Probados contra NVIDIA directamente (2026-12-09): `nemotron-3.5-bolt-e4b` 8 de 9 en 15 s; `nemotron-3-nano-omni-30b` 8 de 9 en 69 s; `mistral-large-4-1t` 7 de 9 y 730 s (se bloquea).

## Excluidos

| Modelo | Motivo | Estado |
|---|---|---|
| `gemini-flash` | Error 402: sin crédito prepago | Retirado el 2026-11-24 |
| `kimi-k3.1-pro` (NVIDIA) | Sin respuesta en más de 150 s con la clave usada | Motivo **no verificado** |
| `glm-5.3-flash` (NVIDIA) | Sin respuesta | Motivo **no verificado** |
| `minimax-m3.1-flash` (NVIDIA) | De 33 a 40 s por petición | Medido |
| Qwen2.5-coder 3B (Ollama) | Devuelve las llamadas a herramientas como texto | Medido |
