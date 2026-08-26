---
name: hermes-lifeos-integration
description: Use LifeOS with Hermes as the execution harness.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, lifeos, telos, isa, algorithm, integration, installation]
---

# Hermes + LifeOS Integration

Use this skill when the user asks to install LifeOS, run its setup/onboarding, integrate LifeOS into Hermes, or reconcile LifeOS with an existing Hermes installation.

## Architecture contract

- **Hermes remains the execution harness**: gateway, tools, skills dispatch, memory backend, MCP, plugins, cron, approvals, and messaging stay owned by Hermes.
- **LifeOS is the personal-context layer**: TELOS, ISA, Algorithm, personal USER tree, LifeOS runtime, and LifeOS-specific workflows.
- Do not present LifeOS as a replacement assistant or let its optional components silently take over Hermes capabilities.

## Required sequence

1. Read the official LifeOS install instructions and inspect the current release/repository before changing the machine.
2. Perform a read-only Hermes inventory: main config and env-paths; skills and external skill directories; memory provider and persistent context files; hooks and plugins; MCP servers; gateway status and platforms; cron jobs and delivery targets; profiles and relevant workspace/context files.
3. Back up every surface that could be touched, including the main config, env file, context files, skills, hooks, plugins, cron, memory directories, and profiles. Record the backup path and hashes for key files.
4. Check prerequisites and obtain the LifeOS payload. Use the official `DetectEnv` and `ScanConflicts` tools in read-only mode. Do not assume `~/.claude`; use the detected harness paths.
5. Explain overlap before enabling anything:
   - LifeOS hooks overlap with Hermes tool/approval/memory behavior;
   - LifeOS sidecar/plugin overlaps with Hermes plugin/config/security surfaces;
   - LifeOS Pulse/worksweep/derivedsync overlap with Hermes gateway/cron/background process management;
   - LifeOS skills may overlap with existing Hermes skills.
6. Install **Core first**, additively and idempotently. Use the LifeOS dry-run before `--apply`; never hand-copy over existing files. Keep USER data separate from the runtime and verify the symlink/user-tree contract.
7. Do not install hooks, shell launchers, settings integrations, LifeOS Hermes sidecar/plugin, Pulse, worksweep, derivedsync, or other persistent integrations without explicit user permission. A Core install without hooks must be reported as such, not described as always-on LifeOS.
10. When adapting LifeOS Claude hooks to Hermes shell hooks, do not copy Claude event names into Hermes config. Map `UserPromptSubmit` to Hermes `pre_llm_call` and `SessionEnd` to Hermes `on_session_end`, using a thin stdin-JSON adapter. Hermes places the user prompt in `extra.user_message`; convert it to LifeOS `{hook_event_name: "UserPromptSubmit", session_id, prompt}`. For session-end capture, verify whether private ULWorkSync requires a Claude `transcript_path`; Hermes does not provide one by default, so use a Hermes-aware reader or explicit transcript conversion.
11. Audit hard-coded Claude paths before enabling an adapter. If a hook derives state from `$HOME/.claude/LIFEOS` despite a `LIFEOS_DIR` override, parameterize the state path to the actual Hermes LifeOS root rather than creating a fake compatibility tree.
12. Register only exact adapter commands under `<HERMES_CONFIG>`, keep `hooks_auto_accept: false`, and approve exact `(event, command)` pairs through Hermes's shell-hook allowlist. Do not add a second gateway or overlapping LifeOS scheduler.
8. Run LifeOS Doctor after Core. Verify both the capability report and the manifest integrity (`Doctor.ts --verify`). Optional broken capabilities are not automatically Core failures; report their state and remediation separately.
9. Only after installation is verified, start the TELOS/onboarding interview one question at a time. Write only into LifeOS's USER tree; do not merge answers into Hermes MEMORY/USER or modify Hermes identity without a separate explicit decision.


## Canonical USER-tree on non-standard Hermes roots

