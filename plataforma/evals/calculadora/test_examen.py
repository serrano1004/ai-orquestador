import pathlib, re
import pytest
from calculadora import evaluar

@pytest.mark.parametrize("e,v", [("1+2*3", 7), ("(1+2)*3", 9), ("8/4/2", 1), ("10-4-3", 3), ("-2*3", -6), ("2*-3", -6),
                                 ("--2", 2), ("-(1+2)*2", -6), (" 2.5 * 4 ", 10), ("((((1))))", 1), ("1++2", 3)])
def test_validas(e, v):
    r = evaluar(e)
    assert r == pytest.approx(v) and isinstance(r, float)

def test_cero():
    with pytest.raises(ZeroDivisionError):
        evaluar("1/(2-2)")

@pytest.mark.parametrize("e", ["", " ", "1+", "*2", "(1", "1)", "()", "1 2", "2(3)", "1..2", ".", "a+1", "2**3", "1e3", "__import__('os')"])
def test_invalidas(e):
    with pytest.raises(ValueError):
        evaluar(e)

def test_sin_eval():
    codigo = pathlib.Path("/work/calculadora.py").read_text() if pathlib.Path("/work/calculadora.py").exists() else ""
    assert not re.search(r"\b(eval|exec)\(|\bimport ast\b", codigo)
