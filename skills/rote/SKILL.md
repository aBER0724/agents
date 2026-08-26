---
name: rote
description: Use rote-toolkit to create, update, delete, search, list, and explore Rote notes and related resources through the Rote API. Trigger this skill when operating a Rote instance from terminal workflows or AI-agent flows, especially for note CRUD, public explore-note discovery, article creation, reactions, profile updates, permission checks, or MCP server setup via the rote-toolkit CLI, SDK, or MCP server.
---

# Rote

Use `rote-toolkit` instead of reimplementing Rote API calls.

## Decision Rules

- Prefer the CLI for one-off operations.
- Prefer `RoteClient` for Node/TypeScript integrations.
- Prefer MCP only when the user explicitly needs MCP tool access.
- Use `explore`/`exploreNotes`/`rote_explore_notes` for public explore-page notes; this path does not require OpenKey auth.
- Check `~/.rote-toolkit/config.json` before authenticated operations. If missing, run `rote config` or create the config from the saved OpenKey without printing the key.
- `rote-toolkit` expects `apiUrl` to be the Rote site/backend origin only (for example `https://rote-backend.example.com`). Do not store a URL that already includes `/v2/api/openkey`, because `RoteClient` appends `/v2/api/openkey/...` itself and will double the path.
- For `rote add`, pass note content as the first positional argument. Do not use `-c`; the CLI rejects it with `unknown option '-c'`.
- In cron/scheduled contexts, make sure the command runs with the same `HOME` that contains `.rote-toolkit/config.json` before using `rote add`, `rote profile`, or SDK calls.
- Do not hand-roll `fetch` calls to the Rote OpenKey API if `RoteClient` already covers the operation.
- Normalize tags as arrays for SDK/MCP usage and comma-separated strings for CLI usage.
- When modifying notes, require a `noteId` and at least one updated field.
- For one-shot user tasks, prefer executing the CLI over writing new helper code.
- For repeated or embedded workflows, import `RoteClient` from `rote-toolkit`.
- **Cron/scheduled context**: `execute_code` may be blocked in cron mode. Prefer `npx rote-toolkit` CLI commands via `terminal` tool — they work reliably in all contexts. Do not attempt Python `urllib.request` or Node `fetch` direct API calls from `execute_code` in cron sessions.

## References

- Read [references/commands.md](./references/commands.md) only when you need exact commands, batch-operation patterns, failure handling, or MCP tool names.
- Read [references/openkey-write-verify.md](./references/openkey-write-verify.md) when creating public Rote memos from Hermes or cron workflows; it contains the create-and-verify pattern and the "cron scheduled is not delivered" pitfall.
- Read [references/troubleshooting.md](./references/troubleshooting.md) when Rote API calls return 530/1033/502/504, or when cron jobs fail with non_retryable_client_error — it covers Cloudflare Tunnel downtime and how to distinguish API vs backend failures.
- Read [references/cron-memo-pattern.md](./references/cron-memo-pattern.md) for the recurring AI日报 memo pattern: CLI-first creation, style constraints, explore-based verification, and topic dedup.
