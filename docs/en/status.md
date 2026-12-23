# Project status

Last review: 2026-12-23. Each item is **verified** (test run) or **pending**. These claims expire: check the date.

## Verified
- Gateway with fallback and handoff, tested in an isolated container (2026-11-24).
- Installer `setup.sh` from start to finish in an isolated copy (2026-12-09).
- The `coordinator` delegated to architect, tester, developer and reviewer (2026-11-24).
- The aliases `code`, `review`, `fast`, `nvidia-ultra`, `nvidia-nemotron` and `cf-gpt-oss` respond in a clean installation with real keys (2026-12-09).

- The `deny` rules (push, delete, reset) block under `--auto`, also in the `developer` subagent (2026-12-09).
- `ub-mode` and its three tools are installed by the script and work in a small Python project (2026-12-09). A single test.

- The platform builds a job in an isolated container, checks the result and retries (2026-12-22).
- The task bank with a hidden exam (`plataforma/evals.py`) works (2026-12-22).
- OpenRouter `:free` models answer and use tools (2026-12-22).
- The paid fallback path, tested with a free model in its place (2026-12-22).
- The gateway reaches Ollama from its container (2026-12-23).

## Pending or not verified
- That the platform splits work among subagents: in the small tasks tried, the coordinator did it all itself.
- That `guia-codigo.md` improves the success rate: measured with 6 tasks only, being measured with more.
- That `smart` routing picks the right kind of model for the task.
- Paid models (no keys) and a complete job with the local model.
- `ub-mode` with JavaScript projects (`dryer` does not read `.js`) or real-size projects.
- That the agents find the ub-mode tools without being given the path.
- `doc-coauthoring` is left out because it has no declared license. It can be added back if one is confirmed.
- Kilo extension in VS Code (Remote-WSL) and its telemetry.
- 1M context of `nvidia-ultra`.
- Images with `nvidia-vl`.
- Each production fallback chain with its primary broken.
- The handoff summary with `nvidia-nemotron` in a long session.
- That `architect` and `reviewer` use `litellm/review` in a real call.
- The Kilo sandbox.
- The providers' terms of use for this kind of use.
- The English documentation has been translated and has not been reviewed by a native speaker.
