# Referencia: agentes y permisos

Configuración en `~/.config/kilo/kilo.json` (ejemplo: `config/kilo.example.json`).

| Agente | Modo | Modelo | Edición | Bash |
|---|---|---|---|---|
| `coordinator` | primario | `litellm/review` | `ask` | `ask` |
| `architect` | subagente | `litellm/review` | denegada | denegado |
| `developer` | subagente | `litellm/smart` | permitida | `ask`; permite `npm test*`, `git status*`, `git diff*` |
| `tester` | subagente | `litellm/smart` | solo ficheros `*test*` y `*spec*` | `ask`; permite `npm test*`, `npm run test*` |
| `reviewer` | subagente | `litellm/review` | denegada | solo `git diff*` y `git log*` |
| `designer` | subagente | `litellm/design` | permitida, salvo `.env` | `ask`; permite `npm test*` y `npm run build*` |

Los subagentes no se pueden lanzar directamente con `--agent`: Kilo los rechaza y usa el agente por defecto. Se invocan a través del `coordinator`.

## Permisos globales

El ejemplo del repositorio lleva `bash` global en **`ask`**. La lectura de `.env`, `*.pem` y `*.key` está denegada.

### Comandos denegados (global y en cada agente con bash)

`git push*`, `git reset --hard*`, `git clean*`, `rm -rf*`, `rm -fr*`, `git branch -D*` y `git worktree remove*`.

Son una **red de seguridad, no una garantía**: bloquean esos comandos escritos tal cual, pero un intérprete (`python3 -c ...`) o `find -delete` no están cubiertos. Para el motivo, mira [Seguridad y confianza](../explanation/security-and-trust.md).

## Skills activas (17)

Se instalan con `infrastructure/scripts/install-skills.sh`.

- **Superpowers** (obra/superpowers, MIT): brainstorming, writing-plans, executing-plans, test-driven-development, systematic-debugging, verification-before-completion, requesting-code-review, receiving-code-review, subagent-driven-development, dispatching-parallel-agents, finishing-a-development-branch.
- **Anthropic** (anthropics/skills): frontend-design, webapp-testing. (`doc-coauthoring` no se instala: el repositorio no declara su licencia.)
- **Propias** (`skills/custom/`): architecture-decisions, security-audit-local, project-docs.
- **ub-mode** (unclebob/ub-mode, MIT): reglas de ingeniería (TDD, una decisión en un solo sitio, probar comportamiento). Se activa con `/ub-mode`. Ver [Calidad de código con ub-mode](../how-to/use-ub-mode.md).

## Estado de verificación

| Afirmación | Estado |
|---|---|
| `coordinator` delegó en architect, tester, developer y reviewer | Verificado (2026-11-24) |
| `designer` con una tarea de interfaz | Verificado en una prueba (juego de memoria, 2026-11-24). El resultado necesitó una corrección manual |
| `architect` y `reviewer` usan realmente `litellm/review` | **Configurado, no demostrado**: el gateway no devolvió el modelo por llamada |
| Las reglas `deny` de push, borrado y reset bloquean también bajo `--auto`, incluido el subagente `developer` | Verificado (2026-12-09): los cuatro comandos devolvieron "rule … deny" y no se tocó ningún fichero |
| `/ub-mode` llega a los subagentes | **Verificado una vez** (2026-12-09): el `coordinator` cargó la skill y delegó en `developer` y `tester`. Una sola prueba |
