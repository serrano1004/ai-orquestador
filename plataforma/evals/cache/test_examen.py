import pytest
from cache import Cache

class Reloj:
    t = 0.0
    def __call__(self):
        return self.t

def test_lru():
    c = Cache(2, 100, Reloj())
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert (c.get("a"), c.get("b"), c.get("c")) == (1, None, 3)

def test_ttl():
    r = Reloj(); c = Cache(2, 10, r)
    c.put("a", 1); r.t = 9.9
    assert c.get("a") == 1
    r.t = 10
    assert c.get("a", "no") == "no" and len(c) == 0

def test_caducadas_antes_de_expulsar():
    r = Reloj(); c = Cache(2, 10, r)
    c.put("a", 1); r.t = 5; c.put("b", 2); r.t = 8; c.get("a"); r.t = 11; c.put("c", 3)
    assert (c.get("b"), c.get("c"), len(c)) == (2, 3, 2)

def test_put_renueva():
    r = Reloj(); c = Cache(1, 10, r)
    c.put("a", 1); r.t = 9; c.put("a", 2); r.t = 18
    assert c.get("a") == 2

def test_none_es_valor():
    c = Cache(1, 10, Reloj()); c.put("a", None)
    assert c.get("a", "no") is None

@pytest.mark.parametrize("cap,ttl", [(0, 1), (1, 0), (1, -1)])
def test_invalidas(cap, ttl):
    with pytest.raises(ValueError):
        Cache(cap, ttl)
