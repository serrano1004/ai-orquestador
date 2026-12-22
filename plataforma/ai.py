#!/usr/bin/env python3
"""Plataforma AI: encargos a los agentes, con comprobación y reintentos.

Cada encargo trabaja en `projects/<nombre>` dentro de un contenedor sin internet
que solo ve esa carpeta. Quien decide si está bien no es el agente: es el
ejecutor, que corre el comando de comprobación en otro contenedor, sin red ni
claves, y devuelve el error al agente hasta que pasa o se agotan los intentos.
"""
import argparse
import fcntl
import hashlib
import json
import os
import re
import signal
import sqlite3
import stat
import subprocess
import sys
import time
from pathlib import Path

CODE = Path(__file__).resolve().parent
AI_HOME = Path(os.environ.get("AI_HOME", Path.home() / "AI"))
PROJECTS = AI_HOME / "projects"
STATE = PROJECTS / ".ai"
ENV_FILE = AI_HOME / "infrastructure" / ".env"  # lo lee Docker Compose, este programa no
IMAGE = "ai-agente:1"
NETWORK = "ai-agentes"
GATEWAY = os.environ.get("AI_GATEWAY_CONTAINER", "ai-infra-litellm-1")
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
DEFAULT_CHECK = "python3 -m pytest -q"
AGENT_TIMEOUT = 20 * 60
CHECK_TIMEOUT = 5 * 60
# Solo modelos gratuitos: es la lista que ve el agente.
MODELS = ("smart", "code", "review", "design", "fast", "nvidia-nemotron", "nvidia-ultra")
FINISHED = ("ok", "necesita_ayuda", "parado")


class Error(Exception):
    pass


# --- registro de trabajos ----------------------------------------------------

def db():
    STATE.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(STATE / "jobs.db", timeout=30)
    con.row_factory = sqlite3.Row
    con.execute(
        "CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, name TEXT, prompt TEXT,"
        " check_cmd TEXT, status TEXT, attempts INTEGER DEFAULT 0, max_attempts INTEGER,"
        " note TEXT DEFAULT '', pid INTEGER, created REAL, updated REAL)")
    return con


def update(job_id, **fields):
    fields["updated"] = time.time()
    columns = ", ".join(f"{k} = ?" for k in fields)
    with db() as con:
        con.execute(f"UPDATE jobs SET {columns} WHERE id = ?", (*fields.values(), job_id))


def alive(pid):
    if not pid:
        return False
    try:
        return b"ai.py" in Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return False


def get(job_id):
    with db() as con:
        row = con.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if not row:
        raise Error(f"No existe el trabajo {job_id}")
    job = dict(row)
    if job["status"] not in FINISHED and job["pid"] and not alive(job["pid"]):
        job.update(status="necesita_ayuda", note="El ejecutor se cortó (¿reinicio?). Usa «reanudar».")
        update(job_id, status=job["status"], note=job["note"])
    return job


def jobs():
    with db() as con:
        ids = [r["id"] for r in con.execute("SELECT id FROM jobs ORDER BY id DESC")]
    return [get(i) for i in ids]


def create(name, prompt, check=DEFAULT_CHECK, max_attempts=4):
    name, prompt, check = name.strip(), prompt.strip(), (check or "").strip() or DEFAULT_CHECK
    if not NAME.fullmatch(name):
        raise Error("Nombre: minúsculas, números y guiones (40 como mucho)")
    if not prompt:
        raise Error("Falta describir el encargo")
    if not 1 <= int(max_attempts) <= 10:
        raise Error("Los intentos van de 1 a 10")
    with db() as con:
        known = con.execute("SELECT 1 FROM jobs WHERE name = ?", (name,)).fetchone()
        busy = con.execute(
            f"SELECT 1 FROM jobs WHERE name = ? AND status NOT IN ({','.join('?' * len(FINISHED))})",
            (name, *FINISHED)).fetchone()
        # Nunca se monta una carpeta que no haya creado la plataforma.
        if (PROJECTS / name).exists() and not known:
            raise Error(f"projects/{name} ya existe y no es de la plataforma: elige otro nombre")
        if busy:
            raise Error(f"Ya hay un trabajo en marcha para {name}")
        (PROJECTS / name).mkdir(parents=True, exist_ok=True)
        cursor = con.execute(
            "INSERT INTO jobs (name, prompt, check_cmd, status, max_attempts, created, updated)"
            " VALUES (?, ?, ?, 'en_cola', ?, ?, ?)",
            (name, prompt, check, int(max_attempts), time.time(), time.time()))
        return cursor.lastrowid


