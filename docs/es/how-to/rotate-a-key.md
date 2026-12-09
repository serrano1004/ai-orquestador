# Cómo rotar una clave

1. **Revoca** la clave antigua en el panel del proveedor.
2. Crea una nueva y ponla en `infrastructure/.env` **con tu editor**. Nunca la pegues en un chat ni en una terminal compartida.
3. Reinicia el gateway: `cd infrastructure && docker compose restart litellm`.
4. Prueba cada alias que dependa de ella con una petición real.

Verificado el 2026-12-09 con una clave de NVIDIA: tras reiniciar, los alias `nvidia-ultra`, `code` y `review` respondieron con 200.

Para la clave de Kilo (`KILO_LITELLM_KEY`), reinicia Kilo. Debe empezar por `sk-`.

> Si una clave se pega por error en una conversación con un agente, trátala como filtrada: revócala y crea otra.
