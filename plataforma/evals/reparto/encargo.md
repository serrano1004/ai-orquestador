Crea reparto.py con repartir(total_centimos, pesos) y sus pruebas.
- Devuelve una lista de céntimos enteros, proporcional a los pesos, que suma exactamente el total.
- Método de los restos mayores: cada parte es el suelo de la proporción y los céntimos sobrantes van de uno en uno a los restos más grandes; en empate, al índice menor.
- Los pesos son enteros >= 0 con al menos uno > 0. El total es un entero y puede ser negativo: repartir(-t, p) es el opuesto de repartir(t, p).
- Cualquier otra entrada lanza ValueError. Sin errores de coma flotante con totales enormes.
