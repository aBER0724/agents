# Pulse Work in a Hermes Container

## Verified integration pattern

When LifeOS Pulse runs under Hermes with a nonstandard root (for example `HOME=<HOME>`, Hermes config under `<HERMES_HOME>`, LifeOS under `<HERMES_HOME>/LIFEOS`), treat these as separate checks:

1. **Path propagation**
   - Set `LIFEOS_DIR` explicitly for Pulse, Work, hooks, and generators.
   - Audit secondary Pulse modules for hard-coded `~/.claude/LIFEOS` paths; fixing only `pulse.ts` is insufficient.
   - Work cache should live under `${LIFEOS_DIR}/PULSE/state/work-cache.json`.

2. **GitHub child-process environment**
   - Hermes containers may run a gateway with `HOME=<HERMES_HOME>` or a Pulse child with `HOME=/root` even though the active `gh` credentials belong to the `hermes` home.
   - For Bun-spawned `gh`, pass an explicit environment such as:
     ```ts
     env: {
       ...process.env,
       HOME: "<HOME>",
       GH_CONFIG_DIR: "<HOME>/.config/gh",
     }
     ```
   - Verify with `gh issue list --repo <designated-private-repo> ...` under the exact child environment, not only from the interactive shell.

3. **Work API checks**
   - `GET /api/pulse/health` proves the daemon is listening, but not that GitHub Work refresh works.
   - Use `POST /api/work/refresh`; require `{ok:true}` and a fresh `lastFetch`.
   - Then query `GET /api/work` and verify `repo`, column counts, `stale:false`, and `lastFetch`.
   - A surviving Pulse PID with a closed port or stale cache is a false positive.

4. **s6/container supervision**
   - `/run/service` is an s6 scan directory and is ephemeral across container restarts.
   - A dynamically added service may have root-owned supervisor internals that an unprivileged session cannot remove or control. Do not repeatedly mutate a damaged slot.
   - If a clean s6 slot is available, its run script should set explicit paths and invoke:
     ```sh
     exec /command/s6-setuidgid hermes <HERMES_HOME>/.local/bin/bun --smol "$LIFEOS_DIR/PULSE/pulse.ts"
     ```
   - Always verify process owner, health endpoint, port, and Work refresh after changes.
   - If the environment cannot provide a durable static s6 service, use a real Hermes Cron script under `<HERMES_SCRIPTS>/` as a fallback watchdog. It should remain silent when healthy, check `/api/work`, recycle only stale Hermes-owned Pulse processes, start Pulse only when needed, and verify recovery.

5. **Watchdog schedule**
   - Use a no-agent Hermes Cron watchdog at a modest interval (for example every 5 minutes), delivered locally.
   - The script must set `HOME`, `HERMES_HOME`, `LIFEOS_DIR`, `CLAUDE_CONFIG_DIR`, `GH_CONFIG_DIR`, and `PATH` explicitly.
   - Do not attempt Docker-in-Docker or a second gateway.

## Common false-success signals

- Pulse log says `HTTP server listening` but the process later retains a PID with no port.
- `/api/work` returns cached issues while `stale:true`; this is not a live refresh.
- Interactive `gh auth status` works but Bun-spawned `gh` fails because the child inherits `HOME=/root`.
- `GET /api/work/refresh` is used even though the endpoint is POST-only; it returns no meaningful verification.
- A foreground `timeout 15s pulse.ts` proves startup only, not persistence.

## Safety boundaries

- Keep the Work repository write scope limited to the configured private LifeOS repo.
- Do not add TickTick/Dida365 synchronization as part of Pulse Work repair.
- Do not enable voice just to make Pulse logs green.
- Do not delete or alter unrelated s6 services.