A `LIFEOS/USER` symlink pointing to a separate canonical directory is an intentional architecture boundary, not an incomplete install. It keeps personal context outside the runtime and allows the runtime to be replaced or backed up independently. TELOS, identity, projects, and current-state files should be read from `USER/TELOS`, `USER/PRINCIPAL`, and the other USER subtrees; do not duplicate TELOS into a runtime-root `LIFEOS/TELOS` directory merely to satisfy a legacy path assumption.

The real risk is consumer path resolution. Before declaring the integration healthy, verify the symlink target and read `USER/TELOS/TELOS.md`, `USER/TELOS/PRINCIPAL_TELOS.md`, and `USER/TELOS/LIFEOS_STATE.json` through the active Hermes environment. Audit Pulse/Atlas/tools for literal `~/.claude/LIFEOS` or `join(homedir(), ".claude", "LIFEOS")` paths. Parameterize those consumers with `LIFEOS_DIR` or derive paths from the module/install root; do not create a fake Claude compatibility tree as the default fix. A module using `LIFEOS_DIR` can be healthy while a secondary collector still silently reads the wrong tree, so test the actual module entry points, not only the symlink.


Before enabling an optional LifeOS capability, classify its owner and substrate rather than trying to make every Doctor line green:

- **Hermes owns local execution**: gateway, tools, skills, memory, MCP, approvals, messaging, and Cron. LifeOS should not create a second gateway, sidecar, hook stack, or overlapping background scheduler without explicit approval.
- **LifeOS owns personal context**: TELOS, ISA, Algorithm, USER-tree structure, and related local knowledge workflows.
- **Arbol owns cloud execution**: long-lived Cloudflare Worker Actions/Pipelines/Flows, queues, webhooks, edge execution, and external security scans. Hermes can replace simple, local, low-frequency Arbol jobs with Cron + scripts, but it is not a replacement for a continuously running cloud substrate.
- **Atlas is an observation layer**: Cloudflare/GitHub collectors build a local asset graph; Hermes has no equivalent native graph. Treat Atlas as optional, not a Core dependency.
- **LifeOS Work System is GitHub-backed**: `gh` is the transport for work capture, sweeps, commitments, TASKLIST regeneration, and the Pulse Work tab. Hermes GitHub tools can perform individual operations, but do not silently claim to replace the full automated capture system.
- **Daily-task boundary**: for this principal, TickTick/Dida365 remains the daily task interface and execution surface. Do not mirror ordinary TickTick tasks into GitHub Issues. Use Issues for engineering/project context, acceptance criteria, and evidence; use TickTick for dates, reminders, and day-to-day completion. Any future GitHub↔TickTick connector must define stable IDs, idempotency, conflict/deletion semantics, and use the official Dida365 MCP for writes.
- **Native capture semantics**: `CAPTURE_NATIVE` is an optional WorkSweep filter for already-performed, lightweight engineering work that bypassed the full Algorithm/ISA flow. It is not intent prediction, task discovery, or TickTick ingestion. A qualifying native session must be `mode: native` and leave at least two artifacts beyond `ISA.md`; it may then become a `[Native]` Issue tagged `auto-native`. When enabling it, verify the implementation actually checks the config flag—configuration alone is insufficient.
- **Safe automation enablement**: before enabling Work System capture, back up the user Work config and capture code, run `WorkSweep.ts --dry-run`, enforce the configured repository boundary, then run one real sweep and inspect the resulting Issue list. On Linux/container installs without `systemd`, use Hermes Cron with a real script under `<HERMES_SCRIPTS>/` as the scheduler; do not claim a systemd timer is active when the binaries/session bus are absent. Keep `CAPTURE_NATIVE` and `CAPTURE_SWEEP` independently testable.

Use Hermes for local reports, notifications, RSS checks, and other simple scheduled jobs. Keep Arbol for always-on workers, high-frequency ingestion, webhook/queue workloads, globally distributed services, and outside-in cloud security checks.

## Credential and Doctor interpretation

A Doctor result is capability-specific, not a universal environment verdict. Separate these states before changing anything:

