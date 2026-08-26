# Local Proxy and Remote Control Reference

## Validated protocol shape

For Codex routed through CC Switch:

```text
Codex client (Responses over HTTP)
  -> http://127.0.0.1:15722/v1
  -> CC Switch transforms Responses to upstream Chat Completions
  -> selected OpenAI-compatible provider
```

Keep the Codex client configuration as `wire_api = "responses"`. Select the upstream Chat Completions route using CC Switch provider metadata such as `apiFormat = "openai_chat"`. If the bridge/upstream does not accept Responses WebSocket, set `supports_websockets = false`; Codex then uses HTTPS without the repeated WebSocket fallback warnings.

## Validated checks

- `cc-switch proxy show`: confirms the proxy is running and Codex route is enabled.
- TCP/HTTP probe: `GET http://127.0.0.1:15722/v1/models` confirms the listener responds without exposing credentials.
- `codex doctor`: confirms `supports websockets: false` and HTTP reachability.
- Minimal smoke test: `codex exec ... 'Reply with exactly CODEX_READY and nothing else.'` must exit 0 and return the exact marker.

## Remote visibility

`codex exec` is a local process. It does not become a task in ChatGPT Remote Control. Remote visibility requires the app-server daemon to be running and a fresh `codex remote-control pair` code to be entered in the Remote UI. Pairing the environment does not automatically import or display a local `exec` process; run the task from the Remote session if it must appear there.

## Research artifact verification

For long research runs, a progress trace, search-tool completions, or a running process is not sufficient. Require a stable prompt file and a named report artifact. After exit, verify the artifact exists, has nonzero size, and contains the expected sections and sources. Do not report completion when the artifact is missing.

## Known recoverable setup pitfalls

- A prompt stored only under `/tmp` may disappear before a retry. Keep the canonical prompt in the workspace.
- Codex sandbox namespace creation can fail on hosts that disallow unprivileged user namespaces. If the user authorizes a less restrictive execution mode, label the trade-off and still verify the output artifact.
- CC Switch-imported legacy skill files may lack Codex YAML frontmatter. Treat this as a skill-loading warning distinct from API routing; inspect or repair the skill source separately.
