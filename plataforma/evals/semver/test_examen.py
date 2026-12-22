import pytest
from semver import compare

ORDEN = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
         "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.2.0", "1.10.0", "2.0.0"]

def test_orden():
    for i, a in enumerate(ORDEN):
        for j, b in enumerate(ORDEN):
            assert compare(a, b) == (i > j) - (i < j), (a, b)

def test_build_no_cuenta():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert compare("1.0.0-rc.1+001", "1.0.0-rc.1") == 0

@pytest.mark.parametrize("v", ["1.0", "01.0.0", "1.00.0", "1.0.0-01", "1.0.0-", "1.0.0-a..b", "v1.0.0", "1.0.0+", "1.0.0 ", "1.0.0\n", "١.0.0"])
def test_invalidas(v):
    with pytest.raises(ValueError):
        compare(v, "1.0.0")
