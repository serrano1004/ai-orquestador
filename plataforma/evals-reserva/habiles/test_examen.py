import pytest
from habiles import dias_habiles

def test_ok():
    assert dias_habiles("2026-12-21", "2026-12-27") == 5
    assert dias_habiles("2026-12-27", "2026-12-21") == -5
    assert dias_habiles("2026-12-26", "2026-12-26") == 0
    f = (d for d in ["2026-12-25", "2026-12-25", "2026-12-26"])
    assert dias_habiles("2026-12-21", "2026-12-31", f) == 8

@pytest.mark.parametrize("d", ["2026-2-01", "20261221", "2026-02-30", "2026-12-21 ", "2026-12-21\n", "2026-W52-1", "", "٢٠٢٦-12-21"])
def test_mal(d):
    with pytest.raises(ValueError):
        dias_habiles(d, "2026-12-31")
    with pytest.raises(ValueError):
        dias_habiles("2026-12-01", "2026-12-31", [d])
