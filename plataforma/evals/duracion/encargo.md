Crea duracion.py con parse(texto), que convierte duraciones como "1d2h30m15s" a segundos, y sus pruebas.
- Unidades d, h, m, s, cada una como mucho una vez y siempre en ese orden. Se pueden omitir, pero al menos una.
- Se admiten espacios entre grupos ("1h 30m") y al principio o al final, no entre el número y la unidad.
- Solo dígitos ASCII, sin signo ni decimales. Todo lo demás lanza ValueError.
