Crea dependencias.py con orden(grafo) y sus pruebas.
- grafo es un dict {tarea: [tareas de las que depende]}. Devuelve una lista en la que cada tarea va después de sus dependencias.
- Las dependencias que no son claves cuentan como tareas sin dependencias. Los repetidos no importan.
- Entre las tareas disponibles se elige siempre la menor alfabéticamente.
- Si hay un ciclo lanza CicloError(ValueError), con el atributo .ciclo: lista de tareas de un ciclo real, sin repetir, donde cada una depende de la siguiente y la última de la primera.
- No modifica el grafo y aguanta cadenas de 20000 tareas.
