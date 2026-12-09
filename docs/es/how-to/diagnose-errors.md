# Cómo diagnosticar errores

Busca tu síntoma y aplica la solución.

| Síntoma | Causa | Solución |
|---|---|---|
| `401` en `copilot-sonnet`, "Connect GitHub Copilot…" | La clave de Kilo no está ligada al usuario que hizo la conexión OAuth | Crea la clave con ese usuario y comprueba que la conexión aparece en "Your connections" del panel |
| `Request too large … TPM` en Groq | Plan gratuito: 8000 TPM. Kilo envía unos 17k tokens de base | Usa Groq solo en `fast`, con peticiones pequeñas |
| `model not found` tras editar el YAML | La base de datos manda | Ver [Cambiar el modelo](change-a-model.md) |
| El contenedor `litellm` sale `unhealthy` | El healthcheck usa python (la imagen no trae curl) | `docker compose logs litellm` |
| `run ended with an auto-rejected permission; pass --auto` | Un agente pidió un permiso en una ejecución sin supervisión | Añade `--auto` (con cuidado) o aprueba a mano |
| `kilo` no encontrado | El binario no está en el PATH | `npm install -g @kilocode/cli`. `kilo.sh` también busca `~/.npm-global/bin/kilo` |
| `LiteLLM Virtual Key expected … start with 'sk-'` | `KILO_LITELLM_KEY` mal puesta | Ejecuta `setup.sh` otra vez o revisa el `.env` |
| `400 Bad Request` de Cloudflare solo en bucles de agente | El adaptador de LiteLLM para Cloudflare no acepta el formato de los mensajes de herramientas. Medido el 2026-11-24 | No uses `cf-gpt-oss` como modelo de agente. Sirve para respuestas simples |
| Error `402` de Gemini | Sin crédito prepago: no es gratuito con una clave estándar | Gemini está retirado de esta configuración |
| Un modelo "razonador" devuelve contenido vacío | Gasta los `max_tokens` pensando | Sube `max_tokens` |
| Qwen2.5-coder 3B devuelve JSON como texto | No genera `tool_calls` | No sirve para agentes |
