# Referencia: scripts

| Script | Qué hace | Idempotente |
|---|---|---|
| `infrastructure/scripts/setup.sh` | Crea `.env`, arranca los contenedores, crea la clave de Kilo e instala las skills | Sí |
| `infrastructure/scripts/kilo.sh` | Lanza Kilo con solo `KILO_LITELLM_KEY` y telemetría desactivada | Sí |
| `infrastructure/scripts/install-skills.sh` | Descarga las skills de terceros a una versión fija y enlaza las activas | Sí |

`kilo.sh` busca el binario de Kilo con `command -v kilo` y, si no lo encuentra, en `~/.npm-global/bin/kilo`.

`setup.sh` se probó de principio a fin en una copia aislada (otro puerto y otros contenedores) el 2026-12-09. **No se probó** en un sistema sin Copilot conectado.

## Qué instala `install-skills.sh`

| Qué | Origen | Versión fijada | Licencia |
|---|---|---|---|
| Skills de Anthropic | anthropics/skills | `e4bb5d9` | Apache 2.0 según el repositorio; `frontend-design` y `webapp-testing` traen su `LICENSE.txt`. `doc-coauthoring` **no se instala**: no trae licencia propia |
| Superpowers | obra/superpowers | `22f0b46` | MIT |
| ub-mode | unclebob/ub-mode | `3da62bf` | MIT |
| crapper, dryer, mutator | unclebob/* | `fdd0c01`, `ad371d4`, `264dc96` | 0BSD (según el fichero `LICENSE`; GitHub las muestra como "sin licencia") |

Las herramientas de ub-mode se instalan con `uv` en `skills/ub-tools/`. Con `SKIP_UB_TOOLS=1` se omiten. Nada de esto se sube al repositorio.
