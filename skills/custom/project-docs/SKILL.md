---
name: project-docs
description: Use when behavior, configuration, models, agents or skills change. Keeps docs/ consistent with the real config files.
---

# Documentación del proyecto

1. Fuente de verdad: los archivos de configuración (`litellm/config.yaml`, `~/.config/kilo/kilo.json`, `docker-compose.yml`). La doc describe lo que hay, no lo que se planeó.
2. Tras cualquier cambio de modelos, grupos o agentes, actualiza `docs/PROVIDERS.md`, `docs/FALLBACK.md` y `docs/AGENTS.md` si existen.
3. Cada afirmación de rendimiento o disponibilidad lleva fecha y comando de prueba. Sin prueba, marca "no verificado".
4. No copies claves ni valores de `.env`.
5. Escribe en español, sin relleno, con rutas exactas.
