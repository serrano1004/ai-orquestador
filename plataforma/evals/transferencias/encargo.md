El módulo banco.py tiene fallos: hay quejas de saldos descuadrados. Arréglalo sin cambiar los nombres ni las firmas, y añade pruebas.
Reglas del banco:
- Importes en céntimos enteros y positivos.
- Una transferencia se hace entera o no se hace.
- No se puede quedar en negativo ni transferir a la misma cuenta.
- Una cuenta inexistente lanza KeyError; cualquier otra infracción, ValueError.
- Cada operación con un id ya usado se ignora y devuelve False; si se aplica devuelve True. Una operación rechazada no gasta el id.
