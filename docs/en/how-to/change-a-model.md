# How to change the model behind an alias

With `STORE_MODEL_IN_DB`, **the database rules**, not the YAML. Changing `litellm/config.yaml` in an installation that already works has no effect on its own.

## To add a new model or alias

1. Add the block to `infrastructure/litellm/config.yaml` (it serves as a reference and for new installations).
2. Create it in the running gateway:

```bash
MK=$(grep '^LITELLM_MASTER_KEY=' infrastructure/.env | cut -d= -f2-)
curl -s -H "Authorization: Bearer $MK" -H 'Content-Type: application/json' \
  -d '{"model_name":"mi-alias","litellm_params":{"model":"nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b","api_key":"os.environ/NVIDIA_NIM_API_KEY"}}' \
  http://127.0.0.1:4000/model/new
```

3. Restart: `cd infrastructure && docker compose restart litellm`.
4. Check that it appears: `curl -s -H "Authorization: Bearer $MK" http://127.0.0.1:4000/v1/models`.
5. Add it to `~/.config/kilo/kilo.json`, in `provider.litellm.models`.
6. **Test it with a real request** before accepting it as good.

The Kilo key that `setup.sh` creates allows all models (`all-proxy-models`), so you do not need to change it.

## To remove or change one that already exists

Do it from the LiteLLM dashboard (`http://127.0.0.1:4000/ui`). The `/model/delete` call returned an error in our test and **is not verified**.

## To make an agent use another alias

Change its `model` field in `kilo.json`. See [Agents and permissions](../reference/agents-and-permissions.md).
