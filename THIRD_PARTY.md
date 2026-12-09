# Third-party software / Software de terceros

This repository **does not contain** any of the software below. `infrastructure/scripts/install-skills.sh` downloads each one from its own repository, at a pinned commit, into folders that git ignores. Each keeps its own license. Everything here is used and credited to its authors.

Este repositorio **no contiene** nada de lo siguiente. `install-skills.sh` lo descarga de su repositorio original, a un commit fijo, en carpetas que git ignora. Cada uno conserva su licencia.

| Software | Author | Source | Pinned commit | License |
|---|---|---|---|---|
| Kilo Code CLI | Kilo Code | `@kilocode/cli` (npm) | not pinned by this repo | see the package |
| LiteLLM | BerriAI | container image, pinned by digest in `docker-compose.yml` | see compose file | see the project |
| Superpowers | Jesse Vincent | https://github.com/obra/superpowers | `22f0b46` | MIT |
| Anthropic skills | Anthropic | https://github.com/anthropics/skills | `e4bb5d9` | Apache 2.0 per the repository README. `frontend-design` and `webapp-testing` ship a `LICENSE.txt`. `doc-coauthoring` ships no license file of its own, so it is **not installed** |
| ub-mode | Robert C. Martin | https://github.com/unclebob/ub-mode | `3da62bf` | MIT |
| crapper | Robert C. Martin | https://github.com/unclebob/crapper | `fdd0c01` | 0BSD (per its `LICENSE` file; GitHub shows "no license") |
| dryer | Robert C. Martin | https://github.com/unclebob/dryer | `ad371d4` | 0BSD (same) |
| mutator | Robert C. Martin | https://github.com/unclebob/mutator | `264dc96` | 0BSD (same) |

`uml-viewer` (also by Robert C. Martin) is **not** used: it has no license.

The licenses above were read from each repository's files on 2026-12-09. Check them yourself before relying on this table.

The quality tools download Python packages from PyPI when installed (`tree-sitter`, `tree-sitter-language-pack`), each under its own license.
