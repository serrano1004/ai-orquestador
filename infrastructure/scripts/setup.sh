#!/usr/bin/env bash
# Instalación guiada: .env, contenedores, modelos, clave de Kilo y skills. Idempotente.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
INFRA="$ROOT/infrastructure"; ENV="$INFRA/.env"
say() { printf '\n== %s\n' "$*"; }
need() { command -v "$1" >/dev/null || { echo "Falta '$1'. $2" >&2; exit 1; }; }
need docker "Instala Docker y Docker Compose." ; need python3 "Instala Python 3." ; need curl "Instala curl."
docker compose version >/dev/null 2>&1 || { echo "Falta 'docker compose'." >&2; exit 1; }
getv() { grep -E "^$1=" "$ENV" 2>/dev/null | head -1 | cut -d= -f2- || true; }
setv() { grep -q "^$1=" "$ENV" && sed -i "s|^$1=.*|$1=$2|" "$ENV" || echo "$1=$2" >> "$ENV"; }
rand() { python3 -c 'import secrets;print(secrets.token_urlsafe(32))'; }

say "1/4 Fichero .env"
[ -f "$ENV" ] || { cp "$INFRA/.env.example" "$ENV"; chmod 600 "$ENV"; }
[ -n "$(getv LITELLM_MASTER_KEY)" ] || setv LITELLM_MASTER_KEY "sk-$(rand)"
[ -n "$(getv LITELLM_SALT_KEY)" ]   || setv LITELLM_SALT_KEY "$(rand)"
[ -n "$(getv POSTGRES_PASSWORD)" ]  || setv POSTGRES_PASSWORD "$(rand)"
[ -n "$(getv LITELLM_PORT)" ]       || setv LITELLM_PORT 4000
PORT="$(getv LITELLM_PORT)"
echo "Claves del gateway generadas. Las de proveedores se rellenan a mano en $ENV (todas opcionales, pero necesitas al menos una)."
for k in NVIDIA_API_KEY GROQ_API_KEY CLOUDFLARE_API_KEY; do [ -n "$(getv $k)" ] && echo "  ok  $k" || echo "  --  $k (vacía)"; done

say "2/4 Contenedores"
( cd "$INFRA" && docker compose up -d )
for i in $(seq 1 40); do
  curl -fsS "http://127.0.0.1:$PORT/health/liveliness" >/dev/null 2>&1 && break; sleep 3
  [ "$i" = 40 ] && { echo "El gateway no arrancó. Mira: docker compose logs litellm" >&2; exit 1; }
done
echo "Gateway activo en 127.0.0.1:$PORT"

say "3/4 Clave virtual para Kilo"
if [ -z "$(getv KILO_LITELLM_KEY)" ]; then
  K=$(curl -fsS "http://127.0.0.1:$PORT/key/generate" -H "Authorization: Bearer $(getv LITELLM_MASTER_KEY)" \
      -H 'Content-Type: application/json' -d '{"key_alias":"kilo","models":["all-proxy-models"],"max_budget":10}' \
      | python3 -c 'import sys,json;print(json.load(sys.stdin)["key"])')
  setv KILO_LITELLM_KEY "$K"; echo "Clave creada con presupuesto máximo de 10 USD (cámbialo en LiteLLM si quieres)."
else echo "Ya existe."; fi

say "4/4 Skills de terceros"
bash "$INFRA/scripts/install-skills.sh"
echo; echo "Listo. Siguiente: copia config/kilo.example.json a ~/.config/kilo/kilo.json y prueba:"
echo "  $INFRA/scripts/kilo.sh run -m litellm/code \"hola\""
