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

Las variables `HANDOFF_*` tienen valores por defecto y se describen en [Parámetros de respaldo](fallback-parameters.md).
