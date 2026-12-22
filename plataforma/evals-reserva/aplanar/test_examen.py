import pytest
from aplanar import aplanar

def test_ok():
    x = [1, [2, [3]], (4, [5]), "ab", []]
    assert aplanar(x) == [1, 2, 3, (4, [5]), "ab"]
    assert x == [1, [2, [3]], (4, [5]), "ab", []]
    s = [1]
    assert aplanar([s, s, [s]]) == [1, 1, 1]

def test_profundo():
    x = [0]
    for _ in range(100000):
        x = [x]
    assert aplanar(x) == [0]

def test_ciclo():
    a = [1]; a.append(a)
    b = [2]; c = [b]; b.append(c)
    for x in (a, c):
        with pytest.raises(ValueError):
            aplanar(x)

@pytest.mark.parametrize("x", [(1,), "ab", None, 3])
def test_no_lista(x):
    with pytest.raises(ValueError):
        aplanar(x)
