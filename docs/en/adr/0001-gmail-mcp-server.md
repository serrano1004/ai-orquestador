# ADR-0001: Gmail MCP Server (OAuth2, stdio, TypeScript/Node)

**Status:** accepted  
**Date:** 2026-12-09  
**Author:** coordinator (Kilo)

## Context

The `ai-orquestador` environment hosts independent projects under `projects/`. A new project `gmail-mcp-server` is required to expose a user's Gmail mailbox through the Model Context Protocol (MCP), so assistants (Claude Desktop, Cursor, and other MCP-compatible clients) can read, search, send, and manage emails without leaving the chat.

Functional requirements:
- User-delegated OAuth2 authentication against Gmail (not a service account).
- Scopes: `gmail.readonly`, `gmail.send`, `gmail.modify` (read, send, mark read/unread, move, delete, create labels, attachments).
- Standard local-server transport: stdio.
- Access and refresh tokens persisted on disk under the project.
- Package ready to use via `npx` or direct installation.

## Decision

Implement the MCP server in **TypeScript + Node.js** with:
- Official `@modelcontextprotocol/sdk` (stdio transport).
- Google `googleapis` client for Gmail API v1 and OAuth2 (automatic access token refresh).
- Bundling with `tsup` (or `esbuild`) into a single executable bundle run with `node`.
- 100 % environment-variable configuration: `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `GMAIL_REDIRECT_URI`, `GMAIL_SCOPES`.
- Initial `refresh_token` acquisition via a local OAuth2 callback server (configurable port, default 34567) or device flow when no browser is available.
- Tokens persisted as plain JSON in `projects/gmail-mcp-server/tokens/gmail-token.json`.
- Server name: `gmail-mcp-server`, version 1.0.0.

Exposure surface (defined in the implementation plan):
- 10 tools: list threads, read message, search messages, send email, delete message, create/edit draft, mark read/unread, move to label/trash, attach file, create label.
- Resources: `gmail://threads`, `gmail://messages/{id}`, `gmail://attachments/{id}`, `gmail://labels`, `gmail://profile`.
- Prompts: draft reply, summarize thread, search by sender/subject.

## Alternatives discarded

1. **Python with `fastmcp` + `google-auth`** — discarded for consistency with the environment's predominant stack (TypeScript/Node) and to reuse patterns from other `projects/`.
2. **HTTP/SSE transport** — discarded; stdio is the canonical transport for local MCP servers and avoids exposing unnecessary ports.
3. **Google Workspace service account credentials** — discarded; Gmail requires end-user delegated OAuth2 to access a personal `@gmail.com` or Workspace mailbox with delegation.

## Consequences

Positives:
- Direct access to Gmail from any MCP-compatible client.
- `googleapis` renews the access token automatically using the refresh token.
- No hardcoded secrets (environment variables + `.gitignore`).

Negatives / risks:
- Manual prior setup in Google Cloud Console (desktop/web OAuth2 credentials and consent screen).
- Tokens written to disk as plain JSON: `tokens/` must be added to the project's `.gitignore` and never committed.
- Dependency on `@modelcontextprotocol/sdk` and `googleapis` (version maintenance).

## Status

Accepted. This ADR is not modified; if the decision changes, a new ADR is created to supersede it (ADR-0002, etc.).
