# Reference: environment variables

They are defined in `infrastructure/.env` (template: `.env.example`). **That file is never uploaded.**

| Variable | Filled in by | Required | Description |
|---|---|---|---|
| `LITELLM_MASTER_KEY` | `setup.sh` | Yes | Gateway admin key |
| `LITELLM_SALT_KEY` | `setup.sh` | Yes | Encrypts the stored credentials. **Do not change it** once in use |
| `POSTGRES_PASSWORD` | `setup.sh` | Yes | Password of the local database |
| `LITELLM_PORT` | `setup.sh` | No | Port on `127.0.0.1`. Default 4000 |
| `NVIDIA_API_KEY` | You | At least one provider | Inside the container it is exposed as `NVIDIA_NIM_API_KEY` |
| `GROQ_API_KEY` | You | Same | |
| `CLOUDFLARE_API_KEY` | You | Same | Also needs `CLOUDFLARE_ACCOUNT_ID` |
| `CLOUDFLARE_ACCOUNT_ID` | You | With Cloudflare | |
| `KILO_LITELLM_KEY` | `setup.sh` | Yes | Virtual key for Kilo, with a maximum budget of 10 USD |
| `AI_AGENTS_KEY` | `setup.sh` | For the platform | Autonomous agents' key: free models only |
| `OPENROUTER_API_KEY` | You | No | Only `:free` models, last fallback |
| `DEEPSEEK_API_KEY` | You | No | **Paid**. `deepseek` alias |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` | You | No | **Paid**. `anthropic`, `openai`, `gemini` aliases; model via `<PROVIDER>_MODELO` |
| `RESPALDO_DE_PAGO` | You | No | `anthropic`, `openai`, `gemini`, `deepseek`: last fallbacks. Empty: never spends on its own |
| `OLLAMA_API_BASE`, `OLLAMA_MODELO` | You | No | Local last-resort model. Empty address: not used |

The `HANDOFF_*` variables have default values and are described in [Fallback parameters](fallback-parameters.md).