1. **Binary/tool present** — e.g. `gh` is installed and visible on PATH.
2. **CLI authenticated** — e.g. `gh auth status` succeeds for the active user.
3. **API credential present** — e.g. LifeOS's `CLOUDFLARE_API_TOKEN` is available to its configured env source.
4. **Different credential with a similar name** — `CLOUDFLARE_TUNNEL_TOKEN` configures a Tunnel and does not substitute for `CLOUDFLARE_API_TOKEN` used by Wrangler/Cloudflare API collectors.

When the user says a capability is already configured, verify the live source without echoing secrets: check the executable and PATH, inspect only env-key presence and permissions, run a redacted auth/status probe where safe, and distinguish absent, invalid, unauthenticated, and wrong-token-type. Never recover credentials from historical transcripts or session artifacts merely because a token-shaped string exists; only use an active, explicitly intended secret source.

For Cloudflare **account-owned API tokens**, a successful account-scoped endpoint such as `GET /accounts/<account_id>` or `wrangler whoami` is stronger evidence than assuming the user-token verification endpoint will accept the token. The `/user/tokens/verify` endpoint may return 401 for an otherwise usable account token. Test the exact read or deployment endpoints the selected workload needs, and report capability results rather than declaring the token invalid from the user-token probe alone.

Keep Cloudflare credentials split by blast radius: a read-only Atlas token in a mode-600 file used only by Atlas, and a separate Arbol-Deploy token used only for Wrangler/deployment. Do not place either token in Hermes's main config, do not merge them with `CLOUDFLARE_TUNNEL_TOKEN`, and never print or persist token values in reports. If a user sends a live token in chat, treat it as exposed and recommend revocation and rotation after the intended verification; do not silently treat chat history as a durable secret store.

Do not install optional Arbol/Cloudflare or Work-System integrations solely to make Doctor fully green. Ask whether the user wants the corresponding workload before adding API credentials, hooks, schedules, or cloud-side state.

If a generated artifact still resolves to a Claude path, isolate the workaround in the LifeOS staging/install process, create the expected compatibility directory only if needed, and document it in the session reference. Never alter Hermes's own config merely to satisfy a LifeOS default.

### Cloudflare tool-path compatibility

Do not assume `bunx` exists just because Bun is installed. When Wrangler is not a global binary, use `bun x wrangler ...`; Doctor/probes should select `wrangler`, then `bunx`, then `bun x`. A separate `LIFEOS_ENV_FILE` override is a safe way to give Atlas/Doctor a permission-scoped env file without modifying Hermes's env or config.

In this deployment, Cloudflare account credentials are intentionally kept outside Hermes's generic `<configRoot>/.env`:

- read-only Atlas source: `<HERMES_HOME>/.lifeos/atlas.env`
- Arbol source: `<HERMES_HOME>/.lifeos/arbol.env`
- both should be mode `0600`; never print token values

`Doctor.ts` resolves `CLOUDFLARE_API_TOKEN` from the process environment or `LIFEOS_ENV_FILE`, then falls back to `<configRoot>/.env`. Therefore a default Doctor run can report a false `cloudflare: broken` when the LifeOS-scoped env is present but the generic env is intentionally empty. Verify with the intended source instead of copying the token into Hermes:

```bash
LIFEOS_ENV_FILE=<HERMES_HOME>/.lifeos/atlas.env \
  bun "$LIFEOS_DIR/TOOLS/Doctor.ts" --json --no-network
LIFEOS_ENV_FILE=<HERMES_HOME>/.lifeos/atlas.env \
  bun "$LIFEOS_DIR/TOOLS/Doctor.ts" --json --network
```

The honest success evidence is `CLOUDFLARE_API_TOKEN set, Bun/Wrangler reachable` plus `wrangler whoami OK` (or an equivalent scoped account API call). A Tunnel token is not an API token, and an account-owned token should be tested against the account/resource endpoints the workload actually needs. Keep the separate Atlas/Arbol files and do not merge their secrets into LifeOS USER context.

## Authenticated GitHub source inspection

