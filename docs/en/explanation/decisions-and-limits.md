# Explanation: decisions and limits

## Why `STORE_MODEL_IN_DB`

LiteLLM stores the models in the database so you can change them from the dashboard without restarting. The uncomfortable consequence is that the YAML is no longer the source of truth in an installation that already works: editing it changes nothing. In a new installation, it is loaded. The guides explain this where it matters.

## Why some models are excluded

They are tested with a fixed battery, and those that do not respond or are too slow are discarded. There are two kinds of exclusion:

- **Measured:** MiniMax took 33 to 40 s per request, and Mistral Large 4 reached 730 s in total.
- **Not explained:** Kimi and GLM did not respond with the key used and **we do not know why**. They may work with another account, so we do not treat them as bad, only as not tested.

## Why Gemini is paid here

It was believed to be free and it returned a 402 error because of missing credit, so today it is only an optional paid fallback. It is an example of why you should not assume something is free without checking it with the real key.

## Free models have fine print

- The limits (for example, Groq's 8000 TPM) and the availability **change without notice**.
- A model answering a greeting does not prove it works as an agent: Cloudflare answered simple requests well and failed in the tool loop because of an adapter problem.
- The terms of use of each provider (for example, NVIDIA's use in production or Copilot's use through a gateway) **have not been reviewed by us**. Check them before using this for anything serious.

## What each results table is

The tests are a single run per model. They give guidance. They do not give a verdict.
