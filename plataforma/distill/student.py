#!/usr/bin/env python3
"""El alumno de skill-distill, aislado. Ver README.md en esta carpeta.

  student.py run           lo llama ai.sh: un agente en su contenedor sobre $WORKSPACE
  student.py check EXAMEN  para checks.sh: examen oculto sobre $WORKSPACE, sin red

El agente puede escribir cualquier cosa en la carpeta, y skill-distill ejecuta después «git» ahí
en tu máquina. Por eso .git se guarda antes y se restaura al terminar.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ai  # noqa: E402


def restore_git(workspace, backup):
    """Deja el .git de antes y borra los que haya creado el agente: sus hooks y su configuración ejecutan órdenes."""
    for path in [workspace / ".git", *(p for p in workspace.rglob(".git") if p.parent != workspace)]:
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
    if backup.is_dir():
        shutil.copytree(backup, workspace / ".git", symlinks=True)


def to_claude(events, prompt):
    """Eventos de «kilo run --format json» al formato de Claude Code, que extract_session.py ya lee."""
    def line(role, block):
        return {"type": role, "message": {"role": role, "content": block}}

    rows = [line("user", prompt)]
    for text in events:
        try:
            event = json.loads(text)
            part = event["part"]
        except (ValueError, KeyError, TypeError):
            continue
        if event["type"] == "text":
            rows.append(line("assistant", [{"type": "text", "text": part.get("text", "")}]))
        elif event["type"] == "tool_use":
            state = part.get("state") or {}
            rows.append(line("assistant", [{"type": "tool_use", "name": part.get("tool"), "input": state.get("input")}]))
            rows.append(line("user", [{"type": "tool_result", "content": str(state.get("output") or state.get("error") or ""),
                                       "is_error": state.get("status") == "error"}]))
    return rows


def config(directory, model):
    cfg = ai.kilo_config()
    if model:
        if model not in ai.MODELS:
            sys.exit(f"Modelo no permitido para los agentes: {model}. Usa uno de: {', '.join(ai.MODELS)}")
        cfg["model"] = f"litellm/{model}"
        for agent in cfg.get("agent", {}).values():
            agent["model"] = cfg["model"]
    (directory / "kilo").mkdir(parents=True, exist_ok=True)
    (directory / "kilo" / "kilo.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    # Sin guia-codigo.md: la única ayuda que se mide es la skill que escribe el profesor.
    brevity = (ai.CODE.parent / "config" / "instrucciones-brevedad.md").read_text(encoding="utf-8")
    (directory / "instrucciones.md").write_text(brevity + ai.SAVE_CONTEXT, encoding="utf-8")


def run():
    workspace, trace = Path(os.environ["WORKSPACE"]).resolve(), Path(os.environ["TRACE_DIR"]).resolve()
    prompt = Path(os.environ["PROMPT_FILE"]).read_text(encoding="utf-8")
    config(trace / "config", os.environ.get("MODEL", ""))
    ai.prepare()
    backup, container = trace / "git-original", f"ai-distill-{os.getpid()}"
    if (workspace / ".git").is_dir():
        shutil.copytree(workspace / ".git", backup, symlinks=True)

    def stop(*_):
        raise TimeoutError
    signal.signal(signal.SIGALRM, stop)
    signal.signal(signal.SIGTERM, stop)

    command = [*ai.compose("run", "--rm", "-T", "--name", container),
               "-v", f"{workspace}:/work", "-v", f"{trace / 'config'}:/etc/ai-config:ro",
               "agente", "kilo", "run", "--agent", "coordinator", "--auto", "--format", "json", prompt]
    events, code = [], 124
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True, errors="replace")
        for text in process.stdout:
            events.append(text)
            for row in to_claude([text], "")[1:]:
                block = row["message"]["content"][0]
                if block["type"] != "tool_result":
                    print(ai.clean(f"{block.get('name', 'agente')}: {block.get('text') or json.dumps(block.get('input'))}")[:300], flush=True)
        code = process.wait()
    except TimeoutError:
        print("Tiempo del agente agotado", flush=True)
    finally:
        subprocess.run(["docker", "rm", "-f", container], capture_output=True)
        restore_git(workspace, backup)
        (trace / "session.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in to_claude(events, prompt)), encoding="utf-8")
    return code


def check(exam):
    workspace = Path(os.environ["WORKSPACE"]).resolve()
    return subprocess.run(["docker", "run", "--rm", "--network", "none", "--memory", "2g", "--pids-limit", "512",
                           "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
                           "-v", f"{workspace}:/work:ro", "-v", f"{Path(exam).resolve()}:/examen:ro", "-w", "/work",
                           "-e", "PYTHONDONTWRITEBYTECODE=1", ai.IMAGE, "sh", "-c", ai.EXAM_COMMAND], timeout=600).returncode


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        sys.exit(run())
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        sys.exit(check(sys.argv[2]))
    sys.exit(__doc__)