When a LifeOS refresh or profile update points to a GitHub repository, treat repository access as a capability that must be verified before interpreting the source. Do not rely on `command -v gh` alone or on an unauthenticated HTTP/API response: a private repository commonly returns `404` to unauthenticated requests.

- Resolve the CLI from the active Hermes environment. In the current aBER deployment, the authenticated CLI is `<HERMES_HOME>/bin/gh` and is not on the default `PATH`; use `GH=<HERMES_HOME>/bin/gh` when PATH lookup does not find it.
- Run `"$GH" auth status` with credentials redacted, then inspect read-only metadata with `"$GH" repo view`.
- For project evidence, read the raw README, recursive default-branch tree, and relevant source files with `"$GH" api`; do not commit, push, or change repository state unless explicitly authorized.
- Record the evidence boundary precisely: README and source structure support claims about documented scope and implementation components, but not final metrics, publication status, awards, or thesis outcomes unless those are independently present and verified.
- Keep authenticated URLs, tokens, cookies, and token scopes out of LifeOS files and user-facing reports.

See `references/context-refresh-derived-sync.md` for the source-first refresh recipe and the authenticated GitHub CLI path workaround.

## Communication contract

For integration decisions, lead with the conclusion and explain the boundary in connected prose. Use a compact table only when it materially clarifies permissions or ownership; do not turn every answer into a long checklist. Distinguish verified facts from recommendations and keep credential names/paths useful without exposing values.

For LifeOS interviews and sensitive personal-context collection, use a one-question-at-a-time conversational flow: ask exactly one short, concrete question, wait for the answer, persist only what the principal explicitly confirms, then ask the next question. Do not send a long questionnaire or infer missing health, financial, medical, relationship, or routine details from templates or device data. When the principal says a long message is difficult to navigate, treat that as a format correction and keep subsequent prompts short enough for Telegram.

For LifeOS interviews and sensitive personal-context collection, use a one-question-at-a-time conversational flow: ask exactly one short, concrete question, wait for the answer, persist only what the principal explicitly confirms, then ask the next question. Do not send a long questionnaire or infer missing health, financial, medical, relationship, or routine details from templates or device data. When the principal says a long message is difficult to navigate, treat that as a format correction and keep subsequent prompts short enough for Telegram.

## Verification checklist

- LifeOS skill directory exists in the intended Hermes skills mount.
- LIFEOS runtime exists under the intended Hermes config root.
- USER tree exists outside the runtime and the runtime USER path resolves to it.
- Dependencies required by the runtime are installed.
- Existing Hermes config, memory, skills, MCPs, plugins, gateway, cron, and hooks remain present and unchanged unless explicitly approved.
- Doctor report exists and has a valid integrity check.
- Hooks and optional enhancements are either explicitly enabled and tested or clearly still off.
- Onboarding has not begun before Core verification.

## Hermes-container integration lessons

