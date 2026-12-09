# Cómo usar ub-mode para mejorar la calidad del código

[ub-mode](https://github.com/unclebob/ub-mode) es una skill de Robert C. Martin (MIT) con reglas de ingeniería: tests antes del código, una decisión en un solo sitio, probar el comportamiento y no la implementación, commits pequeños. Se instala con `infrastructure/scripts/install-skills.sh`.

## Activarla en una tarea

Empieza el mensaje con `/ub-mode`, y dile al coordinador dónde están las herramientas:

```bash
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD/projects/mi-proyecto" \
  "/ub-mode Lee BRIEF.md e impleméntalo. Delega en developer y tester. Las herramientas de calidad están en $PWD/skills/ub-tools/ (crapper, dryer y mutator, cada una con su .venv/bin/<nombre>). No hagas push ni borres ficheros."
```

El `SKILL.md` dice "usa la herramienta crapper" sin indicar ninguna ruta, así que **hay que decirles dónde están**. En la prueba que hicimos funcionó porque se la dimos.

## Las tres herramientas

Ejecútalas desde la raíz del proyecto, con la ruta completa:

```bash
T=~/ruta/a/ai-orquestador/skills/ub-tools
$T/crapper/.venv/bin/crapper --no-coverage     # complejidad por función
$T/dryer/.venv/bin/dryer                       # código duplicado
$T/mutator/.venv/bin/mutator precio.py         # un fichero cada vez (necesita coverage en el .venv del proyecto)
```

| Herramienta | Qué mide | Umbral que pide ub-mode |
|---|---|---|
| `crapper` | Complejidad y cobertura por función (CRAP) | menor que 10 |
| `dryer` | Duplicación estructural | similitud menor que 0,8 |
| `mutator` | Cambia el código y comprueba que los tests lo detectan | matar los mutantes que sobreviven |

Escriben en la carpeta del proyecto: `.metrics/` (siempre) y `target/` (mutator).

## Cosas que conviene saber

- **`dryer` no lee `.js`.** Solo `.ts`, `.tsx`, `.py`, `.java`, `.go`, `.rs`, `.swift` y Clojure. En un proyecto en JavaScript simple dirá "No source files to analyze". Es un límite de la herramienta, no un fallo de la instalación.
- **`mutator` necesita `coverage` en el `.venv` del proyecto.** Si no lo encuentra, marca todo como "UNCOVERED" y no ejecuta ningún test: nos pasó con 8 mutantes. Crea un `.venv` en el proyecto e instala `coverage` (`uv venv .venv && uv pip install -p .venv/bin/python coverage`) y se ejecutan y puntúan con normalidad (8 de 8 matados en nuestra prueba). Con `--no-coverage` también se ejecutan, pero salta la comprobación de qué líneas cubren los tests.
- **`crapper` sin cobertura** da solo la complejidad. La puntuación CRAP necesita cobertura real.
- **Las herramientas necesitan `uv`.** Si no lo tienes, el instalador te avisa y omite solo las herramientas. Instálalo con `pip install --user uv` y repite el script.
- Las herramientas fijan `tree-sitter-language-pack==1.29.0` porque con la versión actual (2.1.0) fallan al arrancar. Está avisado a sus autores: [crapper#58](https://github.com/unclebob/crapper/issues/58), [dryer#37](https://github.com/unclebob/dryer/issues/37), [mutator#56](https://github.com/unclebob/mutator/issues/56).

## Riesgos con `--auto`

El `SKILL.md` pide hacer push al final y habla de limpiar el disco. Las reglas `deny` de la configuración de ejemplo bloquean `git push`, `rm -rf`, `git clean`, `git reset --hard`, `git branch -D` y `git worktree remove`. Verificamos que funcionan dentro del subagente `developer`. **No cubren un intérprete**, así que no sustituyen tu revisión.

Las herramientas son código de terceros que se ejecuta sobre tu proyecto, y descargan paquetes de PyPI al instalarse. Los commits están fijados en el script.

## Qué no está probado

- Una sola ejecución con un proyecto Python de unas 25 líneas. No hay prueba con JavaScript ni con proyectos grandes.
- `mutator` en proyectos con cientos de funciones (la documentación avisa de que la primera ejecución es lenta). Con cobertura sí se probó, en el proyecto pequeño.
- Si ub-mode mejora la calidad del código frente a no usarlo: no lo hemos medido.
