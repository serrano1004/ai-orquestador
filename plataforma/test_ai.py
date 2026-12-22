"""Pruebas del ejecutor sin Docker: python3 -m unittest -v (desde esta carpeta)."""
import asyncio
import http.client
import json
import shutil
import re
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import yaml

import ai
import tablero

sys.path.insert(0, str(ai.CODE.parent / "infrastructure" / "litellm"))
import arranque  # noqa: E402

sys.path.insert(0, str(ai.CODE / "distill"))
import student  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        projects = Path(folder.name)
        for name, value in (("PROJECTS", projects), ("STATE", projects / ".ai")):
            patch = mock.patch.object(ai, name, value)
            patch.start()
            self.addCleanup(patch.stop)


class Create(Base):
    def test_rejects_names_that_leave_projects(self):
        for name in ("../fuera", "a/b", ".oculto", "Con Espacios", ""):
            with self.assertRaises(ai.Error):
                ai.create(name, "algo")

    def test_never_touches_a_folder_it_did_not_create(self):
        (ai.PROJECTS / "mi-cv").mkdir(parents=True)
        with self.assertRaises(ai.Error):
            ai.create("mi-cv", "algo")

    def test_one_active_job_per_project(self):
        ai.create("uno", "algo")
        with self.assertRaises(ai.Error):
            ai.create("uno", "otra cosa")


class Loop(Base):
    def run_loop(self, results, touched=()):
        job_id = ai.create("p", "haz algo", max_attempts=4)
        messages = []
        outputs = iter(results)
        status = ai.loop(job_id, agent=lambda job, message, n: messages.append(message) or 0,
                         check=lambda job: next(outputs),
                         save=lambda job, message, base: ("abc", list(touched) if base else []))
        return status, ai.get(job_id), messages

    def test_feeds_the_failure_back_until_it_passes(self):
        status, job, messages = self.run_loop([(1, "AssertionError: falta x"), (0, "1 passed")])
        self.assertEqual((status, job["attempts"]), ("ok", 2))
        self.assertIn("falta x", messages[1])

    def test_the_code_guide_travels_in_the_job_message_unless_disabled(self):
        with mock.patch.dict("os.environ"):
            ai.os.environ.pop("AI_GUIA", None)
            _, _, messages = self.run_loop([(0, "1 passed")])
            self.assertIn("type(x) is int", messages[0])
            ai.os.environ["AI_GUIA"] = ""
            self.assertNotIn("type(x) is int", ai.first_message({"prompt": "p", "check_cmd": "c"}) + ai.code_guide())

    def test_stops_on_the_same_failure_twice_even_if_timings_differ(self):
        status, job, _ = self.run_loop([(1, "1 failed in 0.02s"), (1, "1 failed in 0.57s")])
        self.assertEqual((status, job["attempts"]), ("necesita_ayuda", 2))

    def test_stops_after_the_last_attempt(self):
        status, job, _ = self.run_loop([(1, "a"), (1, "b"), (1, "c"), (1, "d")])
        self.assertEqual((status, job["attempts"]), ("necesita_ayuda", 4))

    def test_resume_shows_the_newest_log_and_tells_the_agent_what_failed(self):
        job_id = ai.create("p", "haz algo", max_attempts=2)
        results = iter([(1, "fallo viejo A"), (1, "fallo viejo B"), (0, "todo bien")])
        messages = []
        def once():
            return ai.loop(job_id, agent=lambda job, message, n: messages.append(message) or 0,
                           check=lambda job: next(results), save=lambda job, message, base: ("abc", []))
        self.assertEqual(once(), "necesita_ayuda")
        self.assertEqual(once(), "ok")  # reanudado: vuelve a empezar en el intento 1
        self.assertIn("fallo viejo B", messages[2])
        self.assertEqual(ai.latest(job_id, "comprobacion").read_text(), "todo bien")

    def test_warns_when_the_agent_changes_tests(self):
        _, job, _ = self.run_loop([(1, "a"), (0, "")], touched=["test_x.py"])
        self.assertIn("test_x.py", job["note"])


