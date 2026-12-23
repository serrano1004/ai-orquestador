# Estado del proyecto

Última revisión: 2026-12-23. Cada punto es **verificado** (prueba ejecutada) o **pendiente**. Estas afirmaciones caducan: mira la fecha.

## Verificado
- Gateway con respaldo y traspaso, probados en contenedor aislado (2026-11-24).
- Instalador `setup.sh` de principio a fin en una copia aislada (2026-12-09).
- El `coordinator` delegó en architect, tester, developer y reviewer (2026-11-24).
- Los alias `code`, `review`, `fast`, `nvidia-ultra`, `nvidia-nemotron` y `cf-gpt-oss` responden en una instalación limpia con claves reales (2026-12-09).

- Las reglas `deny` (push, borrado, reset) bloquean bajo `--auto`, también en el subagente `developer` (2026-12-09).
- `ub-mode` y sus tres herramientas se instalan con el script y funcionan en un proyecto Python pequeño (2026-12-09). Una sola prueba.

- La plataforma construye un encargo en un contenedor aislado, comprueba el resultado y reintenta (2026-12-22).
- El banco de tareas con examen oculto (`plataforma/evals.py`) funciona (2026-12-22).
- Los modelos `:free` de OpenRouter responden y usan herramientas (2026-12-22).
- El camino de respaldo de pago, probado poniendo un modelo gratuito en su lugar (2026-12-22).
- El gateway llega a Ollama desde su contenedor (2026-12-23).

## Pendiente o no verificado
- Que la plataforma reparta trabajo entre subagentes: en las tareas pequeñas probadas, el coordinador lo hizo él solo.
- Que `guia-codigo.md` mejore los aciertos: solo medido con 6 tareas, en medición con más.
- Que el enrutado de `smart` acierte con el tipo de tarea.
- Los modelos de pago (sin claves) y un trabajo completo con el modelo local.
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
- Los términos de uso de los proveedores para este tipo de uso.
- La documentación en inglés ha sido traducida y no la ha revisado un hablante nativo.
