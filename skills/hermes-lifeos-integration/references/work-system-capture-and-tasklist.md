# LifeOS Work System capture, TASKLIST, and Hermes hook boundaries

Use this reference when turning on LifeOS Work System capture inside a Hermes-first Linux/container install.

## System-of-record split

- GitHub Issues in the configured private Work repo are the durable project/work ledger: context, acceptance criteria, evidence, comments, labels, and TASKLIST generation.
- TickTick/Dida365 remains the principal's daily execution UI. Do **not** mirror ordinary TickTick tasks into GitHub Issues, and do not implement GitHub↔TickTick sync unless the user explicitly asks for that connector and conflict semantics.
- Restrict GitHub writes to the designated Work repo. Repository inspection is not authorization to edit other repos.

## WorkSweep scheduling in Hermes containers

LifeOS launchd/systemd installers are not the right default in a Hermes Linux container. Prefer a Hermes Cron `no_agent=true` script that exports the explicit runtime paths:

```sh
export PATH=<HERMES_HOME>/bin:<HERMES_HOME>/.local/bin:/usr/local/bin:/usr/bin:/bin
export HOME=<HOME>
export LIFEOS_DIR=<HERMES_HOME>/LIFEOS
export CLAUDE_CONFIG_DIR=<HERMES_HOME>
exec <HERMES_HOME>/.local/bin/bun --smol <HERMES_HOME>/LIFEOS/TOOLS/WorkSweep.ts --since 24h --max-create 10
```

Keep the cron delivery `local` unless the user wants notifications; WorkSweep can legitimately print nothing on no-op runs.

## TASKLIST regeneration

Public LifeOS releases may not include the private work-tracking skill. `WorkSweep.ts` currently probes for:

```text
$HOME/.claude/skills/_ULWORK/Tools/RegenerateTasklist.ts
```

If the user asks for the full Work Tracking/TASKLIST layer and the private skill is absent, create a minimal private `_ULWORK` tool only after the Work repo is configured and privacy-verified. The tool should:

1. Read `LIFEOS/USER/WORK/work_repo.json`.
2. Fetch live Issues via `gh issue list --repo <repo> --state all --json ...`.
3. Write local `LIFEOS/USER/WORK/TASKLIST.md` grouped by status/source.
4. With an explicit `--commit-push`, update `TASKLIST.md` in the configured Work repo using `gh api repos/<repo>/contents/TASKLIST.md`.
5. Log one JSON line under `LIFEOS/MEMORY/OBSERVABILITY/`.

Do not use this as a TickTick/Dida365 bridge; it is a GitHub-Issue reader.

## Hermes hook adapter cautions

Hermes shell-hook event names are lowercase (`post_tool_call`, `post_llm_call`, `on_session_end`, etc.); Claude event names (`UserPromptSubmit`, `SessionEnd`, `Stop`) do not belong in `<HERMES_CONFIG>`.

For reminder/prompt capture, prefer an event that carries prompt text directly. In Hermes shell hooks, lifecycle kwargs are serialized under `extra`; `post_llm_call` includes `extra.user_message` and `extra.assistant_response`. Gateway `pre_gateway_dispatch` carries the `MessageEvent` object in `extra.event`, which may be stringified by `default=str`; parsing `event.text` out of a repr is only a stopgap. For production-grade routing, use a small Hermes plugin or a hook event with direct prompt text.

For Native work capture, a robust Hermes-native bridge is two-stage:

- `post_tool_call` / `post_llm_call`: write a bounded, redacted local session trace of meaningful artifact-producing actions.
- `on_session_end`: if `CAPTURE_NATIVE` is true and the trace has enough artifact signal, create or update a `[Native]` Issue in the configured Work repo.

The bridge must fail open, redact token-shaped values, and never infer permission to write outside the Work repo.

## Cloudflare capability probing

If Cloudflare tokens already exist in scoped LifeOS env files, do not copy them into Hermes config. Use `LIFEOS_ENV_FILE=/path/to/scoped.env` for Doctor/Wrangler probes, then verify the exact endpoint needed (`wrangler whoami` is enough to prove Wrangler can use the token). Keep Tunnel tokens separate from API tokens.

## Optional binaries

Missing `codex`, Interceptor runtime, voice, Fabric, jq, Chromium, or yt-dlp are capability states, not Core install failure. Install or wire only the capabilities the user actually wants. Codex is an optional external coding/audit lane, not required for ordinary Hermes execution.
