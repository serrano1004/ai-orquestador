# How to use ub-mode to improve code quality

[ub-mode](https://github.com/unclebob/ub-mode) is a skill by Robert C. Martin (MIT) with engineering rules: tests before code, one decision in one place, test the behavior and not the implementation, small commits. It is installed with `infrastructure/scripts/install-skills.sh`.

## Activate it in a task

Start the message with `/ub-mode`, and tell the coordinator where the tools are:

```bash
infrastructure/scripts/kilo.sh run --auto --agent coordinator --dir "$PWD/projects/mi-proyecto" \
  "/ub-mode Lee BRIEF.md e impleméntalo. Delega en developer y tester. Las herramientas de calidad están en $PWD/skills/ub-tools/ (crapper, dryer y mutator, cada una con su .venv/bin/<nombre>). No hagas push ni borres ficheros."
```

The `SKILL.md` says "use the crapper tool" and gives no path, so **you must tell them where the tools are**. In our test it worked because we gave them the path.

## The three tools

Run them from the project root, with the full path:

```bash
T=~/ruta/a/ai-orquestador/skills/ub-tools
$T/crapper/.venv/bin/crapper --no-coverage     # complejidad por función
$T/dryer/.venv/bin/dryer                       # código duplicado
$T/mutator/.venv/bin/mutator --no-coverage precio.py   # un fichero cada vez
```

| Tool | What it measures | Threshold ub-mode asks for |
|---|---|---|
| `crapper` | Complexity and coverage per function (CRAP) | less than 10 |
| `dryer` | Structural duplication | similarity less than 0.8 |
| `mutator` | Changes the code and checks that the tests detect it | kill the mutants that survive |

They write in the project folder: `.metrics/` (always) and `target/` (mutator).

## Things to know

- **`dryer` does not read `.js`.** Only `.ts`, `.tsx`, `.py`, `.java`, `.go`, `.rs`, `.swift` and Clojure. In a plain JavaScript project it will say "No source files to analyze". This is a limit of the tool, not an installation failure.
- **`mutator` needs `coverage` in the project's `.venv`.** If it cannot find it, it marks everything as "UNCOVERED" and runs no tests: this happened with 8 mutants. Create a `.venv` in the project and install `coverage` (`uv venv .venv && uv pip install -p .venv/bin/python coverage`) and they run and are scored normally (8 of 8 killed in our test). With `--no-coverage` they also run, but the check of which lines the tests cover is skipped.
- **`crapper` without coverage** gives only the complexity. The CRAP score needs real coverage.
- **The tools need `uv`.** If you do not have it, the installer warns you and skips only the tools. Install it with `pip install --user uv` and run the script again.
- The tools pin `tree-sitter-language-pack==1.29.0` because they fail at startup with the current version (2.1.0). Their authors have been notified: [crapper#58](https://github.com/unclebob/crapper/issues/58), [dryer#37](https://github.com/unclebob/dryer/issues/37), [mutator#56](https://github.com/unclebob/mutator/issues/56).

## Risks with `--auto`

The `SKILL.md` asks to push at the end and talks about cleaning the disk. The `deny` rules in the example configuration block `git push`, `rm -rf`, `git clean`, `git reset --hard`, `git branch -D` and `git worktree remove`. We verified that they work inside the `developer` subagent. **They do not cover an interpreter**, so they do not replace your review.

The tools are third-party code that runs on your project, and they download packages from PyPI when installed. The commits are pinned in the script.

## What is not tested

- A single run with a Python project of about 25 lines. There is no test with JavaScript or with large projects.
- `mutator` in projects with hundreds of functions (the documentation warns that the first run is slow). With coverage it was tested, on the small project.
- Whether ub-mode improves code quality compared with not using it: we have not measured it.
