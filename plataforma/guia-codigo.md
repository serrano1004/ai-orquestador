
## Antes de dar el código por terminado

Solo para código Python. Si delegas, pasa esta lista al subagente.

Tus pruebas suelen cubrir lo que ya pensaste. Añade pruebas con entradas hostiles y repasa:

- Una prueba por cada frase del encargo, incluidas las de error.
- Enteros: comprueba `type(x) is int`. `True` es un `int` para Python y `1.5` pasa las comparaciones.
- Texto con formato fijo: `re.fullmatch` y `[0-9]`. `$` admite un salto de línea final y `\d`, `isdigit()` o `int()` aceptan dígitos de otros alfabetos, espacios o `_`.
- No modifiques ni guardes los objetos que te pasan (listas, diccionarios): copia.
- Valida todo antes de cambiar el estado: una operación rechazada no deja nada a medias.
- Estructuras que pueden ser muy profundas o grandes: recorre con un bucle y una pila, sin recursión.

Aplica solo lo que el encargo pida: no rechaces entradas que sí admite.
