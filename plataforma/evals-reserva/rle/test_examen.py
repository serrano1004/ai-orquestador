import pytest
from rle import comprimir, descomprimir

def test_ok():
    for s in ["", "a", "aaabccd", "111\n\n  ", "ñññ🙂🙂"]:
        assert descomprimir(comprimir(s)) == s
    assert comprimir("aaab") == [("a", 3), ("b", 1)]

@pytest.mark.parametrize("c", [[("a", 0)], [("a", -1)], [("ab", 1)], [("", 1)], [("a", 1), ("a", 2)], [("a", 1.0)], [("a", True)], [(1, 1)], [("a",)], ["a1"], "a1"])
def test_mal(c):
    with pytest.raises(ValueError):
        descomprimir(c)
