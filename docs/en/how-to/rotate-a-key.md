# How to rotate a key

1. **Revoke** the old key in the provider's dashboard.
2. Create a new one and put it in `infrastructure/.env` **with your editor**. Never paste it into a chat or a shared terminal.
3. Restart the gateway: `cd infrastructure && docker compose restart litellm`.
4. Test each alias that depends on it with a real request.

Verified on 2026-12-09 with an NVIDIA key: after restarting, the aliases `nvidia-ultra`, `code` and `review` answered with 200.

For the Kilo key (`KILO_LITELLM_KEY`), restart Kilo. It must start with `sk-`.

> If a key is pasted by mistake into a conversation with an agent, treat it as leaked: revoke it and create another one.
