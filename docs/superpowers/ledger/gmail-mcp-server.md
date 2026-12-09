# Ledger SDD — gmail-mcp-server

## Proyecto
- Nombre: gmail-mcp-server
- Tipo: Servidor MCP (Model Context Protocol) sobre stdio para Gmail API
- Base: ADR 0001 (español e inglés) en docs/es/adr/ y docs/en/adr/
- Plan: docs/superpowers/plans/2026-12-09-gmail-mcp-server.md (aprobado)

## Estado general
En marcha — código presente en `projects/gmail-mcp-server/` (src, tests, README). Estado verificado el 2026-12-09: `tsc --noEmit` OK; `vitest run` 14 de 33 pasan (gmail 14/14, oauth 1/7, mcp 0/12 por `createServer is not a function`).

## Tareas (descomposición por tipo)

| ID | Tarea | Tipo | Owner | Depende de | Estado | Notas |
|----|-------|------|-------|------------|--------|-------|
| T1 | Scaffold project skeleton | developer | developer | — | hecho (parcial) | package.json, tsconfig, src/, tests/ existen. Falta `.mcp.json`. `version` es 0.1.0 (plan: 1.0.0); `typescript`, `tsx`, `zod` en `dependencies` |
| T2 | OAuth manager | developer+tester | developer (impl), tester (tests) | T1 | en curso (fallos) | src/oauth.ts existe. oauth.test.ts: 6 de 7 fallan (refresh devuelve 401 `invalid_client`, URL de autorización, tokens nulos) |
| T3 | Gmail API wrapper | developer+tester | developer (impl), tester (tests) | T2 | hecho (tests pasan) | src/gmail.ts; gmail.test.ts 14 de 14 pasan. Revisar cobertura de threads |
| T4 | MCP server wiring | developer+tester | developer (impl), tester (tests) | T2, T3 | en curso (fallos) | src/mcp/index.ts con tools gmail_search/gmail_get/gmail_send, resources y prompts. tests/mcp.test.ts espera `createServer` (no exportado) y nombres distintos (search_emails, send_email, get_email, list_labels, modify_labels, auth_status). Decidir cuál es el contrato |
| T5 | Smoke test y documentación | tester+developer | tester | T4 | parcial | README.md existe. Pendiente: smoke test y `.mcp.json` de ejemplo |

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
1. Decidir contrato de tools (`gmail_*` del plan vs. `search_emails`/`send_email` de los tests) y alinear código o tests.
2. Exportar `createServer` desde `src/mcp/index.ts` o ajustar tests/mcp.test.ts.
3. Corregir refresh y URL de autorización en `src/oauth.ts` (tests oauth).
4. Añadir `.mcp.json` y smoke test (T5).
5. Alinear `package.json` (versión 1.0.0, mover dependencias de desarrollo).
