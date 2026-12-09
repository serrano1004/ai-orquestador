# Cómo cambiar el modelo detrás de un alias

Con `STORE_MODEL_IN_DB`, **la base de datos manda**, no el YAML. Cambiar `litellm/config.yaml` en una instalación que ya funciona no tiene efecto por sí solo.

## Para añadir un modelo o un alias nuevo

1. Añade el bloque a `infrastructure/litellm/config.yaml` (sirve como referencia y para instalaciones nuevas).
2. Créalo en el gateway en marcha:

```bash
MK=$(grep '^LITELLM_MASTER_KEY=' infrastructure/.env | cut -d= -f2-)
curl -s -H "Authorization: Bearer $MK" -H 'Content-Type: application/json' \
  -d '{"model_name":"mi-alias","litellm_params":{"model":"nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b","api_key":"os.environ/NVIDIA_NIM_API_KEY"}}' \
  http://127.0.0.1:4000/model/new
```

3. Reinicia: `cd infrastructure && docker compose restart litellm`.
4. Comprueba que aparece: `curl -s -H "Authorization: Bearer $MK" http://127.0.0.1:4000/v1/models`.
5. Añádelo a `~/.config/kilo/kilo.json`, en `provider.litellm.models`.
6. **Pruébalo con una petición real** antes de darlo por bueno.

La clave de Kilo que crea `setup.sh` permite todos los modelos (`all-proxy-models`), así que no hace falta tocarla.

## Para quitar o cambiar uno que ya existe

Hazlo desde el panel de LiteLLM (`http://127.0.0.1:4000/ui`). La llamada `/model/delete` devolvió un error en nuestra prueba y **no está verificada**.

## Para que un agente use otro alias

Cambia su campo `model` en `kilo.json`. Ver [Agentes y permisos](../reference/agents-and-permissions.md).
