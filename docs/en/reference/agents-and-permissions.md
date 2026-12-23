# Reference: agents and permissions

Configuration in `~/.config/kilo/kilo.json` (example: `config/kilo.example.json`).

| Agent | Mode | Model | Edit | Bash |
|---|---|---|---|---|
| `coordinator` | primary | `litellm/review` | `ask` | `ask` |
| `architect` | subagent | `litellm/review` | denied | denied |
| `developer` | subagent | `litellm/smart` | allowed | `ask`; allows `npm test*`, `git status*`, `git diff*` |
| `tester` | subagent | `litellm/smart` | only `*test*` and `*spec*` files | `ask`; allows `npm test*`, `npm run test*` |
| `reviewer` | subagent | `litellm/review` | denied | only `git diff*` and `git log*` |
| `designer` | subagent | `litellm/design` | allowed, except `.env` | `ask`; allows `npm test*` and `npm run build*` |

Subagents cannot be launched directly with `--agent`: Kilo rejects them and uses the default agent. They are invoked through the `coordinator`.

## Global permissions

The repository example sets global `bash` to **`ask`**. Reading `.env`, `*.pem` and `*.key` is denied.

### Denied commands (global and in each agent with bash)

`git push*`, `git reset --hard*`, `git clean*`, `rm -rf*`, `rm -fr*`, `git branch -D*` and `git worktree remove*`.

They are a **safety net, not a guarantee**: they block these commands written exactly like this, but an interpreter (`python3 -c ...`) or `find -delete` is not covered. For the reason, see [Security and trust](../explanation/security-and-trust.md).

## Active skills (17)

They are installed with `infrastructure/scripts/install-skills.sh`.

- **Superpowers** (obra/superpowers, MIT): brainstorming, writing-plans, executing-plans, test-driven-development, systematic-debugging, verification-before-completion, requesting-code-review, receiving-code-review, subagent-driven-development, dispatching-parallel-agents, finishing-a-development-branch.
- **Anthropic** (anthropics/skills): frontend-design, webapp-testing. (`doc-coauthoring` is not installed: the repository declares no license for it.)
- **Custom** (`skills/custom/`): architecture-decisions, security-audit-local, project-docs.
- **ub-mode** (unclebob/ub-mode, MIT): engineering rules (TDD, one decision in one place, test behavior). It is activated with `/ub-mode`. See [Code quality with ub-mode](../how-to/use-ub-mode.md).

## Verification status

| Claim | Status |
|---|---|
| `coordinator` delegated to architect, tester, developer and reviewer | Verified (2026-11-24) |
| `designer` with an interface task | Verified in one test (memory game, 2026-11-24). The result needed a manual fix |
| `architect` and `reviewer` really use `litellm/review` | **Configured, not demonstrated**: the gateway did not return the model per call |
| The `deny` rules for push, delete and reset also block under `--auto`, including the `developer` subagent | Verified (2026-12-09): the four commands returned "rule … deny" and no file was touched |
| `/ub-mode` reaches the subagents | **Verified once** (2026-12-09): the `coordinator` loaded the skill and delegated to `developer` and `tester`. A single test |
