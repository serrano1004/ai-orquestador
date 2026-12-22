Crea cache.py con la clase Cache(capacidad, ttl, reloj=time.monotonic) y sus pruebas.
- get(clave, defecto=None), put(clave, valor) y len().
- Una entrada caduca cuando reloj() - momento_de_su_ultimo_put >= ttl. get no alarga su vida.
- Al superar la capacidad se expulsa la menos usada recientemente (get y put cuentan como uso). Antes de expulsar a nadie se quitan las caducadas.
- len() no cuenta las caducadas. capacidad < 1 o ttl <= 0 lanzan ValueError.
