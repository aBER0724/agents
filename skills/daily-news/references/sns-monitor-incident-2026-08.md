# SNS Monitor Incident Reference — 2026-08

## Validated failure

The `sns-monitor` cron was running `run_monitor.sh`, but Cobalt repeatedly failed before the monitor could collect posts. The cron artifact reported:

```text
Script exited with code 1
Cobalt still unhealthy after source start attempt.
```

The durable cause was a minimal cron `PATH`: the wrapper called `ensure_cobalt.sh`, which tried to launch Cobalt via `corepack pnpm`, but `corepack` was not available in cron's environment. The source log showed repeated Cobalt starts followed by termination; this was not a monitor filtering or Twitter/X content issue.

## Validated repair

Both wrapper copies must export the Node/NVM toolchain before invoking `ensure_cobalt.sh`:

```bash
export PATH="<HOME>/.nvm/versions/node/v22.22.2/bin:<HOME>/.local/bin:$PATH"
```

The copies are:

- `<HOME>/konatsu-monitor/run_monitor.sh`
- `<HERMES_SCRIPTS>/run_monitor.sh`

After the repair:

1. Start Cobalt from `<HERMES_HOME>/cobalt-app` with the Node/Corepack toolchain available.
2. Verify `GET http://127.0.0.1:9666/` returns HTTP 200.
3. Run `./run_monitor.sh` from `<HOME>/konatsu-monitor`.
4. Require exit code `0` and a terminal result such as `=== Done. Total sent: N ===` or an explicit no-new-post result.
5. Keep the SNS cron `deliver` on the operator's PM (`telegram:5143065116`), separate from the actual post destination in `config.yaml` (`@OrienDaily`).

## Alerting lesson

A script-driven cron may have an empty `prompt_preview`; that is not by itself an error. The important checks are the script exit code, cron artifact, monitor log, and actual `deliver` target. Failure alerts must go to PM; a test-channel deliver silently violates the operator workflow.

## Scope

This reference records the reusable diagnosis and repair path, not transient Cobalt downtime or a missing credential. Do not treat a missing token or a one-off process exit as a permanent tool limitation.
