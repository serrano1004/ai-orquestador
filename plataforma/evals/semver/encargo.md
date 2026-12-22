Crea semver.py con compare(a, b), que compara versiones según SemVer 2.0.0 y devuelve -1, 0 o 1, y sus pruebas.
- Formato MAJOR.MINOR.PATCH con -prerelease y +build opcionales. Los metadatos de build no cuentan.
- Los números no admiten ceros a la izquierda (tampoco los identificadores numéricos de prerelease).
- Cualquier cadena que no sea SemVer válida lanza ValueError.
