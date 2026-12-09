# Referencia: controles de seguridad

| Control | Cómo | Estado |
|---|---|---|
| Red | Gateway y servicios solo en `127.0.0.1`. PostgreSQL sin puertos publicados | Verificado con `ss -tlnp` (2026-11-24) |
| Secretos | `infrastructure/.env` en modo 600, ignorado por git | Verificado |
| Telemetría del CLI de Kilo | `KILO_TELEMETRY_LEVEL=off` en `kilo.sh`, `openTelemetry: false`, `share: disabled`, `snapshot: false`, `autoupdate: false`, proveedor `kilo` deshabilitado | Medido con un proxy que denegaba todo salvo el gateway: cero conexiones externas **desde el CLI** |
| Telemetría de la extensión de VS Code | — | **No verificado** |
| Presupuesto de la clave de Kilo | `setup.sh` fija 10 USD | Aplicado en instalaciones nuevas. En la instalación original no estaba fijado |
| Bash global | `ask` en `config/kilo.example.json` | Aplicado en el ejemplo |
| Sandbox de Kilo | — | **No probado** |

## Límites conocidos

- Con bash global en `allow`, las reglas `deny` sobre `.env` bloquean la herramienta de lectura y `cat`, pero **no los intérpretes**: se comprobó que Python puede leer un `.env`.
- Una regla `ask` sobre `git push` no protege si bash está en `allow`.

Para reportar una vulnerabilidad, mira [`SECURITY.md`](../../../SECURITY.md).
