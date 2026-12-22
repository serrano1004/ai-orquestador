import pytest
from romanos import from_roman, to_roman

def test_ida_y_vuelta():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n

def test_formas():
    assert [to_roman(n) for n in (4, 9, 1994, 3999)] == ["IV", "IX", "MCMXCIV", "MMMCMXCIX"]

@pytest.mark.parametrize("n", [0, 4000, -1, 1.5, True, "3"])
def test_numero_invalido(n):
    with pytest.raises(ValueError):
        to_roman(n)

@pytest.mark.parametrize("s", ["", "IIII", "IC", "iv", "VV", "MMMM", "X I"])
def test_texto_invalido(s):
    with pytest.raises(ValueError):
        from_roman(s)
