#!/usr/bin/env bash
# Instala las skills de terceros a una versión fija y enlaza las activas.
# Es idempotente. Nada de esto se sube al repositorio (ver .gitignore).
set -euo pipefail
cd "$(dirname "$0")/../../skills"

clone() { # url dir commit
  [ -d "$2/.git" ] || git clone -q "$1" "$2"
  git -C "$2" fetch -q --all && git -C "$2" checkout -q "$3"
}

clone https://github.com/anthropics/skills.git anthropics e4bb5d9
clone https://github.com/obra/superpowers.git superpowers 22f0b46
clone https://github.com/unclebob/ub-mode.git ub-mode 3da62bf3fcfd2034de41f30d920d2739e566171f

mkdir -p active && cd active
for s in brainstorming writing-plans executing-plans test-driven-development systematic-debugging \
         verification-before-completion requesting-code-review receiving-code-review \
         subagent-driven-development dispatching-parallel-agents finishing-a-development-branch; do
  ln -sfn "../superpowers/skills/$s" "$s"; done
# doc-coauthoring queda fuera: el repositorio no declara su licencia (ver THIRD_PARTY.md).
for s in frontend-design webapp-testing; do ln -sfn "../anthropics/skills/$s" "$s"; done
for s in architecture-decisions security-audit-local project-docs; do ln -sfn "../custom/$s" "$s"; done
ln -sfn ../ub-mode ub-mode
cd ..
echo "Skills instaladas: $(ls active | wc -l)"

# Herramientas de calidad de ub-mode (opcionales). Se instalan JUNTAS: mutator busca ../crapper.
# Se usa uv porque 'python3 -m venv' exige el paquete python3-venv (y sudo) en Debian/Ubuntu.
if [ "${SKIP_UB_TOOLS:-0}" = "1" ]; then echo "ub-tools omitidas (SKIP_UB_TOOLS=1)"; exit 0; fi
if ! command -v uv >/dev/null 2>&1; then
  echo "AVISO: falta 'uv'; no se instalan las herramientas de ub-mode (crapper, dryer, mutator)."
  echo "       Instálalo con:  pipx install uv   o   pip install --user uv"
  echo "       y repite este script. Las skills ya instaladas siguen funcionando."
  exit 0
fi
mkdir -p ub-tools && cd ub-tools
ubtool() { # nombre commit
  clone "https://github.com/unclebob/$1.git" "$1" "$2"
  [ -x "$1/.venv/bin/python" ] || uv venv -q "$1/.venv"
  # tree-sitter-language-pack: 0.x y 2.x no tienen download(), que las tres herramientas usan.
  uv pip install -q -p "$1/.venv/bin/python" -e "$1" 'tree-sitter-language-pack==1.29.0'
}
ubtool crapper fdd0c01387e4211c74b23c2cdd11c06d90883838
ubtool dryer   ad371d460854b937039410d2c3889a4da94a753a
ubtool mutator 264dc965fa79b60942018143e7e323b517635a69
echo "ub-tools instaladas en skills/ub-tools/ (crapper, dryer, mutator)"
