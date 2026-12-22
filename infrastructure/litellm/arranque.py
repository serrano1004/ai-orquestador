"""Paso previo al arranque de LiteLLM: la configuración efectiva depende de las claves que haya.

- Solo quedan los modelos cuyas variables de entorno están rellenas, así no se prueba con los que no pueden responder.
- Si el primero de una cadena no está disponible, el grupo (code, review…) pasa a ser el siguiente.
- Tras los gratuitos van los de pago, solo si se nombran en RESPALDO_DE_PAGO, y al final el local (Ollama).
"""
import copy
import os
import sys

import yaml

GROUPS = ("auto", "smart", "code", "design", "review", "fast")  # lo que piden los agentes y Kilo
PAID = ("anthropic", "openai", "gemini", "deepseek")
LOCAL = "local"
ENV = "os.environ/"


def ready(entry, env):
    return all(env.get(v[len(ENV):]) for v in entry["litellm_params"].values()
               if isinstance(v, str) and v.startswith(ENV))


def build(config, env):
    entries = {m["model_name"]: m for m in config["model_list"]}
    fallbacks = {k: v for f in config["router_settings"]["fallbacks"] for k, v in f.items()}
    asked = [n.strip() for n in env.get("RESPALDO_DE_PAGO", "").split(",") if n.strip()]
    paid = [n for n in asked if n in PAID and n in entries and ready(entries[n], env)]
    models, chains = [], []
    for name, entry in entries.items():
        chain = [name, *fallbacks.get(name, []), *([*paid, LOCAL] if name in GROUPS else [])]
        usable = [n for n in dict.fromkeys(chain) if n in entries and ready(entries[n], env)]
        if not usable:
            continue
        chosen = copy.deepcopy(entries[usable[0]])
        chosen["model_name"] = name
        params = chosen["litellm_params"]
        if params["model"].startswith(ENV):
            params["model"] = env[params["model"][len(ENV):]]
        models.append(chosen)
        if len(usable) > 1:
            chains.append({name: usable[1:]})
    result = copy.deepcopy(config)
    result["model_list"] = models
    result["router_settings"]["fallbacks"] = chains
    ignored = [n for n in asked if n not in paid]
    return result, paid, ignored


def main():
    args = sys.argv[1:]
    at = args.index("--config") + 1
    with open(args[at], encoding="utf-8") as f:
        config = yaml.safe_load(f)
    result, paid, ignored = build(config, os.environ)
    active = [m["model_name"] for m in result["model_list"]]
    missing = [m["model_name"] for m in config["model_list"] if m["model_name"] not in active]
    print(f"arranque: activos: {', '.join(active) or 'ninguno'}", flush=True)
    print(f"arranque: sin clave: {', '.join(missing) or 'ninguno'}", flush=True)
    print(f"arranque: respaldo de pago: {', '.join(paid) or 'no'}", flush=True)
    if ignored:
        print(f"arranque: AVISO, ignorados en RESPALDO_DE_PAGO (sin clave o desconocidos): {', '.join(ignored)}", flush=True)
    # Junto al original: LiteLLM busca los hooks en la carpeta de la configuración.
    args[at] = os.path.join(os.path.dirname(args[at]), "config.efectivo.yaml")
    with open(args[at], "w", encoding="utf-8") as f:
        yaml.safe_dump(result, f, allow_unicode=True, sort_keys=False)
    os.execv("/app/docker/prod_entrypoint.sh", ["prod_entrypoint.sh", *args])


if __name__ == "__main__":
    main()
