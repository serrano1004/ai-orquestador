# How to diagnose errors

Find your symptom and apply the solution.

| Symptom | Cause | Solution |
|---|---|---|
| `401` on `copilot-sonnet`, "Connect GitHub Copilot…" | The Kilo key is not tied to the user who made the OAuth connection | Create the key with that user and check that the connection appears in "Your connections" in the dashboard |
| `Request too large … TPM` on Groq | Free plan: 8000 TPM. Kilo sends about 17k tokens as a base | Use Groq only in `fast`, with small requests |
| `model not found` after editing the YAML | The database rules | See [Change the model](change-a-model.md) |
| The `litellm` container shows `unhealthy` | The healthcheck uses python (the image has no curl) | `docker compose logs litellm` |
| `run ended with an auto-rejected permission; pass --auto` | An agent asked for a permission in an unattended run | Add `--auto` (carefully) or approve by hand |
| `kilo` not found | The binary is not in the PATH | `npm install -g @kilocode/cli`. `kilo.sh` also looks in `~/.npm-global/bin/kilo` |
| `LiteLLM Virtual Key expected … start with 'sk-'` | `KILO_LITELLM_KEY` is set wrongly | Run `setup.sh` again or check the `.env` |
| `400 Bad Request` from Cloudflare only in agent loops | The LiteLLM adapter for Cloudflare does not accept the format of the tool messages. Measured on 2026-11-24 | Do not use `cf-gpt-oss` as an agent model. It is fine for simple answers |
| Gemini `402` error | No prepaid credit: it is not free with a standard key | Gemini has been removed from this configuration |
| A "reasoning" model returns empty content | It spends the `max_tokens` thinking | Increase `max_tokens` |
| Qwen2.5-coder 3B returns JSON as text | It does not generate `tool_calls` | It is not usable for agents |
