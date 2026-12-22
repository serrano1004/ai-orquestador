# Reference: models and aliases

Source: `infrastructure/litellm/config.yaml`. Statuses have dates; provider limits change and this project does not control them.

## Defined aliases

| Alias | Model | Key needed | Status (2026-11-24 unless noted) |
|---|---|---|---|
| `nvidia-ultra` | NVIDIA `nemotron-3-ultra-550b-a55b` | `NVIDIA_API_KEY` | Chat 0.7 to 1.8 s. Tool calls: OK. **1M context not verified** |
| `nvidia-vl` | NVIDIA `nemotron-3.5-super-vl-120b-a12b` | `NVIDIA_API_KEY` | Chat and tools: OK. **Images not tested** |
| `nvidia-nemotron` | NVIDIA `nemotron-3.5-lightning-30b-a3b` | `NVIDIA_API_KEY` | Chat 0.35 s. Tools: OK |
| `groq-gpt-oss` | Groq `openai/gpt-oss-120b` | `GROQ_API_KEY` | OK. Free plan: 8000 TPM, not suitable as the main Kilo model |
| `cf-gpt-oss` | Cloudflare `@cf/openai/gpt-oss-120b` | `CLOUDFLARE_API_KEY` and `CLOUDFLARE_ACCOUNT_ID` | Simple answers: OK. **Fails in agent loops** (400 from the adapter) |
| `openrouter-ultra`, `openrouter-vl` | OpenRouter, Nemotron Ultra and VL `:free` | `OPENROUTER_API_KEY` | Chat and tools: OK (2026-12-22). Last fallback; 50 requests a day without purchased credits |
| `deepseek` | DeepSeek `deepseek-flash` (**paid**) | `DEEPSEEK_API_KEY` | **Not tested** (no key). Manual, or last fallback with `RESPALDO_DE_PAGO` |
| `local` | `qwen3.5:4b` on Ollama | No key; `OLLAMA_API_BASE` | Last resort, slow: on CPU it reads 15,500 tokens in about 3 min and writes 3.7 tokens/s. Uses tools. Not tested finishing a whole job; `qwen3.5:9b` writes better code but is about 1.5 times slower. |
| `anthropic`, `openai`, `gemini` | Claude Sonnet 5.6, GPT-6.1 Terra, Gemini 3.8 Flash (**paid**) | `<PROVIDER>_API_KEY` | **Not tested** (no key). The fallback path was tested with a free model standing in (2026-12-22) |

## Groups

On start the gateway drops models without a key; if the primary is missing, the group moves to the next one. Enabled paid models go last.

| Group | Primary | Fallback | Used by |
|---|---|---|---|
| `smart` | routes to `code` or `review` depending on the task | that of the chosen group | developer, tester |
| `code` | `nvidia-vl` | `nvidia-nemotron`, `openrouter-vl` | code |
| `review` | `nvidia-ultra` | `nvidia-vl`, `openrouter-ultra` | coordinator, architect, reviewer |
| `design` | `nvidia-ultra` | `nvidia-vl`, `openrouter-ultra` | designer |
| `fast` | `groq-gpt-oss` | `cf-gpt-oss`, `nvidia-nemotron` | Kilo auxiliary model (titles, summaries) |
| `auto` | `nvidia-ultra` | `nvidia-nemotron`, `cf-gpt-oss`, `openrouter-ultra` | general use |

## Test battery results (2026-11-24)

Nine tests: code, tool call, JSON, reasoning, Spanish with constraints, locating a bug, three-tool agent loop, many rules at once and refactor. A single run per model, so **small differences are not conclusive**.

| Model | Passed | Total time |
|---|---|---|
| `nvidia-ultra` | 9 of 9 | 139 s |
| `nvidia-nemotron` | 9 of 9 | 48 s |
| `copilot-sonnet` (removed) | 8 of 9 | 18 s |
| `groq-gpt-oss` | 8 of 9 | 10 s |
| `nvidia-vl` | 8 of 9 | 142 s |
| `cf-gpt-oss` | 7 of 9 | 46 s |

Tested directly against NVIDIA (2026-12-09): `nemotron-3.5-bolt-e4b` 8 of 9 in 15 s; `nemotron-3-nano-omni-30b` 8 of 9 in 69 s; `mistral-large-4-1t` 7 of 9 and 730 s (it hangs).

## Excluded

| Model | Reason | Status |
|---|---|---|
| `gemini-flash` | 402 error: no prepaid credit | Removed on 2026-11-24 |
| `kimi-k3.1-pro` (NVIDIA) | No response in more than 150 s with the key used | Reason **not verified** |
| `glm-5.3-flash` (NVIDIA) | No response | Reason **not verified** |
| `minimax-m3.1-flash` (NVIDIA) | 33 to 40 s per request | Measured |
| Qwen2.5-coder 3B (Ollama) | Returns tool calls as text | Measured |
