# How to read the logs

```bash
cd infrastructure
docker compose logs -f litellm                       # live
docker compose logs litellm | grep -i error          # provider errors
docker compose logs litellm | grep -i fallback       # model changes
docker compose logs litellm | grep "HANDOFF model="  # handoff summaries
```

The logs can contain fragments of your requests. **Do not share them without reviewing them.**
