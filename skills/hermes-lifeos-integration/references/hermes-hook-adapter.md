# Hermes shell-hook adapter pattern for LifeOS Work hooks

Use this reference when wiring LifeOS's Claude-oriented work hooks into Hermes without installing a second gateway or scheduler.

## Event mapping

Hermes does not register Claude event names such as `UserPromptSubmit` or `SessionEnd` in `config.yaml`.

- LifeOS `ReminderRouter.hook.ts` (`UserPromptSubmit`) maps to Hermes `pre_llm_call`.
- LifeOS private `ULWorkSync.hook.ts` (`SessionEnd`) maps to Hermes `on_session_end`.

Hermes shell hooks receive a common envelope on stdin. For `pre_llm_call`, the original prompt is in `extra.user_message`. A ReminderRouter wrapper should invoke the LifeOS hook with:

```json
{"hook_event_name":"UserPromptSubmit","session_id":"<Hermes session_id>","prompt":"<extra.user_message>"}
```

ReminderRouter's output is a side effect (GitHub issue creation), so the adapter should return no blocking directive and preserve exit-zero/fail-open behavior.

For ULWorkSync, Hermes's `on_session_end` extras include task/turn/completion/interruption/model/platform facts, but not necessarily a Claude `transcript_path`. Confirm the private hook's actual input contract. If it requires transcript data, implement a Hermes-aware state/transcript reader or an explicit conversion; do not pass a guessed path.

## Config shape

Add only the exact wrappers to `<HERMES_CONFIG>` after they exist:

```yaml
hooks:
  pre_llm_call:
    - command: "<HERMES_HOME>/LIFEOS/adapters/reminder-router-hermes.py"
      timeout: 8
  on_session_end:
    - command: "<HERMES_HOME>/LIFEOS/adapters/ul-work-sync-hermes.py"
      timeout: 60
hooks_auto_accept: false
```

Hermes invokes commands with `shell=False` and JSON stdin. `matcher` is only meaningful for `pre_tool_call` and `post_tool_call`, not these lifecycle events.

## Approval and allowlist

The first-use approval is keyed by exact `(event, command)` pairs in `$HERMES_HOME/shell-hooks-allowlist.json`; prompt and session-end adapters require separate approvals. Gateway/non-TTY startup skips unapproved entries unless explicitly launched with `--accept-hooks`, `HERMES_ACCEPT_HOOKS=1`, or config `hooks_auto_accept: true`. Prefer one-time explicit acceptance; leave `hooks_auto_accept` false.

## Path audit

Before enabling ReminderRouter, inspect for Claude-specific defaults. The current LifeOS hook derives its idempotency file from `$HOME/.claude/LIFEOS/...` even if `LIFEOS_DIR` is set. Parameterize that state path to the real Hermes LifeOS root; do not create a fake `.claude` tree merely to satisfy the default.

ULWorkSync is private/principal-specific and may be absent from a public LifeOS checkout. Do not claim the SessionEnd adapter is complete until its source or a Hermes-native equivalent is available and tested.
