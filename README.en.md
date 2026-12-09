# ai-orquestador

> 🇪🇸 [Versión en español](README.md)

A local environment where AI agents build projects on their own: **Kilo Code** (agents) → **LiteLLM** (gateway with fallback between models) → free and paid models. Everything runs on your machine and only listens on `127.0.0.1`.

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── retries, cooldown and fallback between providers
        │
   NVIDIA · Groq · Cloudflare · GitHub Copilot        (+ PostgreSQL for config)
```

Projects the agents create live in `projects/`. That folder is **not tracked by git**.

> **Status:** personal project, still evolving. Anything documented as "verified" was tested; anything marked pending was not. See [`docs/en/index.md`](docs/en/index.md). Docs are available in Spanish and English.

## Requirements

| Requirement | Used for | Check |
|---|---|---|
| Linux or WSL2 | The scripts are bash | `uname` |
| Docker and Docker Compose | Gateway and database | `docker compose version` |
| Node.js 20+ and npm | Installing Kilo | `node -v` |
| Python 3 | Helper scripts | `python3 -V` |
| At least **one** provider key | To be able to use a model | see below |

## Installation

```bash
git clone https://github.com/serrano1004/ai-orquestador.git
cd ai-orquestador

# 1. Install Kilo
npm install -g @kilocode/cli

# 2. Create infrastructure/.env and fill it in (see "Keys")
cp infrastructure/.env.example infrastructure/.env
chmod 600 infrastructure/.env
# edit it with your editor and set at least one provider key

# 3. Installer: starts the containers, creates the Kilo key, installs the skills
infrastructure/scripts/setup.sh

# 4. Configure Kilo
mkdir -p ~/.config/kilo && cp config/kilo.example.json ~/.config/kilo/kilo.json

# 5. Try it
infrastructure/scripts/kilo.sh run -m litellm/code "say hello"
```

`setup.sh` is safe to run again.

### Provider keys (all optional, but you need at least one)

Put them **only** in `infrastructure/.env`, using your editor. Never paste them into a chat.

| Variable | Where to get it | Cost |
|---|---|---|
| `NVIDIA_API_KEY` | build.nvidia.com | Free, with limits |
| `GROQ_API_KEY` | console.groq.com | Free, with limits (8000 TPM: small tasks only) |
| `CLOUDFLARE_API_KEY` and `CLOUDFLARE_ACCOUNT_ID` | dash.cloudflare.com → Workers AI | Free, with limits |
| GitHub Copilot | Connected in the LiteLLM dashboard, not by variable | Needs a subscription |

Without Copilot, the aliases `copilot-sonnet`, `auto` and `review` will not answer. Change the model behind those aliases in `infrastructure/litellm/config.yaml` to one you have.

## How models are assigned

| Alias | First model | Fallback | Used by |
|---|---|---|---|
| `code` | NVIDIA Nemotron 3 Ultra | Copilot Sonnet | coordinator, developer, tester |
| `review` | Copilot Sonnet | Nemotron Ultra | architect, reviewer |
| `design` | NVIDIA Nemotron VL | Copilot Sonnet | designer |
| `fast` | Groq gpt-oss-120b | Cloudflare, Nemotron | auxiliary tasks |

Per-model test results, limits and exclusions: [Models and aliases](docs/en/reference/models-and-aliases.md).

## Create a project in automatic mode

```bash
mkdir -p projects/my-game && cd projects/my-game
git init
# describe what you want in a BRIEF.md
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD" \
  "Read BRIEF.md and build the project. Delegate to architect, developer, designer, tester and reviewer."
```

> ⚠️ **`--auto` approves everything that is not explicitly denied**, including installing packages and running commands. Use it only in throwaway folders. Passing tests does not prove something works: in our trial the agents declared a game finished whose cards showed nothing when flipped. **Open it and look at it yourself.**

## Documentation

Organized with [Diátaxis](https://diataxis.fr/). Start with the tutorial if this is your first time.

| What you need | Where |
|---|---|
| Learn by doing | [Tutorials](docs/en/index.md#tutorials-learn-by-doing) |
| Solve a specific task | [How-to guides](docs/en/index.md#how-to-guides-solve-a-specific-task) |
| Look up exact data | [Reference](docs/en/index.md#reference-exact-data) |
| Understand why | [Explanation](docs/en/index.md#explanation-understand-why) |
| See what is verified | [Project status](docs/en/status.md) |

Full index: [`docs/en/index.md`](docs/en/index.md).

## Security: read this before using it

- The global bash permission in `config/kilo.example.json` is **`ask`**: Kilo asks before running commands. With `allow`, an agent can read your `.env` through an interpreter even when `deny` rules exist.
- The gateway only listens on `127.0.0.1`. Do not expose it without authentication.
- `setup.sh` creates the Kilo key with a **10 USD** budget cap. Free models cost nothing, but Copilot can consume quota.

## Contributing

Contributions come in as **pull requests**, reviewed and merged by the maintainer only. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

[MIT](LICENSE). Third-party software downloaded at install time is listed in [THIRD_PARTY.md](THIRD_PARTY.md).