def job_dir(job_id):
    path = STATE / "jobs" / str(job_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


def start(job_id):
    """Lanza el ejecutor en segundo plano, en su propio grupo de procesos."""
    get(job_id)
    update(job_id, status="en_cola", note="", pid=None)
    with open(job_dir(job_id) / "ejecutor.log", "a") as log:
        process = subprocess.Popen(
            [sys.executable, str(CODE / "ai.py"), "run", str(job_id)],
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True, env=os.environ)
    update(job_id, pid=process.pid)


def stop(job_id):
    job = get(job_id)
    if job["status"] in FINISHED:
        raise Error("Ese trabajo ya terminó")
    update(job_id, status="parado", note="Parado a mano")
    if alive(job["pid"]):
        os.killpg(job["pid"], signal.SIGTERM)
    for container in (f"ai-job-{job_id}", f"ai-check-{job_id}"):
        subprocess.run(["docker", "rm", "-f", container], capture_output=True)


def resume(job_id):
    job = get(job_id)
    if job["status"] not in FINISHED:
        raise Error("Ese trabajo sigue en marcha")
    update(job_id, attempts=0)
    start(job_id)


def latest(job_id, prefix):
    """El registro más reciente. Por fecha: al reanudar, la numeración vuelve a empezar."""
    return max(job_dir(job_id).glob(f"{prefix}-*.log"), key=lambda p: p.stat().st_mtime_ns, default=None)


def log_tail(job_id, limit=20000):
    log = latest(job_id, "intento")
    if not log:
        return ""
    with open(log, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - limit))
        return clean(f.read().decode("utf-8", "replace"))


