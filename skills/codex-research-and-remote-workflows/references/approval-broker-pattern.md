# Remote Control approval request-shape matrix

## Request classes

| Request shape | Meaning | Response | Default |
|---|---|---|---|
| `mcpServer/elicitation/request` + `_meta.codex_approval_kind=mcp_tool_call` | MCP tool approval surfaced as elicitation | `{"action":"accept"}` or `{"action":"decline"}` | inspect tool metadata |
| `item/fileChange/requestApproval` | app-server turn file-change approval | `{"decision":"accept"}` or decline/cancel | inspect params |
| `item/permissions/requestApproval` | broader filesystem/network permission request | permission response | decline unless explicitly authorized |
| `item/commandExecution/requestApproval` | command execution approval | command approval response | decline unless explicitly authorized |
| `applyPatchApproval`, `execCommandApproval` | legacy approval requests | legacy response schema | inspect and do not confuse with elicitation |

## Serena report-write allowlist

For a report-writing task whose exact target is `BEURAN_TOPIC_REPORT.md`, accept only:

- `serverName == "serena"` and `tool_title == "Replace Content"` and `tool_params.relative_path == "BEURAN_TOPIC_REPORT.md"`; or
- `serverName == "serena"` and `tool_title == "Replace In Files"` and `tool_params.paths_include_glob == "BEURAN_TOPIC_REPORT.md"` with an empty or identical `relative_path`.

Do not accept a generic tool name without checking the selector. Reject Playwright, unrelated paths, root grants, shell commands, session-wide approval, and persistent policy changes.

## Persistent listener pattern

A long-running broker should:

1. connect to the app-server Unix socket and complete the WebSocket handshake;
2. send `initialize`, then `initialized`, then `thread/resume` for the exact thread;
3. continuously read frames rather than blocking on a single RPC response;
4. reply to ping frames immediately;
5. inspect unsolicited request messages and respond immediately;
6. reconnect after closure with bounded backoff;
7. log only redacted request metadata (server, tool title, relative path, request id), not secrets or full research payloads.

When replacing a broker, kill the previous instance first to prevent two clients racing for one request. An approval response is not proof of execution; verify the tool completion event and independently check the output file.

## Observed Codex 0.147.0 behavior

- `approvalPolicy: "never"` did not suppress MCP elicitation.
- Serena `Replace Content` and `Replace In Files` requests were both surfaced through `mcpServer/elicitation/request`.
- An unrelated Playwright request was also surfaced through the same mechanism and had to be declined separately.
- A Serena call can still fail after approval for an execution-layer reason (for example, missing language-server state); approval and successful execution are separate facts.
