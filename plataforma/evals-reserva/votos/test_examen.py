import pytest
from votos import recuento

def test_ok():
    v = [" Ana", "luis", "ANA ", "", "  ", "Bea", "Luis"]
    assert recuento(v) == [("ana", 2), ("luis", 2), ("bea", 1)]
    assert v[0] == " Ana" and len(v) == 7
    assert recuento(x for x in ["b", "a"]) == [("a", 1), ("b", 1)]
    assert recuento([]) == []

@pytest.mark.parametrize("v", [[1], ["a", None], [b"a"]])
def test_mal(v):
    with pytest.raises(ValueError):
        recuento(v)
