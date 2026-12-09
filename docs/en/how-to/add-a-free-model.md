# How to add and evaluate a free model

1. See which models your account offers. Example with NVIDIA:

```bash
KEY=$(grep '^NVIDIA_API_KEY=' infrastructure/.env | cut -d= -f2-)
curl -s -H "Authorization: Bearer $KEY" https://integrate.api.nvidia.com/v1/models | python3 -c "import sys,json;print('\n'.join(sorted(m['id'] for m in json.load(sys.stdin)['data'])))"
```

2. Add it as an alias following [How to change the model behind an alias](change-a-model.md).
3. Test it with **four things**, not just "hello":
   - it returns real `tool_calls` (an agent without this is useless);
   - a loop of several chained tools;
   - a code task that you can check by running it;
   - its latency several times (some models vary from 1 s to 25 s).
4. If you propose it in a PR, **include the result**, not just "it should work".

A model that answers 200 to a greeting can fail in an agent loop. It happened to us with Cloudflare: see [Diagnose errors](diagnose-errors.md).
