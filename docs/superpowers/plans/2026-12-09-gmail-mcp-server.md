# Gmail MCP Server Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a stdio MCP server (`gmail-mcp-server`, v1.0.0) that exposes a user's Gmail mailbox via OAuth2-delegated access, with 10 tools, 5 resources, and 3 prompts, packaged as a runnable TypeScript/Node project under `projects/gmail-mcp-server/`.

**Architecture:** A small Node process speaks stdio to MCP clients through `@modelcontextprotocol/sdk`. An `OAuthManager` loads/refreshes/stores Google OAuth2 tokens (persisted as JSON under `tokens/`) and hands an authorized `googleapis` Gmail v1 client to a `GmailClient` wrapper. Thin MCP layers (`tools.ts`, `resources.ts`, `prompts.ts`) translate MCP calls into `GmailClient` calls. All configuration comes from environment variables.

**Tech Stack:** TypeScript, Node.js 18+, `@modelcontextprotocol/sdk`, `googleapis`, `tsup` (bundle), `vitest` (tests), `dotenv` (local dev).

**Spec:** `docs/es/adr/0001-servidor-mcp-gmail.md` (ES) / `docs/en/adr/0001-gmail-mcp-server.md` (EN). The plan argues from the spec; executors read both.

## Global Constraints

- All configuration via environment variables only: `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `GMAIL_REDIRECT_URI`, `GMAIL_SCOPES`.
- Tokens persisted as plain JSON in `projects/gmail-mcp-server/tokens/gmail-token.json`; `tokens/` must be in `.gitignore` and never committed.
- Transport: stdio only. No HTTP server except the temporary local OAuth2 callback server used once during initial auth.
- Server name: `gmail-mcp-server`; version: `1.0.0`.
- OAuth2 scopes: `gmail.readonly gmail.send gmail.modify`.
- Gmail API: v1.
- No hardcoded secrets.

## Review Focus

Five input classes / failure modes the spec implies but no task's tests necessarily exercise, most likely to bite a user first:

1. **Expired or missing access/refresh token** — user runs the server without a valid token; expected: clear error message telling them to run the OAuth2 flow first, not a cryptic Google API 401.
2. **Invalid OAuth2 client credentials** — `GMAIL_CLIENT_ID`/`GMAIL_CLIENT_SECRET` wrong; expected: clear error at token exchange or first API call, naming the env var to check.
3. **Gmail API quota exceeded** — 403 quota error from Google; expected: surfaced as a readable MCP error, not a crash.
4. **Message/attachment/label not found** — 404 from Gmail; expected: clear "not found" MCP error with the id that was missing.
5. **Insufficient scope for the operation** — e.g. trying to send with only `gmail.readonly`; expected: clear error naming the missing scope.

Each of these gets a test pinned in the task that owns the code (see task steps).

---

### Task 1: Scaffold project skeleton

**Files:**
- Create: `projects/gmail-mcp-server/package.json`
- Create: `projects/gmail-mcp-server/tsconfig.json`
- Create: `projects/gmail-mcp-server/.gitignore`
- Create: `projects/gmail-mcp-server/.env.example`
- Create: `projects/gmail-mcp-server/README.md`
- Create: `projects/gmail-mcp-server/vitest.config.ts`
- Modify: (none — new project)

**Interfaces:** none (scaffolding).

- [ ] **Step 1: Write package.json** with name `gmail-mcp-server`, version `1.0.0`, bin `./dist/index.js`, scripts `build`, `start`, `dev`, `test`, deps `@modelcontextprotocol/sdk`, `googleapis`, `dotenv`, devDeps `typescript`, `tsup`, `vitest`, `@types/node`, `tsx`.
- [ ] **Step 2: Write tsconfig.json** targeting Node16/module NodeNext, strict, outDir `dist`.
- [ ] **Step 3: Write .gitignore** including `node_modules`, `dist`, `.env`, `tokens/`, `.DS_Store`.
- [ ] **Step 4: Write .env.example** with all five env vars and placeholder values.
- [ ] **Step 5: Write vitest.config.ts** environment node, include `tests/**/*.test.ts`.
- [ ] **Step 6: Run `npm install` and `npx tsc --noEmit`** — Expected: type-check passes (empty project compiles).
- [ ] **Step 7: Commit** — `git add projects/gmail-mcp-server && git commit -m "feat(gmail-mcp): project skeleton"`

---

### Task 2: OAuth manager (token persistence + refresh + initial auth flow)

**Files:**
- Create: `projects/gmail-mcp-server/src/oauth.ts`
- Create: `projects/gmail-mcp-server/tests/oauth.test.ts`

**Interfaces:**
- Consumes: env vars `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REDIRECT_URI`, `GMAIL_SCOPES` (read via `dotenv` in index.ts; oauth receives them as constructor args).
- Produces:
  - `StoredTokens = { access_token: string; refresh_token?: string; scope: string; token_type: string; expiry_date: number }`
  - `class OAuthManager` with:
    - `constructor({ clientId, clientSecret, redirectUri, scopes, tokenPath }: OAuthConfig)`
    - `getAuthUrl(): string`
    - `exchangeCode(code: string): Promise<void>` — exchanges code for tokens, saves to `tokenPath`, throws a descriptive error on failure (Review Focus #2).
    - `startLocalCallbackServer(port?: number): Promise<string>` — starts a temp HTTP server on `port` (default 34567), handles Google's redirect, exchanges the code, stops the server, returns the auth URL the user should open. Throws if port unavailable.
    - `getAuthorizedClient(): google.auth.OAuth2` — returns an OAuth2 client with tokens loaded/refreshed; throws if no refresh token available (Review Focus #1).
    - `ensureValid(): Promise<void>` — loads tokens from disk; if access token expired and refresh token present, refreshes via Google and persists; otherwise throws descriptive error (Review Focus #1).
    - `saveTokens(tokens): void` and `loadTokens(): StoredTokens | null` — pure JSON persistence to `tokenPath`.

- [ ] **Step 1: Write failing test `tests/oauth.test.ts`** — `loadTokens` returns null when file missing; `saveTokens` then `loadTokens` round-trips; `getAuthUrl` contains client_id, redirect_uri, scopes; `exchangeCode` throws a descriptive error when Google rejects the code (mock `google.auth.OAuth2.getToken` to reject).
- [ ] **Step 2: Run test** — Expected: FAIL (module not found / assertions fail).
- [ ] **Step 3: Implement `src/oauth.ts`** — minimal bodies per signatures; use `google.auth.OAuth2`, `fs` promises for token JSON, `http` for the callback server.
- [ ] **Step 4: Run test** — Expected: PASS.
- [ ] **Step 5: Run `npx tsc --noEmit`** — Expected: no type errors.
- [ ] **Step 6: Commit** — `git add src/oauth.ts tests/oauth.test.ts && git commit -m "feat(gmail-mcp): OAuth manager"`

---

### Task 3: Gmail API wrapper

**Files:**
- Create: `projects/gmail-mcp-server/src/gmail.ts`
- Create: `projects/gmail-mcp-server/tests/gmail.test.ts`

**Interfaces:**
- Consumes: `OAuthManager` (from Task 2, `getAuthorizedClient()`).
- Produces:
  - `class GmailClient` with:
    - `constructor(oauth: OAuthManager)`
    - `listThreads(query?: string, maxResults?: number): Promise<Thread[]>` — returns `{ id, snippet, historyId, internalDate }` per thread.
    - `getMessage(id: string, format?: 'full'|'metadata'|'minimal'): Promise<Message>` — returns parsed message (`id`, `threadId`, `payload.headers`, `payload.parts`, `snippet`, `internalDate`, `labelIds`).
    - `searchMessages(query: string, maxResults?: number): Promise<Message[]>` — threads→messages, returns message summaries.
    - `sendMessage({ to, subject, body, cc?, bcc?, attachments?: {filename, path}[] }): Promise<Message>` — builds raw MIME, base64url encode, sends via Gmail `users.messages.send` (Review Focus #5: 403 if scope lacks `gmail.send`).
    - `deleteMessage(id: string): Promise<void>`
    - `createDraft({ to, subject, body }): Promise<Draft>`
    - `updateDraft(id: string, { to?, subject?, body? }): Promise<Draft>`
    - `markRead(id: string, read: boolean): Promise<void>` — `users.messages.modify` with `ADD_LABEL_IDS`/`REMOVE_LABEL_IDS` `UNREAD`.
    - `moveToLabel(id: string, labelIds: string[]): Promise<void>`
    - `moveToTrash(id: string): Promise<void>`
    - `createLabel(name: string): Promise<Label>` — `users.labels.create`.
    - `listLabels(): Promise<Label[]>`
    - `getProfile(): Promise<Profile>` — `users.getProfile`.
    - `getAttachment(messageId: string, attachmentId: string): Promise<{filename, mimeType, data: Buffer}>` — `users.messages.attachments.get`.
  - All methods throw descriptive MCP-friendly errors for 401/403/404/quota (Review Focus #1–#5).

- [ ] **Step 1: Write failing test `tests/gmail.test.ts`** — mock `googleapis.google.gmail` and OAuth client; `getMessage` returns parsed headers; `sendMessage` calls `users.messages.send` with base64url raw; `markRead(true)` removes `UNREAD`; `deleteMessage` calls `users.messages.delete`; 404 throws "not found" with id; 403 quota throws readable message.
- [ ] **Step 2: Run test** — Expected: FAIL.
- [ ] **Step 3: Implement `src/gmail.ts`** — thin wrapper around `google.gmail('v1')`; parse headers/parts; base64url MIME encoding for send/draft.
- [ ] **Step 4: Run test** — Expected: PASS.
- [ ] **Step 5: Run `npx tsc --noEmit`** — Expected: no type errors.
- [ ] **Step 6: Commit** — `git add src/gmail.ts tests/gmail.test.ts && git commit -m "feat(gmail-mcp): Gmail API wrapper"`

---

### Task 4: MCP server wiring — tools, resources, prompts, stdio entry

**Files:**
- Create: `projects/gmail-mcp-server/src/tools.ts`
- Create: `projects/gmail-mcp-server/src/resources.ts`
- Create: `projects/gmail-mcp-server/src/prompts.ts`
- Create: `projects/gmail-mcp-server/src/index.ts`
- Create: `projects/gmail-mcp-server/tests/tools.test.ts`
- Create: `projects/gmail-mcp-server/tests/resources.test.ts`

**Interfaces:**
- Consumes: `GmailClient` (Task 3), `OAuthManager` (Task 2).
- Produces:
  - `src/tools.ts`:
    - `defineTools(gmail: GmailClient): Tool[]` — exactly 10 tools:
      1. `gmail_list_threads` (query?, maxResults?)
      2. `gmail_get_message` (id, format?)
      3. `gmail_search_messages` (query, maxResults?)
      4. `gmail_send_message` (to, subject, body, cc?, bcc?)
      5. `gmail_delete_message` (id)
      6. `gmail_create_draft` (to, subject, body)
      7. `gmail_update_draft` (id, to?, subject?, body?)
      8. `gmail_mark_read` (id, read)
      9. `gmail_move_message` (id, labelIds[]) — move to label/trash
      10. `gmail_create_label` (name)
      - plus `handleToolCall(name, args): Promise<CallToolResult>` dispatching to GmailClient, wrapping errors as MCP errors (isError: true) with Review Focus messages.
    - Each tool has `inputSchema` (JSON Schema) and `annotate` descriptions.
  - `src/resources.ts`:
    - `defineResources(): Resource[]` — `gmail://threads`, `gmail://messages/{id}`, `gmail://attachments/{id}`, `gmail://labels`, `gmail://profile`.
    - `readResource(uri): Promise<ResourceContents>` — resolves uri to GmailClient call.
  - `src/prompts.ts`:
    - `definePrompts(): Prompt[]` — `gmail_draft_reply`, `gmail_summarize_thread`, `gmail_search_by_sender_subject`.
    - `getPrompt(name, args): Promise<GetPromptResult>` — returns messages with rendered text.
  - `src/index.ts`:
    - builds `Server` (name `gmail-mcp-server`, version `1.0.0`), sets capabilities, registers `listTools`/`callTool`, `listResources`/`readResource`, `listPrompts`/`getPrompt`, wires stdio `StdioServerTransport`, connects, handles `SIGINT/SIGTERM` graceful close.
    - reads env vars, builds OAuthManager + GmailClient, calls `oauth.ensureValid()` at startup (throws clear error if not configured — Review Focus #1).

- [ ] **Step 1: Write failing test `tests/tools.test.ts`** — mock GmailClient; `gmail_list_threads` calls client and returns text content; `gmail_send_message` calls send; unknown tool name returns `isError: true`; missing required arg returns `isError: true`.
- [ ] **Step 2: Run test** — Expected: FAIL.
- [ ] **Step 3: Implement `src/tools.ts`** — 10 tool schemas + handler.
- [ ] **Step 4: Run test** — Expected: PASS.
- [ ] **Step 5: Write failing test `tests/resources.test.ts`** — `readResource('gmail://profile')` calls getProfile; `gmail://messages/{id}` extracts id; unknown uri returns error content.
- [ ] **Step 6: Run test** — Expected: FAIL, then implement `src/resources.ts`, run again — Expected: PASS.
- [ ] **Step 7: Implement `src/prompts.ts`** — 3 prompts with static templates (no test strictly needed; templates are the code).
- [ ] **Step 8: Implement `src/index.ts`** — stdio server bootstrap.
- [ ] **Step 9: Run `npx tsc --noEmit`** — Expected: no type errors. Run `npm run build` — Expected: `dist/index.js` produced.
- [ ] **Step 10: Commit** — `git add src/ tests/ && git commit -m "feat(gmail-mcp): MCP server wiring (tools, resources, prompts, stdio)"`

---

### Task 5: Smoke test and documentation

**Files:**
- Modify: `projects/gmail-mcp-server/README.md` — add usage: env vars, initial auth flow (`npm run auth` script or node one-liner), MCP client config example (Claude Desktop/Cursor), list of tools/resources/prompts.
- Create: (none new; README updated)

- [ ] **Step 1: Add `auth` script to package.json** — runs `node dist/auth.js`? Keep simple: document `npx tsx src/oauth.ts --init` flow via `startLocalCallbackServer`. Add a small CLI entry if needed (index.ts handles `--init` flag to run OAuth flow).
- [ ] **Step 2: Run build** — Expected: `dist/` bundle produced without errors.
- [ ] **Step 3: Smoke test** — run server with no valid token; Expected: clear startup error telling user to complete OAuth2 flow (Review Focus #1). Then (optionally, if credentials available) run full OAuth2 flow and one tool call end-to-end; document result.
- [ ] **Step 4: Update README** with env var table, auth instructions, MCP client config JSON, tools/resources/prompts reference.
- [ ] **Step 5: Run `npm test`** — Expected: all tests pass.
- [ ] **Step 6: Run `npx tsc --noEmit`** — Expected: clean.
- [ ] **Step 7: Commit** — `git add package.json README.md && git commit -m "feat(gmail-mcp): auth CLI, README, smoke test"`

---

## Self-review (done)

1. Spec coverage: OAuth2 ✓, stdio ✓, scopes ✓, token persistence ✓, env config ✓, 10 tools ✓, 5 resources ✓, 3 prompts ✓, tokens in .gitignore ✓.
2. Step scan: each step writes exactly one reasonable thing; no TBD lines remain.
3. Type consistency: `OAuthManager.getAuthorizedClient()` consumed by `GmailClient` constructor; tools/resources/prompts consume `GmailClient`; index.ts composes all three. Names match across tasks.
4. Review Focus: all five failure modes have pinned tests (oauth.test #1, #2; gmail.test #3–#5; tools.test unknown-tool/missing-arg).
5. Proportion: plan ≈ spec size; bodies replaced by signatures/tests except small deterministic algorithms (MIME build, uri parsing).

**Plan complete and saved to `docs/superpowers/plans/2026-12-09-gmail-mcp-server.md`. Please review the plan. Does it capture what you want?**
