import pytest
from duracion import parse

@pytest.mark.parametrize("s,n", [("1d2h30m15s", 95415), ("1h 30m", 5400), (" 45s ", 45), ("90m", 5400), ("0s", 0), ("2d", 172800)])
def test_validas(s, n):
    assert parse(s) == n

@pytest.mark.parametrize("s", ["", "   ", "1", "h", "1 h", "30m1h", "1h1h", "-1s", "+1s", "1.5h", "1H", "1h,30m", "١s", "1w"])
def test_invalidas(s):
    with pytest.raises(ValueError):
        parse(s)
