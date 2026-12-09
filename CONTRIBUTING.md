# Contribuir

Gracias por querer mejorar esto. Las contribuciones entran por **pull request**, y **solo el mantenedor puede fusionarlas**.

## Cómo proponer un cambio

1. Haz un fork y crea una rama desde `main`.
2. Haz el cambio, pequeño y con un solo objetivo.
3. Si tocas la configuración de modelos, **prueba cada alias afectado con una petición real** y di en la PR qué probaste y qué salió.
4. Abre la PR y rellena la plantilla.

## Qué se acepta con más facilidad

- Modelos gratuitos nuevos probados (con el resultado, no solo "debería funcionar").
- Correcciones de documentación y de errores reales.
- Mejoras del instalador (`infrastructure/scripts/setup.sh`).

## Reglas

- **Nunca incluyas claves, tokens, correos, rutas personales ni datos de tu `.env`.** Una PR con un secreto se cierra y habrá que revocarlo.
- No subas nada de `projects/`: es donde van tus proyectos y está ignorado a propósito.
- Distingue lo **verificado** de lo **supuesto** en la documentación. Si no lo has probado, escríbelo.
- Los cambios de seguridad (permisos de Kilo, exposición de puertos) se explican en la PR.

## Revisión

El mantenedor revisa cada PR y puede pedir cambios o rechazarla. Que una PR esté bien no implica que se fusione: depende de si encaja con el proyecto.

## Vulnerabilidades

No abras una issue pública. Lee [`SECURITY.md`](SECURITY.md) y avisa en privado desde la pestaña **Security** del repositorio.

---

## English summary

Contributions are welcome as **pull requests**; only the maintainer can merge. Fork, branch from `main`, keep the change small, and **test every model alias you touch with a real request**, saying in the PR what you tried. **Never include keys, tokens, emails or personal paths.** Do not commit anything under `projects/`. Separate what is *verified* from what is *assumed* in the docs. Report vulnerabilities privately from the repository's **Security** tab, not in a public issue.
