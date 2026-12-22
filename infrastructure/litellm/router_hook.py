"""Enrutado automático por tarea para el alias "smart".

Se ejecuta antes del routing (pre_call). Si la petición pide "smart", elige
el grupo real según el contenido:
  - "review": planificación, arquitectura, revisión o razonamiento profundo
    (Nemotron 3 Ultra, lento pero razona).
  - "code": el resto (Nemotron 3.5 Super VL, ~100 tok/s).

Reglas (sin modelo extra, para no añadir latencia):
  - System prompt con rol de arquitecto, revisor o coordinador -> review.
  - Último mensaje de usuario con palabra clave de planificación -> review.
  - En cualquier otro caso -> code.

Limitación: en bucles de agente el último mensaje puede ser un resultado de
herramienta; entonces se usa el último mensaje de usuario anterior.
"""

import re

from fastapi import HTTPException
from litellm.integrations.custom_logger import CustomLogger

ALIAS = "smart"
PAID = ("anthropic", "openai", "gemini", "deepseek")
AGENTS_KEY = "agentes-gratis"  # alias de la clave de los agentes (setup.sh)

SYSTEM_ROLE_HINTS = re.compile(
    r"arquitecto|revisor|coordinador|architect|reviewer|coordinator", re.IGNORECASE
)
REVIEW_HINTS = re.compile(
    r"\b(planifica|plan|arquitectura|dise[ñn]a la arquitectura|revisa|revisi[oó]n|"
    r"review|razona|razonamiento|analiza|trade-?off|decide|design doc)\b",
    re.IGNORECASE,
)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(p.get("text", "") for p in content if isinstance(p, dict))
    return ""


def pick_model(messages: list) -> str:
    """Devuelve el grupo real ("review" o "code") para una lista de mensajes."""
    # Solo el inicio del system prompt: el rol del agente va al principio.
    # Un system prompt largo que menciona "coordinator" en otro sitio no debe enrutar a review.
    system = " ".join(_text(m.get("content")) for m in messages if m.get("role") == "system")
    if SYSTEM_ROLE_HINTS.search(system[:120]):
        return "review"
    last_user = next(
        (_text(m.get("content")) for m in reversed(messages) if m.get("role") == "user"), ""
    )
    if REVIEW_HINTS.search(last_user):
        return "review"
    return "code"


class AutoRouter(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        if isinstance(data, dict) and getattr(user_api_key_dict, "key_alias", None) == AGENTS_KEY:
            # A los de pago un agente solo llega por el respaldo que configure el gateway, nunca pidiéndolos.
            for key in ("fallbacks", "context_window_fallbacks", "content_policy_fallbacks",
                        "router_settings_override"):
                data.pop(key, None)
            if data.get("model") in PAID:
                raise HTTPException(status_code=403, detail="Los agentes no pueden pedir modelos de pago")
        if isinstance(data, dict) and data.get("model") == ALIAS:
            data["model"] = pick_model(data.get("messages") or [])
            print(f"ROUTE smart -> {data['model']}", flush=True)
        return data


router = AutoRouter()
