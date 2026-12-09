---
name: security-audit-local
description: Use before committing or after changing config, infrastructure, auth, secrets or network code. Checks for leaked secrets, exposed ports and unsafe defaults in this stack.
---

# Auditoría de seguridad local

Ejecuta estos controles y reporta cada uno como OK o FALLO con la línea exacta:

1. **Secretos fuera del repo:** `git ls-files | grep -E '(^|/)\.env$|\.pem$|\.key$'` no debe devolver nada. Los valores de `.env` nunca se imprimen.
2. **Patrones de clave en código:** busca `nvapi-`, `sk-`, `AIza`, `gsk_`, `ghp_` fuera de `.env`. Cualquier hallazgo es FALLO.
3. **Puertos:** `docker compose ps` y `ss -tlnp` solo muestran servicios en `127.0.0.1`. Cualquier `0.0.0.0` es FALLO.
4. **PostgreSQL:** sin puertos publicados en `docker-compose.yml`.
5. **Kilo:** `~/.config/kilo/kilo.json` mantiene `share: "disabled"`, `experimental.openTelemetry: false` y deny sobre `.env`.
6. **Permisos:** `.env` y `scripts/kilo.sh` con modo 600/700.

Sin correcciones automáticas: reporta y espera confirmación antes de cambiar nada.
