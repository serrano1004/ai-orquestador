import pytest
from carrito import Carrito

def test_ok():
    c = Carrito(); c.añadir("a", 2, 50); c.añadir("a", 1, 50); c.añadir("b", 1, 0)
    assert c.total() == 150 and c.lineas() == {"a": (3, 50), "b": (1, 0)}
    c.quitar("a", 3)
    assert c.lineas() == {"b": (1, 0)}

def test_copia():
    c = Carrito(); c.añadir("a", 1, 1); c.lineas().clear()
    assert c.lineas() == {"a": (1, 1)}

@pytest.mark.parametrize("a", [("", 1, 1), (None, 1, 1), ("a", 0, 1), ("a", 1.0, 1), ("a", True, 1), ("a", 1, -1), ("a", 1, 1.5), ("a", 1, False), ("x", 1, 9)])
def test_mal(a):
    c = Carrito(); c.añadir("x", 1, 5)
    with pytest.raises(ValueError):
        c.añadir(*a)
    assert c.lineas() == {"x": (1, 5)}

@pytest.mark.parametrize("a", [("x", 2), ("z", 1), ("x", 0), ("x", -1), ("x", True), ("x", 0.5)])
def test_quitar_mal(a):
    c = Carrito(); c.añadir("x", 1, 5)
    with pytest.raises(ValueError):
        c.quitar(*a)
    assert c.lineas() == {"x": (1, 5)}
