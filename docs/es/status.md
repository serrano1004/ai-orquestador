# Estado del proyecto

Última revisión: 2026-12-09. Cada punto es **verificado** (prueba ejecutada) o **pendiente**. Estas afirmaciones caducan: mira la fecha.

## Verificado
- Gateway con respaldo y traspaso, probados en contenedor aislado (2026-11-24).
- Instalador `setup.sh` de principio a fin en una copia aislada (2026-12-09).
- El `coordinator` delegó en architect, tester, developer y reviewer (2026-11-24).
- Los alias `code`, `review`, `fast`, `nvidia-ultra`, `nvidia-nemotron` y `cf-gpt-oss` responden en una instalación limpia con claves reales (2026-12-09).

- Las reglas `deny` (push, borrado, reset) bloquean bajo `--auto`, también en el subagente `developer` (2026-12-09).
- `ub-mode` y sus tres herramientas se instalan con el script y funcionan en un proyecto Python pequeño (2026-12-09). Una sola prueba.

## Pendiente o no verificado
- `ub-mode` con proyectos en JavaScript (`dryer` no lee `.js`) o de tamaño real.
- Que los agentes encuentren las herramientas de ub-mode sin que se les indique la ruta.
- `doc-coauthoring` queda fuera por no tener licencia declarada. Si se confirma una, se puede reincorporar.
- Extensión de Kilo en VS Code (Remote-WSL) y su telemetría.
- Contexto de 1M de `nvidia-ultra`.
- Imágenes con `nvidia-vl`.
- Cada cadena de respaldo de producción con su primario roto.
- El resumen de traspaso con `nvidia-nemotron` en una sesión larga.
- Que `architect` y `reviewer` usen `litellm/review` en una llamada real.
- El sandbox de Kilo.
- El instalador en un sistema sin Copilot conectado.
- Los términos de uso de los proveedores para este tipo de uso.
- La documentación en inglés ha sido traducida y no la ha revisado un hablante nativo.
