# Reference: scripts

| Script | What it does | Idempotent |
|---|---|---|
| `infrastructure/scripts/setup.sh` | Creates `.env`, starts the containers, creates the Kilo key and installs the skills | Yes |
| `infrastructure/scripts/kilo.sh` | Launches Kilo with only `KILO_LITELLM_KEY` and telemetry disabled | Yes |
| `infrastructure/scripts/install-skills.sh` | Downloads the third-party skills at a fixed version and links the active ones | Yes |

`kilo.sh` looks for the Kilo binary with `command -v kilo` and, if it does not find it, in `~/.npm-global/bin/kilo`.

`setup.sh` was tested from start to finish in an isolated copy (another port and other containers) on 2026-12-09. It was **not tested** on a system without Copilot connected.

## What install-skills.sh installs

| What | Source | Pinned version | License |
|---|---|---|---|
| Anthropic skills | anthropics/skills | `e4bb5d9` | Apache 2.0 according to the repository; `frontend-design` and `webapp-testing` include their `LICENSE.txt`. `doc-coauthoring` is **not installed**: it has no license of its own |
| Superpowers | obra/superpowers | `22f0b46` | MIT |
| ub-mode | unclebob/ub-mode | `3da62bf` | MIT |
| crapper, dryer, mutator | unclebob/* | `fdd0c01`, `ad371d4`, `264dc96` | 0BSD (according to the `LICENSE` file; GitHub shows them as "no license") |

The ub-mode tools are installed with `uv` in `skills/ub-tools/`. With `SKIP_UB_TOOLS=1` they are skipped. None of this is uploaded to the repository.
