# Reference: fallback and handoff parameters

## `router_settings` (in `litellm/config.yaml`)

| Parameter | Value | Effect |
|---|---|---|
| `num_retries` | 1 | One retry per error |
| `AuthenticationErrorRetries` | 0 | No retry; moves to the fallback |
| `BadRequestErrorRetries` | 0 | Same |
| `NotFoundErrorRetries` | 0 | Same |
| `RateLimitErrorRetries` | 1 | |
| `TimeoutErrorRetries` | 1 | |
| `allowed_fails` | 2 | Consecutive failures before the cooldown |
| `cooldown_time` | 120 | Seconds out of service after exceeding `allowed_fails` |

The fallback chains are in `router_settings.fallbacks`.

## Context handoff variables

Defined in `docker-compose.yml`, implemented in `infrastructure/litellm/handoff_hook.py`.

| Variable | Default value | Meaning |
|---|---|---|
| `HANDOFF_ENABLED` | `true` | Enables the summary |
| `HANDOFF_PRIMARY_MODELS` | Nemotron Ultra and VL (NVIDIA and OpenRouter) and the paid ones (set in `docker-compose.yml`) | Large-context models that are not summarized |
| `HANDOFF_SUMMARY_MODEL` | `nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b` | Who writes the summary |
| `HANDOFF_THRESHOLD_CHARS` | `2000000` | History size from which it is summarized |
| `HANDOFF_KEEP_LAST` | `6` | Recent messages that are kept verbatim |

Log marker: `HANDOFF model=... chars X -> Y`.

## Verification status

| Claim | Status |
|---|---|
| A group with an invalid key moved to the fallback (`x-litellm-attempted-fallbacks: 1`) | Verified in an isolated container (2026-11-24) |
| Each production chain with its primary broken | **Not tested one by one** |
| The summary with `nvidia-nemotron` in a long session | **Not tested** (it used Gemini before, now removed) |
| Kilo's automatic compaction threshold (`compaction.auto`) | **Unknown**: it is not documented |
