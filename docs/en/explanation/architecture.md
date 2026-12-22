# Explanation: architecture

```
Kilo (coordinator, architect, developer, tester, reviewer, designer)
        │
   LiteLLM  ── retries, cooldown and fallback between providers
        │
   NVIDIA · Groq · Cloudflare · OpenRouter   (+ DeepSeek, manual and paid; PostgreSQL for configuration)
```

## The three pieces

**Kilo** is the agent tool. One main agent (`coordinator`) receives the task and splits it among subagents with different roles and permissions.

**LiteLLM** is a gateway between Kilo and the models. Kilo only knows a local server with alias names (`code`, `review`...). Behind it, LiteLLM decides which real model answers and what to do if it fails.

**The models** come from several providers, free and paid. Changing one does not require changing Kilo.

## Why the gateway exists

Free models fail, get overloaded or change without notice. With a gateway:

- a provider failure does not stop the agent: LiteLLM moves to the next one (see [Fallback parameters](../reference/fallback-parameters.md));
- the provider keys live in one place, and Kilo only gets a virtual key with a spending limit;
- you can change the model behind an alias without reconfiguring the agents.

The cost is one more piece to maintain (two containers) and a small added latency.

## Why each agent has a different alias

The work does not cost the same in each phase. The `developer` and the `tester` make almost all the calls and do the long work, so they use the alias `code`, with a large free model. The `architect` and the `reviewer` make few calls but need to reason well, and they use `review`, with a stronger model.

This is a reasonable hypothesis, **not a measured result**: we did not compare whether the `reviewer` finds more errors with one model than with another.

## Where your projects go

In `projects/`, which git ignores. The repository is the infrastructure; what the agents build is yours and is not uploaded.

For the security model, read [Security and trust](security-and-trust.md).
