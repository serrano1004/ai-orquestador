import pytest
from intervalos import libres

J = ("09:00", "18:00")

def test_basico():
    assert libres(J, []) == [J]
    assert libres(J, [("12:00", "13:00")]) == [("09:00", "12:00"), ("13:00", "18:00")]

def test_desorden_solape_y_recorte():
    oc = [("17:00", "20:00"), ("10:00", "11:00"), ("10:30", "12:00"), ("12:00", "12:30"), ("07:00", "09:15")]
    assert libres(J, oc) == [("09:15", "10:00"), ("12:30", "17:00")]

def test_minimo():
    assert libres(J, [("09:30", "17:00")], 31) == [("17:00", "18:00")]
    assert libres(J, [("09:30", "17:00")], 30) == [("09:00", "09:30"), ("17:00", "18:00")]

def test_dia_entero():
    assert libres(("00:00", "24:00"), [("01:00", "24:00")]) == [("00:00", "01:00")]

def test_todo_ocupado_y_fuera():
    assert libres(J, [("08:00", "19:00")]) == []
    assert libres(J, [("19:00", "20:00")]) == [J]

@pytest.mark.parametrize("j,oc,m", [(J, [("9:00", "10:00")], 1), (J, [("10:00", "10:00")], 1), (J, [("25:00", "26:00")], 1),
                                    (J, [("10:60", "11:00")], 1), (("24:00", "24:00"), [], 1), (J, [], 0), (("18:00", "09:00"), [], 1)])
def test_invalidas(j, oc, m):
    with pytest.raises(ValueError):
        libres(j, oc, m)
