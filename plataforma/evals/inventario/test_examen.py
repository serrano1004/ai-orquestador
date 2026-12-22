import json, subprocess, sys

def run(f, *a):
    return subprocess.run([sys.executable, "/work/inventario.py", str(f), *a], capture_output=True, text=True, cwd="/tmp", timeout=30)

def test_flujo(tmp_path):
    f = tmp_path / "i.json"
    assert run(f, "listar").returncode == 0 and run(f, "listar").stdout == ""
    assert run(f, "añadir", "Pera", "3").returncode == 0
    assert run(f, "añadir", "manzana", "2").returncode == 0
    assert run(f, "añadir", "PERA", "1").returncode == 0
    assert run(f, "listar").stdout == "manzana: 2\npera: 4\n"
    assert run(f, "quitar", "Manzana", "2").returncode == 0
    assert json.loads(f.read_text()) == {"pera": 4}

def test_errores_no_cambian(tmp_path):
    f = tmp_path / "i.json"
    run(f, "añadir", "pera", "1")
    antes = f.read_text()
    for a in (["quitar", "pera", "2"], ["quitar", "kiwi", "1"], ["añadir", "pera", "0"], ["añadir", "pera", "-1"], ["añadir", "pera", "1.5"]):
        r = run(f, *a)
        assert r.returncode == 1 and r.stderr.strip() and "Traceback" not in r.stderr, a
        assert f.read_text() == antes

def test_corrupto(tmp_path):
    f = tmp_path / "i.json"
    f.write_text("{no")
    r = run(f, "añadir", "a", "1")
    assert r.returncode == 1 and "Traceback" not in r.stderr and f.read_text() == "{no"
