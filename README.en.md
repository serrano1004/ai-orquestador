# ai-orquestador

> 🇪🇸 [Versión en español](README.md)

A local environment where AI agents build projects on their own: **Kilo Code** (agents) → **LiteLLM** (gateway with fallback between models) → free and paid models. Everything runs on your machine and only listens on `127.0.0.1`.

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── retries, cooldown and fallback between providers
        │
   NVIDIA · Groq · Cloudflare · OpenRouter   (free; PostgreSQL for config)
   + optional: paid fallback (Anthropic, OpenAI, Gemini, DeepSeek) and a local model (Ollama)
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
| `OPENROUTER_API_KEY` | openrouter.ai | Free with limits (only `:free` models, last fallback) |
| `DEEPSEEK_API_KEY` | platform.deepseek.com | **Paid** (prepaid balance). Only for the manual `deepseek` alias |

Everything is free except `anthropic`, `openai`, `gemini` and `deepseek` (see below).

### Paid models (optional)

By default **nothing is spent**. On start the gateway checks which keys exist and builds the chains with those models only (`infrastructure/litellm/arranque.py`); it does not try models without a key.

To add a paid fallback for when the free ones fail, in `infrastructure/.env`:

```
RESPALDO_DE_PAGO=anthropic,openai   # anthropic, openai, gemini, deepseek: the ones you want, in order; empty = never
ANTHROPIC_API_KEY=...               # or OPENAI_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY
ANTHROPIC_MODELO=anthropic/...      # optional: another model
```

Then run `bash infrastructure/scripts/setup.sh` again. Paid models are always last in each chain. Agents cannot request them directly and their key is capped at 5 USD per 30 days (based on the prices LiteLLM knows; also set a limit at your provider). The Kilo key keeps its 10 USD cap.

### A local model as last resort (Ollama)

When the free models fail (and the paid ones, if enabled), the gateway can use a model on your machine:

```
ollama pull qwen3.5:4b
# in infrastructure/.env: Ollama's address as seen from the containers
OLLAMA_API_BASE=http://<ip>:11434
```

Without that line it is not used. It keeps work going; it is not the same quality: on a 16-core CPU without a GPU it takes a minute to read 14,000 tokens. `OLLAMA_MODELO` changes the model (with the `ollama_chat/` prefix).

## How models are assigned

| Alias | First model | Fallback | Used by |
|---|---|---|---|
| `smart` | `code` or `review`, depending on the task | that of the chosen one | developer, tester |
| `code` | NVIDIA Nemotron VL | Nemotron Lightning, OpenRouter | coding tasks (via `smart`) |
| `review` | NVIDIA Nemotron 3 Ultra | Nemotron VL, OpenRouter | coordinator, architect, reviewer |
| `design` | NVIDIA Nemotron 3 Ultra | Nemotron VL, OpenRouter | designer |
| `fast` | Groq gpt-oss-120b | Cloudflare, Nemotron | auxiliary tasks |

Per-model test results, limits and exclusions: [Models and aliases](docs/en/reference/models-and-aliases.md).

## Create a project in automatic mode

With the [platform](plataforma/README.en.md) (web or `ai` command) the agents work isolated, on free models (with a paid fallback only if you enable it), and retry until the check passes. By hand, with Kilo:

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
- `setup.sh` creates the Kilo key with a **10 USD** budget cap. The agents' key only reaches paid models if you enable `RESPALDO_DE_PAGO`, and with a cap.

## Contributing

Contributions come in as **pull requests**, reviewed and merged by the maintainer only. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

[MIT](LICENSE). Third-party software downloaded at install time is listed in [THIRD_PARTY.md](THIRD_PARTY.md).
