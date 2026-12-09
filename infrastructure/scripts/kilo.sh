#!/usr/bin/env bash
# Lanza Kilo con la clave virtual del gateway (solo KILO_LITELLM_KEY; el master key no entra).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="$ROOT/infrastructure/.env"
KEY=$(grep '^KILO_LITELLM_KEY=' "$ENV_FILE" | cut -d= -f2-)
[ -n "$KEY" ] || { echo "KILO_LITELLM_KEY no definida en $ENV_FILE. Ejecuta infrastructure/scripts/setup.sh" >&2; exit 1; }
KILO_BIN="$(command -v kilo || true)"
[ -n "$KILO_BIN" ] || KILO_BIN="$HOME/.npm-global/bin/kilo"
[ -x "$KILO_BIN" ] || { echo "Kilo no está instalado. Ejecuta: npm install -g @kilocode/cli" >&2; exit 1; }
export KILO_LITELLM_KEY="$KEY"
export KILO_TELEMETRY_LEVEL=off
exec "$KILO_BIN" "$@"
