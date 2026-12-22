#!/usr/bin/env python3
"""Banco de tareas con examen oculto: mide qué aciertan los agentes a la primera.

Uso:  python3 evals.py ETIQUETA [tarea ...]     (ETIQUETA: «base», «con-guia»...)
Cada tarea es evals/<tarea>/ con encargo.md, test_examen.py y, opcional, semilla/ (ficheros de partida).
Resultados en projects/.ai/evals/ETIQUETA.json. Repetir la orden salta las tareas ya hechas.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

import ai

EVALS = Path(__file__).resolve().parent / os.environ.get("EVALS_DIR", "evals")
# Sin pytest.ini ni pruebas propias, la comprobación visible no debe fallar: la nota la pone el examen.
CHECK = "python3 -m pytest -q -p no:cacheprovider; c=$?; [ $c -eq 0 ] || [ $c -eq 5 ]"


def run_task(task, tag):
    source, name = EVALS / task, f"eval-{tag}-{task}"
    job_id = ai.create(name, (source / "encargo.md").read_text(encoding="utf-8"), CHECK, 1)
    for seed in (source / "semilla").glob("*"):
        shutil.copy(seed, ai.PROJECTS / name / seed.name)
    exam = ai.STATE / "examenes" / name
    exam.mkdir(parents=True, exist_ok=True)
    shutil.copy(source / "test_examen.py", exam / "test_examen.py")
    start = time.time()
    status = ai.run(job_id)
    return {"estado": status, "segundos": round(time.time() - start), "trabajo": job_id}


def main(argv):
    if not argv:
        sys.exit(__doc__)
    tag, chosen = argv[0], argv[1:]
    tasks = chosen or sorted(p.name for p in EVALS.iterdir() if (p / "encargo.md").is_file())
    out = ai.STATE / "evals" / f"{tag}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    results = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for task in tasks:
        if task not in results:
            results[task] = run_task(task, tag)
            out.write_text(json.dumps(results, indent=2), encoding="utf-8")
        r = results[task]
        print(f"{task:16} {r['estado']:15} {r['segundos']:4} s  (ai ver {r['trabajo']})", flush=True)
    passed = sum(r["estado"] == "ok" for r in results.values())
    print(f"{tag}: {passed}/{len(results)} a la primera")


if __name__ == "__main__":
    main(sys.argv[1:])
