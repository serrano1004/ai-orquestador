import pytest
from ipv4 import a_entero, a_texto

def test_ok():
    assert a_entero("192.168.0.1") == 3232235521 and a_texto(3232235521) == "192.168.0.1"
    assert a_entero("0.0.0.0") == 0 and a_texto(2**32 - 1) == "255.255.255.255"

@pytest.mark.parametrize("s", ["1.2.3", "1.2.3.4.5", "01.2.3.4", "256.1.1.1", " 1.2.3.4", "1.2.3.4\n", "+1.2.3.4", "1..2.3", "١.2.3.4", "1_0.2.3.4", ""])
def test_texto_mal(s):
    with pytest.raises(ValueError):
        a_entero(s)

@pytest.mark.parametrize("n", [-1, 2**32, 1.0, True, "1"])
def test_numero_mal(n):
    with pytest.raises(ValueError):
        a_texto(n)
