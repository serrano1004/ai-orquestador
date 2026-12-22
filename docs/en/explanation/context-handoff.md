# Explanation: context handoff

When a model fails and LiteLLM moves to another one, the second one receives the same conversation. If it is very long and the new model has a small limit, the request fails or is truncated.

The handoff (`handoff_hook.py`) prevents this: before sending the request to a model that does not have a large context, it replaces the old messages with a summary and keeps the last ones verbatim.

## Decisions and why

- **The last messages are kept verbatim** because they are what the model needs to continue without losing the thread.
- **The summary keeps paths, commands, function names, tool identifiers and exact errors.** A vague summary ("we fixed the login") does not let the model continue; one with exact data does.
- **If the summary fails, the request continues without a summary.** A long request is better than blocking the agent.
- **The history sent to Groq is summarized**, and the history sent to Nemotron Ultra or VL is not, because the 8000 TPM limit of Groq's free plan makes it necessary.

## What we do not know

The summary used to be written by Gemini, which was removed. Now `nvidia-nemotron` does it, and **we have not tested its quality in a long session**. We also do not know at what size Kilo compacts its own history.
