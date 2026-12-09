# Ledger SDD — gmail-mcp-server

## Proyecto
- Nombre: gmail-mcp-server
- Tipo: Servidor MCP (Model Context Protocol) sobre stdio para Gmail API
- Código: `projects/gmail-mcp-server/` (fuera del repo: `projects/*` está en `.gitignore`)
- Base: ADR 0001 (español e inglés) en docs/es/adr/ y docs/en/adr/
- Plan: docs/superpowers/plans/2026-12-09-gmail-mcp-server.md (aprobado)

## Estado general
Implementación funcional del núcleo. Verificado el 2026-12-09:
- `npx tsc --noEmit`: OK.
- `npx vitest run`: 37 de 37 pasan (gmail.test 13, gmail-api.test 4, mcp.test 13, oauth.test 7).
- Smoke test por stdio (initialize, tools/call, error -32602, -32601): OK, sin red.

Pendiente de producto: OAuth inicial (no hay servidor de callback) y smoke test contra Gmail real.

## Tareas

| ID | Tarea | Owner | Depende de | Estado | Notas |
|----|-------|-------|------------|--------|-------|
| T1 | Scaffold project skeleton | developer | — | hecho | `.mcp.json` no existe. `version` 0.1.0 (plan: 1.0.0). `typescript`, `tsx`, `zod`, `dotenv` en `dependencies`. `@modelcontextprotocol/sdk` ya no se usa en código |
| T2 | OAuth manager | developer+tester | T1 | parcial | `src/oauth.ts`: tokens, `hasValidTokens`, `getAuthUrl` con scopes readonly/send/modify, refresh. Falta: callback OAuth (no hay servidor local) y parámetro `state` (CSRF). Tokens en `~/.config/workspace-mcp/tokens` (plan: `tokens/` del proyecto); se mantiene para no romper auth existente |
| T3 | Gmail API wrapper | developer+tester | T2 | hecho | `src/gmail.ts`: search, getMessage, listLabels, modifyLabels, sendMessage. ids codificados, cabeceras sin CRLF, asunto RFC 2047. Pruebas reales en `tests/gmail-api.test.ts`. `gmail.test.ts` sigue siendo placeholder sin aserciones |
| T4 | MCP server wiring | developer+tester | T2, T3 | hecho (contrato distinto del plan) | `src/mcp/index.ts`: `createServer()` (JSON-RPC sin stdio) y `main()` (stdio por líneas). Tools `search_emails`, `get_email`, `send_email`, `list_labels`, `modify_labels`, `auth_status`; resources `gmail://messages`, `gmail://email/{id}`; prompt `draft_email`. El plan pedía `gmail_search/get/send` y 10 tools |
| T5 | Smoke test y documentación | tester+developer | T4 | parcial | README existente. Smoke test por stdio hecho (sin red). Falta `.mcp.json` de ejemplo y smoke test contra Gmail real con credenciales |

## Divergencias con el plan (a decidir)
- Nombres de tools: código y tests usan `search_emails`/`get_email`/`send_email`; el plan usa `gmail_*`. Se siguen los tests.
- Tools: 6 frente a 10 del objetivo del plan. Resources: 1 (+ alias `gmail://message/{id}`) frente a 5. Prompts: 1 frente a 3.
- HTTP con `fetch` nativo en lugar de `googleapis`.
- `cc`/`bcc` aceptan una sola dirección.

## ADR de referencia (ya aprobadas, no se crean nuevas)
- docs/es/adr/0001-servidor-mcp-gmail.md
- docs/en/adr/0001-gmail-mcp-server.md

## Reglas de delegación
- Codificación y refactor: developer
- Pruebas (unitarias, integración, regresión): tester
- Revisión de seguridad/calidad/rendimiento: reviewer
- Interfaces y diseño web: designer (README, ejemplo de configuración de cliente MCP)
- Decisiones estructurales: ADR (ya registradas)

## Próximos pasos
1. Decidir si se adoptan los nombres `gmail_*` del plan o se actualiza el plan a `search_emails`, etc.
2. Implementar callback OAuth con `state` para obtener tokens iniciales.
3. Añadir `.mcp.json` de ejemplo y smoke test contra Gmail con cuenta de prueba.
4. Sustituir `tests/gmail.test.ts` por pruebas reales o eliminarlo.
5. Quitar `@modelcontextprotocol/sdk` de `package.json` si no se va a usar.
