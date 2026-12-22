# Explanation: why Copilot is different

> Since 2026-12-22 the gateway has no Copilot models (every alias except `deepseek` is free). This page only applies if you add it back.

The other providers use a key that you paste into `.env`. GitHub Copilot uses **OAuth per user**: you connect your account in the LiteLLM dashboard and the credential is tied to that person.

Two consequences follow:

- **It cannot be preconfigured.** `setup.sh` skips the aliases that depend on Copilot until you connect your account, and that is why `copilot-sonnet`, `auto` and `review` do not respond until then.
- **The Kilo key must belong to the person who made the connection.** If not, the call returns 401 even if the connection appears as active in the dashboard.

You also need your own Copilot subscription. If you do not have one, change the model behind those aliases: see [How to change the model behind an alias](../how-to/change-a-model.md).