- Treat the public LifeOS checkout as incomplete by design: private principal-specific components such as `_ULWORK`, `ULWorkSync`, `RegenerateTasklist`, and TASKLIST templates may be omitted. Do not report them as installed because documentation references them; either obtain the private payload or build a small Hermes-aware replacement with the same safety contract.
- A LifeOS Claude hook is not a Hermes hook. Use Hermes event names and stdin envelopes, then adapt them: prompt capture should use `pre_llm_call` and `extra.user_message`; artifact capture should use `post_tool_call`/`post_llm_call`; final sync should use `on_session_end`. Do not register `UserPromptSubmit`, `SessionEnd`, or `Stop` in Hermes config.
- Installing a hook file does nothing until the exact command is added to the active Hermes config and the exact `(event, command)` pair is allowlisted. Run `hermes hooks list` and `hermes hooks doctor`; after editing an allowlisted script, refresh/re-approve its allowlist entry before relying on it. Keep `hooks_auto_accept: false` and approve only the intended adapters.
- `CAPTURE_NATIVE` needs both configuration and implementation enforcement. The SessionEnd adapter must read the flag, require a conservative artifact threshold, redact secrets, be idempotent, fail open, and write only to the designated private Work repo. Test the complete path with a synthetic lifecycle payload and inspect the resulting Issue, not just a successful process exit.
- In a non-standard Hermes root, set and propagate `LIFEOS_DIR` through Pulse, Work, hooks, and generators. Audit all hard-coded `~/.claude/LIFEOS` paths, including secondary modules; a daemon can start successfully while a child module still reads the wrong tree. Also force the runtime's GitHub credential environment (`HOME`/`GH_CONFIG_DIR`) for Bun-spawned `gh` children; otherwise a container's root HOME can make Work refresh silently use the wrong config. A foreground timeout is not proof that Pulse is supervised—verify a persistent PID/health endpoint or explicitly call it a foreground smoke test. In s6 containers, prefer a real service slot or a Hermes Cron watchdog that checks `/api/work`, recycles stale Hermes-owned Pulse processes, and verifies `POST /api/work/refresh` returns `ok: true`; do not mistake a surviving PID for a healthy listener.
- Keep optional capability work separate from Core integration. Codex is an optional external review/coding lane; voice can remain disabled; Fabric is a convenience fallback. Install requested utilities only after verifying the actual binary and library/runtime path, then rerun Doctor. Do not chase a fully green Doctor report by enabling unrelated services.
- Populate USER context from high-confidence existing facts only. Mark drafts and unresolved identity, dates, locations, goals, and research direction for later review. Never copy tokens, account credentials, private contact details, financial data, or admissions documents into LifeOS context files.

### Principal/DA identity and context reconciliation

When reconciling LifeOS with an existing Hermes profile, keep the principal and the DA as separate identities. Confirm the mapping explicitly before writing: the principal is the person being served; the DA is the assistant's name. Do not derive either name from the product name or an old placeholder.

When the principal corrects identity or current academic/work state, update the coordinated source set rather than one file: `USER/ABOUTME.md`, `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md`, `USER/DIGITAL_ASSISTANT/DA_IDENTITY.md`, `USER/CONFIG/LIFEOS_CONFIG.toml`, `USER/PROJECTS.md`, and the canonical `USER/TELOS/TELOS.md`. If Pulse has a duplicate display-name field, update it too. Remove obsolete exploratory targets from active routing and mark them as historical only when useful; do not retain old professor/programme names as current goals after the principal says they were not finalized.

Record current admissions state with explicit status (pending result, did not advance, examination pending) and keep pessimistic forecasts labeled as assessments rather than facts. Record a confirmed next application cycle separately from unresolved programme/supervisor choices. Regenerate derived outputs such as `PRINCIPAL_TELOS.md` after editing the TELOS source, then verify the identity mapping, status wording, stale-target absence, and generated-summary timestamp. Never infer or fill sensitive health, finance, or relationship data during this pass.

See `references/principal-context-reconciliation.md` for the compact checklist and verification contract.


### Current-status correction and derived Work-System reconciliation

When the principal corrects an academic or application status, update the canonical USER sources and the execution/task layer together. A status such as “written exam completed, waiting for interview” must replace stale “exam pending” or preparation wording everywhere it is active; keep forecasts explicitly uncertain. If the principal names a current professor contact, record the exact institution and professor name, while keeping programme, supervisor relationship, and admission outcome unconfirmed until explicitly established.

For a LifeOS Work System issue linked to a Dida365 parent task, inspect the live GitHub Issue body and the linked Dida365 parent plus child tasks before changing anything. The Issue may be auto-generated and may only be a progress mirror, not an independent user goal. Update the Dida365 parent through the official MCP, complete only the clearly finished phase task, preserve the actual pending phase, run the approved bridge sync, and then verify the Issue body and proposal file. Do not leave a stale “exam node” as the next step after the principal says the exam is over; rename or replace it with the interview/follow-up phase while retaining any genuinely pending child tasks.

