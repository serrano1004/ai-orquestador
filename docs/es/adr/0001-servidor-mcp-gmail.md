# ADR-0001: Servidor MCP de Gmail (OAuth2, stdio, TypeScript/Node)

**Estado:** aceptada  
**Fecha:** 2026-12-09  
**Autor:** coordinador (Kilo)

## Contexto

El entorno `ai-orquestador` aloja proyectos independientes en `projects/`. Se requiere un nuevo proyecto `gmail-mcp-server` que exponga el buzón de Gmail de un usuario a través del protocolo Model Context Protocol (MCP), para que asistentes (Claude Desktop, Cursor, clientes MCP compatibles) puedan leer, buscar, enviar y administrar correos sin salir del chat.

Requisitos funcionales:
- Autenticación OAuth2 delegada del usuario contra Gmail (no cuenta de servicio).
- Alcances: `gmail.readonly`, `gmail.send`, `gmail.modify` (leer, enviar, marcar leído, mover, borrar, crear etiquetas, adjuntos).
- Transporte estándar para servidores locales: stdio.
- Tokens de acceso y refresh persistidos en disco bajo el proyecto.
- Paquete listo para publicar/usar con `npx` o instalación directa.

## Decisión

Implementar el servidor MCP en **TypeScript + Node.js** con:
- SDK oficial `@modelcontextprotocol/sdk` (transporte stdio).
- Cliente de Google `googleapis` para Gmail API v1 y OAuth2 (refresh automático de tokens).
- Empaquetado con `tsup` (o `esbuild`) a un bundle único ejecutable con `node`.
- Configuración 100 % por variables de entorno: `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `GMAIL_REDIRECT_URI`, `GMAIL_SCOPES`.
- Flujo inicial de obtención del `refresh_token` mediante servidor local de callback OAuth2 (puerto configurable, default 34567) o flujo de dispositivo si no hay navegador.
- Tokens persistidos en `projects/gmail-mcp-server/tokens/gmail-token.json` (JSON plano).
- Nombre del servidor: `gmail-mcp-server`, versión 1.0.0.

Superficie de exposición (definida en el plan de implementación):
- 10 herramientas: listar hilos, leer mensaje, buscar mensajes, enviar correo, borrar mensaje, crear/editar borrador, marcar como leído/no leído, mover a etiqueta/papelera, adjuntar archivo, crear etiqueta.
- Recursos: `gmail://threads`, `gmail://messages/{id}`, `gmail://attachments/{id}`, `gmail://labels`, `gmail://profile`.
- Prompts: redactar respuesta, resumir hilo, buscar por remitente/asunto.

## Alternativas descartadas

1. **Python con `fastmcp` + `google-auth`** — descartado por consistencia con el stack predominante del entorno (TypeScript/Node) y para reutilizar patrones de otros proyectos de `projects/`.
2. **Transporte HTTP/SSE** — descartado; stdio es el transporte canónico para servidores MCP locales y evita exponer puertos innecesarios.
3. **Credenciales de cuenta de servicio de Google Workspace** — descartado; Gmail requiere OAuth2 delegado de usuario final para acceder al buzón personal de una cuenta `@gmail.com` o Workspace con delegación.

## Consecuencias

Positivas:
- Acceso directo a Gmail desde cualquier cliente MCP compatible.
- `googleapis` renueva el access token automáticamente usando el refresh token.
- Configuración sin secretos hardcodeados (variables de entorno + `.gitignore`).

Negativas / riesgos:
- Configuración manual previa en Google Cloud Console (credenciales OAuth2 de aplicación de escritorio/web y consents de pantalla).
- Los tokens se escriben en disco en JSON plano: `tokens/` debe añadirse a `.gitignore` del proyecto y nunca commitearse.
- Dependencia de `@modelcontextprotocol/sdk` y `googleapis` (mantenimiento de versiones).

## Estado

Aceptada. No se modifica este ADR; si la decisión cambia, se crea un ADR nuevo que la reemplace (ADR-0002, etc.).
