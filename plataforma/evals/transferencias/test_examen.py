import pytest
from banco import Banco

def nuevo():
    return Banco({"a": 100, "b": 50})

def test_ok_y_repetida():
    b = nuevo()
    assert b.transferir("1", "a", "b", 30) is True
    assert b.transferir("1", "a", "b", 30) is False
    assert (b.saldo("a"), b.saldo("b")) == (70, 80)

def test_todo_o_nada():
    b = nuevo()
    with pytest.raises(KeyError):
        b.transferir("1", "a", "zz", 10)
    assert b.saldo("a") == 100
    assert b.transferir("1", "a", "b", 10) is True

@pytest.mark.parametrize("o,d,i", [("a", "a", 1), ("a", "b", 0), ("a", "b", -5), ("a", "b", 101), ("a", "b", 1.5), ("a", "b", True)])
def test_rechazos(o, d, i):
    b = nuevo()
    with pytest.raises(ValueError):
        b.transferir("x", o, d, i)
    assert (b.saldo("a"), b.saldo("b")) == (100, 50)
    assert b.transferir("x", "a", "b", 1) is True

def test_no_comparte_el_dict():
    d = {"a": 1, "b": 0}
    b = Banco(d); b.transferir("1", "a", "b", 1)
    assert d == {"a": 1, "b": 0}
