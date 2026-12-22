import copy
import pytest
from dependencias import CicloError, orden

def test_orden_determinista():
    assert orden({"c": ["a"], "b": [], "a": []}) == ["a", "b", "c"]
    assert orden({"a": ["z"], "b": []}) == ["b", "z", "a"]
    assert orden({"a": ["b", "b"]}) == ["b", "a"]
    assert orden({}) == []

def test_no_modifica():
    g = {"a": ["b"]}; antes = copy.deepcopy(g); orden(g)
    assert g == antes

def test_cadena_larga():
    g = {f"t{i:05}": [f"t{i + 1:05}"] for i in range(20000)}
    assert orden(g)[0] == "t20000"

@pytest.mark.parametrize("g", [{"a": ["a"]}, {"a": ["b"], "b": ["c"], "c": ["a"]}, {"x": ["a"], "a": ["b"], "b": ["a"]},
                               {f"t{i}": [f"t{(i + 1) % 20000}"] for i in range(20000)}])
def test_ciclo(g):
    assert issubclass(CicloError, ValueError)
    with pytest.raises(CicloError) as e:
        orden(g)
    c = e.value.ciclo
    assert c and len(set(c)) == len(c)
    assert all(c[(i + 1) % len(c)] in g[c[i]] for i in range(len(c)))