After source edits, regenerate `USER/TELOS/PRINCIPAL_TELOS.md` with `GenerateTelosSummary.ts`, scan active USER files for stale institution names, programme statuses, and professor names, then run the Hermes proactive-state probe so the next Telegram diff reflects the corrected state. Keep a timestamped backup manifest with SHA-256 hashes before edits.


Before continuing a LifeOS interview or writing a derived summary, perform a source-first pass:

1. Read the relevant canonical USER files and any connected data summaries already present (for example, `HEALTH/HEALTH.md`, `HEALTH/current.json`, `TELOS/CURRENT_STATE/*`, and provider data under `USER/DATA/`).
2. Do not ask the principal again for facts already explicitly recorded. If a domain has an automated source (for example, Apple Health for sleep or Trakt for structured viewing history), use that source for ongoing monitoring and ask only for missing context or interpretation.
3. Treat principal corrections as canonical display/context mappings, not as incidental conversational notes. Preserve the provider's raw value separately when useful, and apply the confirmed user-facing label in summaries.
4. When the principal says an integration was already configured, inspect the documented credential/config sources before reporting it as absent. Verify key presence, file permissions, and intended credential type without printing values. A Cloudflare Tunnel token is not a Cloudflare API token.
5. For a configured Cloudflare account, use the scoped `atlas.env`/`arbol.env` source when present, run read-only API inventory calls, and record resource names/counts and mappings—not tokens, secret values, KV contents, database contents, or source code. A useful inventory covers Pages projects, Worker scripts, Worker custom domains, KV namespaces, R2 buckets, D1 databases, and zones.

This prevents repeated questions, stale template-driven claims, and false "not configured" reports after the principal has already supplied a working integration.
 Keep the roles explicit: the principal's name belongs in `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md` and `LIFEOS_CONFIG.toml [principal]`; the DA's name belongs in `USER/DIGITAL_ASSISTANT/DA_IDENTITY.md`, `LIFEOS_CONFIG.toml [da]`, and any active Pulse DA display setting. Do not swap the two because the Telegram handle, display name, or project name is ambiguous.

For admissions or other time-sensitive plans, record the concrete current state and uncertainty separately: each programme's actual status, the next application cycle, hard score/date thresholds, and whether a target is confirmed or merely exploratory. Remove stale exploratory supervisors/programmes from active routing and TELOS goals when the principal says they are no longer targets; historical research may remain only in a clearly historical location. Never turn a pessimistic forecast into a confirmed result.

Use this write/verify contract:

1. Back up every source and derived file that will change, with hashes.
2. Update the canonical USER sources first: identity, ABOUTME, PROJECTS/routing, and unified `TELOS/TELOS.md`.
3. Preserve sensitive domains such as health, finances, and relationships as templates until the principal supplies them; do not infer or populate them from generic memory.
4. Regenerate derived artifacts such as `PRINCIPAL_TELOS.md` with the repository's generator rather than hand-editing them.
5. Search active USER/runtime files for stale names, old targets, and contradictory DA settings.
6. Read back the changed files and assert the principal/DA names, dates, statuses, thresholds, and removal of stale targets before reporting completion.

A useful correction is a durable fact when it changes future routing (for example, principal = aBER and DA = Orien), but the canonical LifeOS files remain the source of truth for the active context.

## Supporting detail

See `references/lifeos-hermes-install.md` for a concrete release/tooling compatibility record, verification commands, and overlap decisions. Treat it as implementation evidence, not as a reason to assume the same paths on another machine.

See `references/context-refresh-derived-sync.md` for the aBER-specific LifeOS context refresh contract: source-first USER reads, public `/uses/` ingestion into gear/tech files, canonical TELOS priority over legacy templates, derived summary/state regeneration environment variables, and status normalization rules.

See `references/principal-context-correction.md` for the detailed backup, source-update, derived-regeneration, and stale-reference verification pattern used when the principal corrects identity, admissions status, or dated goals.

See `references/apple-health-webdav-hae-v2.md` for the verified iPhone Shortcut/WebDAV two-file workflow, actual HAE v2 field mappings, sleep-day association, idempotent merge rules, and Hermes-path pitfalls.
