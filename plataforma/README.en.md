# Platform: agents that build projects and correct themselves

> 🇪🇸 [Español](README.md)

You describe a project, the agents build it in `projects/<name>` (the coordinator does it and can delegate to developer, tester and reviewer; in the small tasks tried it did not delegate) and the platform checks the result. If the check fails, it hands them the error and they try again. It uses free models; paid ones only as a fallback if you enable them (see the main [README](../README.en.md)).

Commands, states and the web dashboard are in Spanish.

## Setup (once)

The commands assume the repository is in `~/AI`. If it is elsewhere, adjust the paths and export `AI_HOME` with that folder.

```bash
bash ~/AI/infrastructure/scripts/setup.sh        # creates the agents' key and applies the configuration
ln -s ~/AI/plataforma/ai.py ~/.local/bin/ai      # the "ai" command
chmod +x ~/AI/plataforma/ai.py
```

The first run builds the `ai-agente:1` image (about 1.5 GB).

## Usage

```bash
ai tablero                                   # web dashboard at http://127.0.0.1:8777
ai nuevo shopping-list "A command-line shopping list in Python, with tests"
ai lista                                     # status of all jobs
ai ver 3                                     # log of job 3
ai parar 3                                   # stop it
ai reanudar 3                                # resume it
```

Options of `ai nuevo`: `--check "command"` (default `python3 -m pytest -q`) and `--intentos N` (attempts, default 4). From VS Code, run the same commands in its terminal.

States: `en_cola` (queued), `trabajando` (working), `comprobando` (checking), `ok` (the check passed) and `necesita_ayuda` (needs help: same failure twice, or no attempts left).

## Context and "where we are"

- **Model switch (fallback):** the whole history travels in each request, so the fallback model gets the same. It is only summarized if it is huge (`handoff_hook.py`).
- **Between attempts and on resume:** the agent continues its previous conversation and gets the output of the failure. Each attempt is kept in the project's git.
- **Less context:** the agents load `config/instrucciones-brevedad.md` (terse answers and minimal code) plus rules to read and write little. Instructions are a request: each model follows them its own way.
- **Logbook:** the agents keep `AVANCE.md` (done, pending, decisions); the dashboard shows it. They write it themselves: it is a guide, not proof.

## Hidden exam

The agents write their own tests, so `ok` only means theirs pass. To really judge, leave tests of your own in `projects/.ai/examenes/<name>/`. The agents do not see that folder; if they fail, they receive the error output (which includes the failing fragment of the test).

Limit: the exam imports the agent's code, so deliberately hostile code could read it or force the result. It protects against mistakes and shortcuts, not against an attacker.

## Isolation

| What | How |
|---|---|
| Files | The container only sees `projects/<name>` and its configuration (read only) |
| Network | Internal network without Internet; it only reaches the gateway |
| Keys | Only `AI_AGENTS_KEY`: it cannot request paid models. With `RESPALDO_DE_PAGO` it reaches them as a fallback, capped at 5 USD per 30 days |
| Check | A separate container, with no network and no keys |
| Your folders | It refuses a project name that already exists and it did not create |
| Dashboard | `127.0.0.1` only |

## Limits

- Without Internet the agents cannot install dependencies: they have Python 3, pytest, Node 22 and git. Add anything else in the `Dockerfile`.
- Meant for small projects with tests. Free models make mistakes and have request limits; it runs one job at a time.
- They can cheat to pass the check (in one trial they created commits by hand). Review the result.
- A model wrote everything in `projects/<name>`, including its `.git/`. Read it before running it or opening it as a trusted folder on your machine.
- Each job leaves a Docker volume `ai-home-<id>` with its session; they are not deleted automatically.
- Text is sent to NVIDIA, Groq, Cloudflare or OpenRouter (fallback). Do not include customer data. Their terms of use have not been reviewed.

## Tests

```bash
cd ~/AI/plataforma && python3 -m unittest -v
```

## Measuring and improving the agents

`evals.py` runs a bank of tasks with a hidden exam and counts how many pass on the first attempt:

```bash
python3 evals.py base                           # the 10 in evals/
EVALS_DIR=evals-reserva python3 evals.py base   # the 6 not used to write the guide
```

Results are stored in `projects/.ai/evals/`. Each label runs once; to repeat, use another one.

`guia-codigo.md` is appended to every job request (`AI_GUIA=` set to empty disables it). Placed in the agents' instructions it changed nothing: 2 of 6 held-out tasks, the same as without it; in the job request, 5 of 6 (one attempt per task, and the method was chosen with those same 6). Write it from real failures and measure it on held-out tasks: if the number of successes does not go up, it adds nothing. With one attempt per task, a difference of one or two tasks can be chance. The tasks and the guide are in Spanish.

To have Claude distill guides with [skill-distill](distill/README.en.md), the student runs isolated.
