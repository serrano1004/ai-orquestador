# Explicación: por qué Copilot es distinto

Los demás proveedores usan una clave que pegas en `.env`. GitHub Copilot usa **OAuth por usuario**: conectas tu cuenta en el panel de LiteLLM y la credencial queda asociada a esa persona.

De ahí salen dos consecuencias:

- **No se puede preconfigurar.** `setup.sh` omite los alias que dependen de Copilot hasta que conectes tu cuenta, y por eso `copilot-sonnet`, `auto` y `review` no responden hasta entonces.
- **La clave de Kilo debe pertenecer a quien hizo la conexión.** Si no, la llamada da 401 aunque la conexión aparezca como activa en el panel.

Además, necesitas una suscripción de Copilot propia. Si no la tienes, cambia el modelo detrás de esos alias: ver [Cómo cambiar el modelo detrás de un alias](../how-to/change-a-model.md).
