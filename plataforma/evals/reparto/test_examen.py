import pytest
from reparto import repartir

def test_basico():
    assert repartir(100, [1, 1, 1]) == [34, 33, 33]
    assert repartir(5, [3, 7]) == [2, 3]
    assert repartir(10, [0, 1]) == [0, 10]
    assert repartir(0, [1, 2]) == [0, 0]

def test_restos_mayores():
    assert repartir(10, [1, 2, 4]) == [1, 3, 6]

def test_negativo():
    assert repartir(-100, [1, 1, 1]) == [-34, -33, -33]

def test_enorme():
    t = 10**30 + 1
    r = repartir(t, [1, 1])
    assert sum(r) == t and r == [5 * 10**29 + 1, 5 * 10**29]

@pytest.mark.parametrize("t,p", [(1, []), (1, [0, 0]), (1, [-1, 2]), (1.5, [1]), (1, [1.0]), (True, [1])])
def test_invalidas(t, p):
    with pytest.raises(ValueError):
        repartir(t, p)
