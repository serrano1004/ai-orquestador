Crea intervalos.py con libres(jornada, ocupados, minimo=1) y sus pruebas.
- jornada y cada ocupado son tuplas ("HH:MM", "HH:MM") semiabiertas [inicio, fin). "24:00" vale solo como fin.
- Devuelve los huecos libres dentro de la jornada de al menos `minimo` minutos, ordenados, en el mismo formato.
- Los ocupados pueden venir desordenados, solaparse, tocarse o salirse de la jornada (se recortan).
- Una hora mal formada, un intervalo con fin <= inicio o minimo < 1 lanzan ValueError.