def clean(text):
    """Lo que escribe un agente no debe poder dar órdenes a la terminal: fuera colores, OSC y controles."""
    return re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1b\[[0-9;?]*[ -/]*[@-~]|[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", text)


# --- contenedores ------------------------------------------------------------

def sh(*args, timeout=None, check=True):
    result = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout)
    if check and result.returncode:
        raise Error(f"{' '.join(args[:3])}…: {(result.stderr or result.stdout)[-600:]}")
    return result


def compose(*args):
    return ["docker", "compose", "-f", str(CODE / "compose.yml"), "--env-file", str(ENV_FILE), *args]


def prepare():
    # Sin la clave de los agentes no se arranca: mejor decirlo que gastar intentos.
    ready = sh(*compose("config", "-q"), check=False)
    if ready.returncode:
        raise Error(ready.stderr.strip()[-300:])
    if sh("docker", "image", "inspect", IMAGE, check=False).returncode:
        sh("docker", "build", "-t", IMAGE, str(CODE))
    if sh("docker", "network", "inspect", NETWORK, check=False).returncode:
        sh("docker", "network", "create", "--internal", NETWORK)
    # El gateway se une a la red de los agentes; el resto de la pila queda fuera de su alcance.
    joined = sh("docker", "network", "connect", "--alias", "litellm", NETWORK, GATEWAY, check=False)
    if joined.returncode and "already exists" not in joined.stderr:
        raise Error(f"El gateway no está en marcha ({GATEWAY}): {joined.stderr.strip()}")


# Además de config/instrucciones-brevedad.md: cuanto menos se escriba y se lea, menos pesa el historial
# que hay que reenviar en cada petición y al cambiar de modelo.
SAVE_CONTEXT = """
## Ahorro de contexto
- Antes de escribir código: ¿hace falta? ¿ya existe en el proyecto? ¿lo hace la biblioteca estándar? Lo mínimo que funcione.
- Lee solo lo que necesites; no vuelvas a leer lo que no ha cambiado ni imprimas ficheros enteros.
- Recorta las salidas largas (por ejemplo, `pytest -q`).
- AVANCE.md: 30 líneas como mucho. Reescríbelo, no lo alargues.
- A cada subagente, el contexto justo: objetivo, ficheros y criterio de éxito.
"""


def kilo_config():
    """La configuración de los agentes, apuntando al gateway y solo con modelos gratuitos."""
    base = json.loads((CODE.parent / "config" / "kilo.example.json").read_text(encoding="utf-8"))
    provider = base["provider"]["litellm"]
    provider["options"]["baseURL"] = "http://litellm:4000/v1"
    provider["models"] = {k: v for k, v in provider["models"].items() if k in MODELS}
    for key in ("skills", "mcp", "plugin"):
        base.pop(key, None)
    base["instructions"] = ["/etc/ai-config/instrucciones.md"]
    coordinator = base["agent"]["coordinator"]
    coordinator["prompt"] = (
        "Eres el coordinador. Descompón el encargo y delega: código en developer, pruebas en tester, "
        "revisión en reviewer. Cada subagente solo sabe lo que tú le cuentes: dale el contexto. Trabaja solo dentro de la carpeta actual. No hay internet: usa la "
        "biblioteca estándar y lo ya instalado. No preguntes: decide y sigue.")
    return base


def write_config(job_id):
    path = job_dir(job_id) / "config" / "kilo"
    path.mkdir(parents=True, exist_ok=True)
    (path / "kilo.json").write_text(json.dumps(kilo_config(), indent=2), encoding="utf-8")
    brevity = (CODE.parent / "config" / "instrucciones-brevedad.md").read_text(encoding="utf-8")
    (path.parent / "instrucciones.md").write_text(brevity + SAVE_CONTEXT, encoding="utf-8")
    return path.parent


def exam_dir(job):
    """Pruebas que el agente no ve. Solo esta ruta, fija: nadie elige qué se monta."""
    path = STATE / "examenes" / job["name"]
    return path if path.is_dir() else None


def in_project(job, command, exam=None, timeout=CHECK_TIMEOUT):
    """Corre un comando sobre el proyecto sin red ni claves."""
    name = f"ai-check-{job['id']}"
    args = ["docker", "run", "--rm", "--network", "none", "--memory", "2g", "--pids-limit", "512",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges:true",
            "--name", name, "-v", f"{PROJECTS / job['name']}:/work"]
    if exam:
        args += ["-v", f"{exam}:/examen:ro"]
    try:
        result = sh(*args, IMAGE, "sh", "-c", command, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        sh("docker", "rm", "-f", name, check=False)
        return 124, f"Tiempo agotado ({timeout} s)"
    return result.returncode, clean(result.stdout + result.stderr)


# -I y /work al FINAL de la ruta: un pytest.py plantado por el agente no suplanta al de verdad.
# ponytail: el código del agente corre en el mismo proceso que el examen, así que uno hostil aún podría
# leerlo o forzar la salida; para impedirlo habría que examinar desde fuera del proceso.
EXAM_COMMAND = ("python3 -I -c \"import sys, pytest; sys.path.append('/work'); "
                "sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider', '-c', '/dev/null', '--rootdir=/examen', '/examen']))\"")


def run_check(job):
    """La comprobación del encargo y, si lo hay, el examen oculto."""
    code, output = in_project(job, job["check_cmd"])
    exam = exam_dir(job)
    if code or not exam:
        return code, output
    code, hidden = in_project(job, EXAM_COMMAND, exam)
    return code, f"{output}\n--- examen oculto ---\n{hidden}"


def run_agent(job, message, attempt):
    container = f"ai-job-{job['id']}"
    # ponytail: queda un volumen ai-home-<id> por trabajo (memoria de la sesión); borrarlos si pesan.
    args = [*compose("run", "--rm", "-T", "--name", container),
            "-v", f"{PROJECTS / job['name']}:/work",
            "-v", f"{write_config(job['id'])}:/etc/ai-config:ro",
            "-v", f"ai-home-{job['id']}:/home/node",
            "agente", "kilo", "run", "--agent", "coordinator", "--auto"]
    # Si ya hubo un agente en este trabajo (reintento o «reanudar»), sigue su conversación.
    if any(job_dir(job["id"]).glob("intento-*.log")):
        args.append("--continue")
    args.append(message)
    with open(job_dir(job["id"]) / f"intento-{attempt}.log", "a") as log:
        log.write(f"--- encargo al agente ---\n{message}\n--- salida ---\n")
        log.flush()
        try:
            return subprocess.run(args, stdout=log, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL, timeout=AGENT_TIMEOUT).returncode
        except subprocess.TimeoutExpired:
            sh("docker", "rm", "-f", container, check=False)
            log.write("\nTiempo del agente agotado\n")
            return 124


# --- bucle de autocorrección -------------------------------------------------

def signature(output):
    """Huella del fallo, sin números que cambian de una pasada a otra (tiempos, direcciones)."""
    return hashlib.sha1(re.sub(r"0x[0-9a-f]+|\d+(\.\d+)?", "N", output).encode()).hexdigest()


def progress(name):
    """La bitácora AVANCE.md. La escribe un modelo: ni enlaces (apuntarían fuera) ni tuberías."""
    try:
        fd = os.open(PROJECTS / name / "AVANCE.md", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return ""
    with os.fdopen(fd, "rb") as f:
        return f.read(8000).decode("utf-8", "replace") if stat.S_ISREG(os.fstat(fd).st_mode) else ""


def code_guide():
    """Guía que va en el encargo: metida en las instrucciones no mejoraba nada (evals-reserva)."""
    guide = os.environ.get("AI_GUIA", str(CODE / "guia-codigo.md"))  # vacía: sin guía (para medir)
    return "\n" + Path(guide).read_text(encoding="utf-8") if guide else ""


def first_message(job):
    return (f"{job['prompt']}\n\nSi existe AVANCE.md, léelo primero y sigue desde ahí. Mantenlo al día tras "
            "cada paso (hecho, pendiente, decisiones): es lo único que verá quien continúe.\n"
            "Escribe el código y sus pruebas en esta carpeta. "
            f"El trabajo solo se da por bueno si este comando termina bien: {job['check_cmd']}\n"
            "Cúmplelo arreglando el código: no falsees la comprobación ni el historial de git.")


def retry_message(job, output):
    return (f"El comando `{job['check_cmd']}` sigue fallando. Corrige la causa en el código; "
            f"no borres ni debilites pruebas. Salida:\n\n{output[-4000:]}")


def is_test(path):
    return bool(re.search(r"(^|/)(tests?/|test_[^/]+$)|[._](test|spec)\.[a-z]+$", path))


def snapshot(job, message, base=None):
    """Guarda lo hecho en el git del proyecto. Devuelve el commit y las pruebas tocadas desde `base`."""
    git = "git -c core.hooksPath=/dev/null -c user.name=ai -c user.email=ai@localhost"
    script = (
        "test -d .git || git init -q; "
        "test -f .gitignore || printf '__pycache__/\\n.pytest_cache/\\nnode_modules/\\n.env*\\n' > .gitignore; "
        f"{git} add -A; {git} commit -q --allow-empty -m '{message}'; git rev-parse HEAD")
    code, output = in_project(job, script)
    if code:
        raise Error(f"git falló en el proyecto: {output[-300:]}")
    head = output.split()[-1]
    if not base:
        return head, []
    code, output = in_project(job, f"git diff --name-only --diff-filter=MD {base} {head}")
    return head, [p for p in output.split() if is_test(p)] if code == 0 else []


def loop(job_id, agent=None, check=None, save=None):
    """El bucle. `agent`, `check` y `save` se sustituyen en las pruebas."""
    job = get(job_id)
    agent = agent or run_agent
    check = check or run_check
    save = save or snapshot
    message, previous, warnings, base = first_message(job), None, "", None
    message += code_guide()
    if last := latest(job_id, "comprobacion"):  # al reanudar: el agente sabe en qué se quedó
        message += f"\n\nSalida de la última comprobación:\n{last.read_text(encoding='utf-8', errors='replace')[-4000:]}"
    for attempt in range(1, job["max_attempts"] + 1):
        update(job_id, status="trabajando", attempts=attempt)
        agent_code = agent(job, message, attempt)
        head, touched = save(job, f"intento {attempt}", base)
        base = base or head  # las pruebas del primer intento son la referencia
        if touched:
            warnings = f"Ojo: el agente cambió o borró pruebas ({', '.join(touched[:5])}). "
        update(job_id, status="comprobando")
        code, output = check(job)
        (job_dir(job_id) / f"comprobacion-{attempt}.log").write_text(output, encoding="utf-8")
        if code == 0:
            update(job_id, status="ok", note=f"{warnings}Pasó en el intento {attempt}")
            return "ok"
        current = signature(output)
        if current == previous:
            reason = "El mismo fallo dos veces seguidas"
            break
        previous, message = current, retry_message(job, output)
    else:
        reason = f"Sigue fallando tras {job['max_attempts']} intentos"
    if agent_code:
        reason += f" (el agente terminó con código {agent_code}; mira el registro)"
    update(job_id, status="necesita_ayuda", note=f"{warnings}{reason}")
    return "necesita_ayuda"


def run(job_id):
    update(job_id, pid=os.getpid())
    with open(STATE / "cola.lock", "w") as lock:
        # De uno en uno: los modelos gratuitos tienen límite de peticiones.
        fcntl.flock(lock, fcntl.LOCK_EX)
        if get(job_id)["status"] == "parado":
            return "parado"
        try:
            prepare()
            snapshot(get(job_id), "estado inicial")
            return loop(job_id)
        except Exception as error:  # el trabajo nunca se queda colgado en «trabajando»
            update(job_id, status="necesita_ayuda", note=str(error)[:600])
            raise


# --- línea de comandos -------------------------------------------------------

def show(job):
    return f"{job['id']:>3}  {job['status']:<15} {job['attempts']}/{job['max_attempts']}  {job['name']:<24} {job['note']}"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ai", description="Encargos a los agentes, con modelos gratuitos.")
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("nuevo", help="crea un encargo y lo lanza")
    new.add_argument("nombre")
    new.add_argument("encargo")
    new.add_argument("--check", default=DEFAULT_CHECK, help=f"comando que debe pasar (por defecto: {DEFAULT_CHECK})")
    new.add_argument("--intentos", type=int, default=4)
    sub.add_parser("lista", help="trabajos y su estado")
    for name, text in (("ver", "detalle y registro"), ("parar", "detiene un trabajo"),
                       ("reanudar", "vuelve a intentarlo"), ("run", argparse.SUPPRESS)):
        sub.add_parser(name, help=text).add_argument("id", type=int)
    board = sub.add_parser("tablero", help="abre el tablero web local")
    board.add_argument("--puerto", type=int, default=8777)
    args = parser.parse_args(argv)
    try:
        if args.command == "nuevo":
            job_id = create(args.nombre, args.encargo, args.check, args.intentos)
            start(job_id)
            print(f"Trabajo {job_id} lanzado. Síguelo con: ai ver {job_id}")
        elif args.command == "lista":
            print("\n".join(show(j) for j in jobs()) or "Sin trabajos")
        elif args.command == "ver":
            job = get(args.id)
            print(f"{show(job)}\nComprobación: {job['check_cmd']}\nCarpeta: {PROJECTS / job['name']}\n")
            print(log_tail(args.id, 6000))
        elif args.command == "parar":
            stop(args.id)
        elif args.command == "reanudar":
            resume(args.id)
        elif args.command == "run":
            run(args.id)
        else:
            import tablero
            tablero.serve(args.puerto)
    except Error as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
