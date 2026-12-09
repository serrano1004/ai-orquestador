"""Resumen de traspaso al cambiar de modelo en el gateway.

Se ejecuta antes de cada intento de despliegue (también en fallbacks).
Si el despliegue no es el primario y el historial es largo, sustituye los
mensajes antiguos por un resumen estructurado; los últimos turnos van literales.

Variables (en docker-compose.yml, con valores por defecto):
  HANDOFF_ENABLED, HANDOFF_PRIMARY_MODEL, HANDOFF_SUMMARY_MODEL,
  HANDOFF_THRESHOLD_CHARS, HANDOFF_KEEP_LAST
"""
import json
import logging
import os

import litellm
from litellm.integrations.custom_logger import CustomLogger

logger = logging.getLogger("handoff_hook")

ENABLED = os.getenv("HANDOFF_ENABLED", "true").lower() == "true"
# Modelos de contexto grande que no necesitan resumen (lista separada por comas).
# Groq NO va aquí: su límite de 8000 TPM hace útil resumir.
PRIMARIES = [m.strip() for m in os.getenv("HANDOFF_PRIMARY_MODELS", "github_copilot/claude-sonnet-5.5").split(",") if m.strip()]
SUMMARY_MODEL = os.getenv("HANDOFF_SUMMARY_MODEL", "nvidia_nim/nvidia/nemotron-3.5-lightning-30b-a3b")
THRESHOLD_CHARS = int(os.getenv("HANDOFF_THRESHOLD_CHARS", "24000"))
KEEP_LAST = int(os.getenv("HANDOFF_KEEP_LAST", "6"))

SUMMARY_PROMPT = """Resume esta conversación para que otro modelo continúe la tarea.
Reglas:
- Conserva EXACTOS: rutas de archivo, comandos, nombres de funciones, IDs de herramientas, mensajes de error completos.
- Incluye: objetivo, decisiones tomadas, estado actual, archivos tocados, pasos pendientes, resultados de herramientas que siguen vigentes.
- Descarta: razonamiento, saludos, repeticiones, pasos ya cerrados.
- Estilo telegráfico, frases cortas, sin abreviaturas inventadas.
- Máximo 1500 palabras."""


def _chars(msgs):
    total = 0
    for m in msgs:
        total += len(str(m.get("content") or ""))
        total += len(json.dumps(m.get("tool_calls") or [], ensure_ascii=False))
    return total


def _is_internal(kwargs):
    meta = kwargs.get("metadata") or {}
    lp_meta = (kwargs.get("litellm_params") or {}).get("metadata") or {}
    return bool(meta.get("handoff_internal") or lp_meta.get("handoff_internal"))


class HandoffHook(CustomLogger):
    async def async_pre_call_deployment_hook(self, kwargs, call_type=None):
        try:
            msgs = kwargs.get("messages")
            if not ENABLED or not msgs or _is_internal(kwargs):
                return kwargs
            model = str(kwargs.get("model", ""))
            if any(p in model for p in PRIMARIES):
                return kwargs
            before = _chars(msgs)
            if before < THRESHOLD_CHARS:
                return kwargs

            system = [m for m in msgs if m.get("role") == "system"]
            rest = [m for m in msgs if m.get("role") != "system"]
            if len(rest) <= KEEP_LAST:
                return kwargs

            split = len(rest) - KEEP_LAST
            # No dejar un "tool" huérfano al inicio de los turnos literales.
            while split < len(rest) and rest[split].get("role") == "tool":
                split += 1
            older, recent = rest[:split], rest[split:]
            if not older:
                return kwargs

            resp = await litellm.acompletion(
                model=SUMMARY_MODEL,
                messages=[
                    {"role": "system", "content": SUMMARY_PROMPT},
                    {"role": "user", "content": json.dumps(older, ensure_ascii=False)},
                ],
                max_tokens=2000,
                metadata={"handoff_internal": True},
            )
            summary = resp.choices[0].message.content or ""
            new_msgs = system + [
                {"role": "system", "content": "Resumen del contexto previo:\n" + summary}
            ] + recent
            kwargs["messages"] = new_msgs
            logger.info(
                "HANDOFF model=%s chars %d -> %d (older=%d msgs, literal=%d msgs)",
                model, before, _chars(new_msgs), len(older), len(recent),
            )
            print("HANDOFF model=%s chars %d -> %d (older=%d, literal=%d)" % (
                model, before, _chars(new_msgs), len(older), len(recent)), flush=True)
        except Exception as exc:  # no bloquear la petición si el resumen falla
            logger.warning("HANDOFF skipped: %s", exc)
            print("HANDOFF error: %r" % (exc,), flush=True)
        return kwargs


handoff = HandoffHook()