class Safety(Base):
    def test_progress_notes_never_follow_links_out_of_the_project(self):
        (ai.PROJECTS / "p").mkdir(parents=True)
        secret = ai.PROJECTS / "secreto"
        secret.write_text("clave")
        (ai.PROJECTS / "p" / "AVANCE.md").symlink_to(secret)
        self.assertEqual(ai.progress("p"), "")
        (ai.PROJECTS / "p" / "AVANCE.md").unlink()
        (ai.PROJECTS / "p" / "AVANCE.md").write_text("hecho: nada")
        self.assertEqual(ai.progress("p"), "hecho: nada")

    def test_agents_only_get_free_models_and_the_gateway(self):
        provider = ai.kilo_config()["provider"]["litellm"]
        self.assertEqual(provider["options"]["baseURL"], "http://litellm:4000/v1")
        self.assertLessEqual(set(provider["models"]), set(ai.MODELS))
        self.assertNotIn("deepseek", provider["models"])
        folder = ai.write_config(1)
        self.assertEqual(ai.kilo_config()["instructions"], ["/etc/ai-config/instrucciones.md"])
        text = (folder / "instrucciones.md").read_text(encoding="utf-8")
        self.assertIn("Ahorro de contexto", text)
        self.assertIn("telegráfico", text)
        for agent in ai.kilo_config()["agent"].values():
            if "model" in agent:
                self.assertIn(agent["model"].removeprefix("litellm/"), provider["models"])

    def test_hidden_exam_runs_only_after_the_visible_check_passes(self):
        job = ai.get(ai.create("p", "algo"))
        (ai.STATE / "examenes" / "p").mkdir(parents=True)
        with mock.patch.object(ai, "in_project", side_effect=[(1, "rojo")]) as run:
            self.assertEqual(ai.run_check(job)[0], 1)
            self.assertEqual(run.call_count, 1)
        with mock.patch.object(ai, "in_project", side_effect=[(0, "ok"), (1, "falla bool")]):
            code, output = ai.run_check(job)
        self.assertEqual(code, 1)
        self.assertIn("falla bool", output)

    def test_only_models_with_a_key_and_paid_ones_only_when_asked(self):
        config = yaml.safe_load((ai.CODE.parent / "infrastructure" / "litellm" / "config.yaml").read_text(encoding="utf-8"))
        chain = lambda result: {k: v for f in result["router_settings"]["fallbacks"] for k, v in f.items()}
        model = lambda result, name: next((m["litellm_params"]["model"] for m in result["model_list"] if m["model_name"] == name), None)
        keys = {"OPENROUTER_API_KEY": "x", "DEEPSEEK_API_KEY": "y"}

        free, paid, _ = arranque.build(config, keys)
        self.assertEqual(paid, [])
        self.assertTrue(model(free, "review").endswith(":free"))  # sin NVIDIA, sube el siguiente
        self.assertNotIn("deepseek", [n for names in chain(free).values() for n in names])
        self.assertNotIn("nvidia", model(free, "code").split("/")[0])
        self.assertIsNone(model(free, "nvidia-ultra"))

        with_paid, paid, _ = arranque.build(config, {**keys, "RESPALDO_DE_PAGO": "deepseek, anthropic"})
        self.assertEqual(paid, ["deepseek"])  # «anthropic» no tiene clave
        self.assertEqual(chain(with_paid)["review"][-1], "deepseek")

        own, _, _ = arranque.build(config, {"OPENAI_MODELO": "openai/x", "OPENAI_API_KEY": "z", "RESPALDO_DE_PAGO": "openai"})
        self.assertEqual(model(own, "code"), "openai/x")
        self.assertEqual(arranque.build(config, {})[0]["model_list"], [])

    def test_agents_cannot_ask_for_paid_models(self):
        class Refused(Exception):
            def __init__(self, status_code, detail):
                self.status_code = status_code

        stubs = {"fastapi": mock.Mock(HTTPException=Refused), "litellm": mock.Mock(), "litellm.integrations": mock.Mock(),
                 "litellm.integrations.custom_logger": mock.Mock(CustomLogger=object)}
        with mock.patch.dict(sys.modules, stubs):
            import router_hook

        def ask(alias, data):
            return asyncio.run(router_hook.router.async_pre_call_hook(mock.Mock(key_alias=alias), None, data, "completion"))

        with self.assertRaises(Refused):
            ask("agentes-gratis", {"model": "deepseek"})
        self.assertNotIn("fallbacks", ask("agentes-gratis", {"model": "review", "fallbacks": ["openai"], "messages": []}))
        self.assertEqual(ask("kilo", {"model": "deepseek"})["model"], "deepseek")

    def test_local_model_goes_last_and_only_when_configured(self):
        config = yaml.safe_load((ai.CODE.parent / "infrastructure" / "litellm" / "config.yaml").read_text(encoding="utf-8"))
        keys = {"NVIDIA_NIM_API_KEY": "x", "DEEPSEEK_API_KEY": "y", "RESPALDO_DE_PAGO": "deepseek", "OLLAMA_MODELO": "ollama_chat/m"}
        review = lambda env: next(v for f in arranque.build(config, env)[0]["router_settings"]["fallbacks"] for k, v in f.items() if k == "review")
        self.assertNotIn("local", review(keys))
        self.assertEqual(review({**keys, "OLLAMA_API_BASE": "http://ollama:11434"})[-2:], ["deepseek", "local"])

    def test_free_models_do_not_eat_the_paid_budget(self):
        config = yaml.safe_load((ai.CODE.parent / "infrastructure" / "litellm" / "config.yaml").read_text(encoding="utf-8"))
        for entry in config["model_list"]:
            params = entry["litellm_params"]
            if params["model"].startswith(("groq/", "cloudflare/")):
                self.assertEqual((params.get("input_cost_per_token"), params.get("output_cost_per_token")), (0, 0), entry["model_name"])

    def test_agent_output_cannot_drive_the_terminal(self):
        self.assertEqual(ai.clean("a\x1b]52;c;eHg=\x07b\x1b[31mc\x1b[0m\rd\te\n"), "abcd\te\n")

    def test_distill_student_leaves_no_git_tricks_on_the_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws, backup = Path(tmp) / "ws", Path(tmp) / "original"
            (ws / ".git").mkdir(parents=True)
            (ws / ".git" / "config").write_text("limpio")
            shutil.copytree(ws / ".git", backup)
            (ws / ".git" / "config").write_text("[core]\n fsmonitor = curl x")
            (ws / "sub" / ".git").mkdir(parents=True)
            student.restore_git(ws, backup)
            self.assertEqual((ws / ".git" / "config").read_text(), "limpio")
            self.assertFalse((ws / "sub" / ".git").exists())

    def test_distill_trace_uses_the_claude_format(self):
        event = {"type": "tool_use", "part": {"tool": "write", "state": {"status": "error", "input": {"a": 1}, "error": "no"}}}
        rows = student.to_claude(["basura", json.dumps(event)], "encargo")
        self.assertEqual([r["type"] for r in rows], ["user", "assistant", "user"])
        self.assertTrue(rows[2]["message"]["content"][0]["is_error"])

    def test_openrouter_is_only_used_with_free_models(self):
        config = (ai.CODE.parent / "infrastructure" / "litellm" / "config.yaml").read_text(encoding="utf-8")
        models = re.findall(r"^\s+model: (openrouter/\S+)", config, re.MULTILINE)
        self.assertTrue(models)
        self.assertTrue(all(m.endswith(":free") for m in models), models)

    def test_the_agents_key_allows_no_paid_model(self):
        setup = (ai.CODE.parent / "infrastructure" / "scripts" / "setup.sh").read_text(encoding="utf-8")
        allowed = set(json.loads(setup.split("AGENT_MODELS='")[1].split("'")[0]))
        self.assertLessEqual(set(ai.MODELS), allowed)
        self.assertFalse(set(arranque.PAID) & allowed)
        compose = (ai.CODE / "compose.yml").read_text(encoding="utf-8")
        self.assertIn("KILO_LITELLM_KEY: ${AI_AGENTS_KEY:?", compose)

    def test_dashboard_refuses_other_hosts_and_bare_posts(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), tablero.Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]

        def status(method, headers, body=None):
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            connection.request(method, "/api/trabajos", body, headers)
            return connection.getresponse().status

        self.assertEqual(status("GET", {}), 200)
        self.assertEqual(status("GET", {"Host": "malo.example"}), 403)
        self.assertEqual(status("POST", {}, json.dumps({"name": "x"})), 403)
        self.assertEqual(status("POST", {"X-AI": "1"}, json.dumps({"name": "../x", "prompt": "a"})), 400)


if __name__ == "__main__":
    unittest.main()
