Crea carrito.py con la clase Carrito y sus pruebas.
- añadir(sku, cantidad, precio): sku es texto no vacío, cantidad entero >= 1, precio en céntimos entero >= 0. Repetir un sku suma cantidades; con un precio distinto lanza ValueError.
- quitar(sku, cantidad): quitar más de lo que hay o un sku inexistente lanza ValueError. Al llegar a 0 desaparece.
- total() en céntimos. lineas() devuelve {sku: (cantidad, precio)}.
- Cualquier entrada inválida lanza ValueError y no cambia nada.
