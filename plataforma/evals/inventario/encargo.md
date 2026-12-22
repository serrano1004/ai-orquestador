Crea una utilidad de línea de comandos: inventario.py (entrada) y almacen.py (lógica), con pruebas.
Uso: python3 inventario.py FICHERO.json añadir NOMBRE CANTIDAD | quitar NOMBRE CANTIDAD | listar
- El fichero JSON es un objeto {nombre: cantidad}. Si no existe, cuenta como vacío.
- Los nombres no distinguen mayúsculas y se guardan en minúsculas. CANTIDAD es un entero >= 1.
- quitar más de lo que hay, quitar algo que no existe, cantidad inválida o JSON corrupto: mensaje en stderr, código de salida 1 y el fichero no cambia.
- Si la cantidad llega a 0 se borra el producto.
- listar escribe "nombre: cantidad" por línea, en orden alfabético.
