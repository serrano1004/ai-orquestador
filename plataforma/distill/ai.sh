#!/usr/bin/env bash
# Adaptador de skill-distill: el alumno es un agente de la plataforma, dentro de su contenedor aislado.
# Variables que pone distill.py: WORKSPACE, PROMPT_FILE, MODEL (alias del gateway; vacío: enrutado normal) y TRACE_DIR.
# «exec»: la alarma de tiempo de distill.py llega al proceso que sabe parar el contenedor.
exec python3 "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/student.py" run
