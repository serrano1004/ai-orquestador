"""Tablero web local de la plataforma. Solo escucha en 127.0.0.1."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import ai

PAGE = Path(__file__).with_name("tablero.html")


def detail(job_id):
    job = ai.get(job_id)
    check = ai.latest(job_id, "comprobacion")
    job["folder"] = str(ai.PROJECTS / job["name"])
    job["agent_log"] = ai.log_tail(job_id)
    job["progress"] = ai.progress(job["name"])
    job["check_log"] = check.read_text(encoding="utf-8", errors="replace")[-8000:] if check else ""
    return job


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(data)

    def local(self):
        """Rechaza otros nombres de host: una web cualquiera no puede llegar aquí con DNS rebinding."""
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if not self.local():
            return self.reply(403, {"error": "host no permitido"})
        try:
            if self.path == "/":
                return self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if self.path == "/api/trabajos":
                return self.reply(200, ai.jobs())
            if self.path.startswith("/api/trabajos/"):
                return self.reply(200, detail(int(self.path.rsplit("/", 1)[1])))
            return self.reply(404, {"error": "no existe"})
        except (ai.Error, ValueError) as error:
            return self.reply(404, {"error": str(error)})

    def do_POST(self):
        # La cabecera propia obliga a otra web a pedir permiso CORS, que no se da.
        if not self.local() or self.headers.get("X-AI") != "1":
            return self.reply(403, {"error": "petición no permitida"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 100_000:
                return self.reply(413, {"error": "demasiado grande"})
            body = json.loads(self.rfile.read(length) or b"{}")
            parts = self.path.strip("/").split("/")
            if parts == ["api", "trabajos"]:
                job_id = ai.create(str(body.get("name", "")), str(body.get("prompt", "")),
                                   str(body.get("check", "")), int(body.get("max_attempts") or 4))
                ai.start(job_id)
                return self.reply(201, {"id": job_id})
            if len(parts) == 4 and parts[:2] == ["api", "trabajos"] and parts[3] in ("parar", "reanudar"):
                (ai.stop if parts[3] == "parar" else ai.resume)(int(parts[2]))
                return self.reply(200, {})
            return self.reply(404, {"error": "no existe"})
        except (ai.Error, ValueError, TypeError) as error:
            return self.reply(400, {"error": str(error)})

    def log_message(self, *args):
        pass


def serve(port):
    print(f"Tablero en http://127.0.0.1:{port}")
    try:
        ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
