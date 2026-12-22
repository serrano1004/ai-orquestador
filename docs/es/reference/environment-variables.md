# Referencia: variables de entorno

Se definen en `infrastructure/.env` (plantilla: `.env.example`). **Ese fichero no se sube nunca.**

| Variable | La rellena | Obligatoria | Descripción |
|---|---|---|---|
| `LITELLM_MASTER_KEY` | `setup.sh` | Sí | Clave de administración del gateway |
| `LITELLM_SALT_KEY` | `setup.sh` | Sí | Cifra las credenciales guardadas. **No la cambies** una vez en uso |
| `POSTGRES_PASSWORD` | `setup.sh` | Sí | Contraseña de la base de datos local |
| `LITELLM_PORT` | `setup.sh` | No | Puerto en `127.0.0.1`. Por defecto 4000 |
| `NVIDIA_API_KEY` | Tú | Al menos una de proveedor | Dentro del contenedor se expone como `NVIDIA_NIM_API_KEY` |
| `GROQ_API_KEY` | Tú | Ídem | |
| `CLOUDFLARE_API_KEY` | Tú | Ídem | Necesita también `CLOUDFLARE_ACCOUNT_ID` |
| `CLOUDFLARE_ACCOUNT_ID` | Tú | Con Cloudflare | |
| `KILO_LITELLM_KEY` | `setup.sh` | Sí | Clave virtual para Kilo, con presupuesto máximo de 10 USD |
| `AI_AGENTS_KEY` | `setup.sh` | Para la plataforma | Clave de los agentes autónomos: solo modelos gratuitos |
| `OPENROUTER_API_KEY` | Tú | No | Solo modelos `:free`, último respaldo |
| `DEEPSEEK_API_KEY` | Tú | No | **De pago**. Alias `deepseek` |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` | Tú | No | **De pago**. Alias `anthropic`, `openai`, `gemini`; modelo con `<PROVEEDOR>_MODELO` |
| `RESPALDO_DE_PAGO` | Tú | No | `anthropic`, `openai`, `gemini`, `deepseek`: últimos respaldos. Vacío: nunca se gasta solo |
| `OLLAMA_API_BASE`, `OLLAMA_MODELO` | Tú | No | Modelo local de último recurso. Vacía la dirección: no se usa |

Las variables `HANDOFF_*` tienen valores por defecto y se describen en [Parámetros de respaldo](fallback-parameters.md).
