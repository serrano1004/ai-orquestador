Crea habiles.py con dias_habiles(inicio, fin, festivos=()) y sus pruebas.
- Fechas como texto "AAAA-MM-DD" exacto. Cuenta los días de lunes a viernes entre inicio y fin, ambos incluidos, que no sean festivos.
- Si fin es anterior a inicio devuelve el mismo recuento en negativo (intercambiando los extremos).
- Festivos repetidos o en fin de semana no restan dos veces. festivos puede ser cualquier iterable, también un generador.
- Cualquier fecha mal formada o inexistente lanza ValueError.
