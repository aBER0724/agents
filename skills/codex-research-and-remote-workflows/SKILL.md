---
name: codex-research-and-remote-workflows
description: "Use for Codex research, local proxy, or Remote Control."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [codex, research, remote-control, local-proxy, chat-completions, verification]
---

# Codex Research and Remote Workflows

## When to Use

Use this skill by default for all research and coding-related tasks when Codex is available, including literature review, proposal discovery, implementation, debugging, testing, and code review. Prefer Codex's installed task-specific skills and Remote Control-visible execution; use Hermes for orchestration, monitoring, approvals, and independent verification. Also use this skill for other long-running work through a local OpenAI-compatible route or through Codex Remote Control.

Use the companion references `references/local-proxy-and-remote-control.md` and `references/codex-research-freshness-and-turn-identity.md` for the validated protocol chain, current-year coverage, stale-turn defense, and scoped approvals.

## Core distinction: three independent layers

Keep these layers separate in both configuration and reporting:

1. **Codex client protocol** — what the Codex CLI sends to its configured endpoint. For a local CC Switch bridge, keep the client-facing protocol as Responses when the bridge accepts Responses requests.
2. **Upstream provider protocol** — what CC Switch sends to the selected provider. If the provider only accepts Chat Completions, configure the provider metadata as `openai_chat`; let CC Switch transform Responses requests into Chat Completions.
3. **Remote visibility** — whether a task is visible in ChatGPT Remote Control. A local `codex exec` process is not a Remote Control task and will not automatically appear in the Remote UI.

Never infer success in one layer from success in another. A successful local smoke test does not prove Remote Control visibility; a connected Remote Control daemon does not prove a research artifact was produced.

## Workflow

### 1. Load the task-specific research skills

Before launching Codex, load the relevant research skills explicitly. Resolve ambiguous duplicate names by using the categorized path, especially when both a general skill and a `skills-codex/` variant exist. Typical combinations are:

- professor/lab investigation: `jp-lab-deep-investigation`, `jp-university-professor-search`
- literature review: `research/skills-codex/research-lit`, `research/skills-codex/semantic-scholar`
- idea refinement: `research/skills-codex/research-refine`
- novelty: `research/skills-codex/novelty-check`
- evidence discipline: `grounded-citations`, `citation-audit`

Pass the actual scope, user background, output language, source requirements, and non-goals into the Codex prompt. Do not assume that a skill being installed in CC Switch means it is visible to the current Codex session; inspect the Codex skill directory or have Codex report what it loaded.

Do not cripple Codex by globally disabling useful tools merely to avoid earlier sandbox or approval failures. For research and coding, allow local skill reads, public web/API research, workspace file operations, code execution, and browser/MCP tools when available. Apply least privilege by scope, not by blanket tool denial: protect credentials, system/config files, unrelated workspaces, external side effects, unauthorized security testing, and session-wide permission grants; review sensitive requests individually and preserve the agent's ability to recover from tool failures.

### 1a. Delegate long-running Codex work

For any Codex research or Remote Control task expected to run longer than a short smoke test, use a `delegate_task` child as the Codex operator. Keep the parent Hermes conversation free to monitor the child, inspect app-server state, handle narrowly scoped approvals, and independently verify artifacts. Do not block the parent turn on a long-running foreground launcher or approval poller. The child must receive the complete task context, thread ID/workspace, skill paths, approval scope, and verification criteria; it must report concrete handles and status rather than only intentions.

The parent should:
1. dispatch the child;
2. monitor the child result and any durable process separately;
3. inspect approval requests before accepting them;
4. **wait for the Codex Remote Control turn to emit `turn/completed` before doing post-processing, independent verification, or delivery;**
5. verify the target file, size, and readable content independently after completion;
6. terminate stale approval brokers or launchers after the task ends.

Do not run Hermes-side replacement research, coding, typesetting, or artifact generation while Codex is still in progress. A timeout, missing artifact, or stale progress message is not completion. If Codex has not emitted `turn/completed`, report the blocked/incomplete state and either continue monitoring or ask the user before switching to a fallback. A fallback is permitted only after explicit user authorization or after Codex has conclusively failed and the user has requested recovery.

**Approval-broker implementation requirement:** For `mcpServer/elicitation/request`, inspect `params._meta.tool_params` first; do not read only `params.tool_params`. For command approvals, inspect `params.command`, `params.cwd`, and the structured command actions. Apply an exact allowlist for the requested workspace and operation, then send one-shot `{"action":"accept"}` or `{"action":"decline"}`. Never use `acceptForSession` automatically. Include workspace-local read commands (`cat`, `sed`, `ls`, `wc`, `stat`) when the task explicitly permits source inspection, and include the actual compiler path or wrapper used by the environment when allowing compilation. Log the approval decision and wait for the resulting `item/completed` event; an approval response alone is not execution evidence.



**Broker durability and approval-shape lesson:** For long document turns, run exactly one persistent broker in a separately tracked background process and keep its stdout/event log durable. If the user gives an exact output-file whitelist, store broker logs/transcripts outside that workspace (for example under `/tmp` or the delegation cache), never as an unlisted workspace file. Before accepting a command, inspect `params.command`, `params.cwd`, and every structured `commandActions` entry; do not authorize from a loose substring such as `python`, `typst`, or a filename alone. For MCP elicitation, read `params._meta.tool_params` first and validate the exact operation plus target path. If the broker must be restarted, terminate the old listener before reconnecting, then resume the same thread and monitor the same turn; never launch a second turn as a recovery shortcut. A reconnect loop must preserve the already-captured fresh `turn_id` and must never call `turn/start` again after the first successful start. A tool-call or polling budget exhaustion is not a Codex completion signal: preserve the event log, reconnect or continue monitoring in a later step, and only report success after the matching `turn/completed` event plus independent artifact checks. If the turn ends before a working write/compile/verification path is found, do not convert the attempted recovery sequence into a validated workflow or fabricate a completion marker.
**Approval and verification recovery:** Run only one approval/monitor client for a thread/turn; terminate stale listeners before reconnecting, because competing WebSocket consumers can race and make a correct request appear randomly rejected. Separate approval by protocol: `mcpServer/elicitation/request` requires `{"action":"accept"}`, while `item/commandExecution/requestApproval` uses `{"decision":"accept"}`. Validate the effective workspace, exact target filenames, and operation semantics—not just a substring such as `typst` or `python`. The allowlist must include the actual compiler path/wrapper and the exact read-only verification commands the prompt requires, otherwise Codex may finish the artifact but be unable to verify it. Capture the fresh turn ID from the `turn/started` event immediately and carry it through every approval, event-log query, completion marker, and final report. If the first listener output omits the ID, do not write `unknown`: inspect the durable event log or reconnect the same listener until the matching `turn/completed` event yields the exact ID. Treat a completion marker containing `turn_id: "unknown"` as an incomplete verification artifact even if compilation succeeded; update only the marker (within the authorized target scope) after the exact event is confirmed. When a listener wrapper times out, leave the underlying listener/turn running and reconnect or poll the same thread/turn rather than killing it or starting a duplicate fresh turn.

For PDF checks, normalize extracted whitespace before testing phrases that may cross a line break (for example `24个月` or a long Chinese title). Do not mutate the research document, append a synthetic footer, or weaken the content merely to satisfy a brittle raw-string check. Report raw and normalized checks separately, and only claim a keyword passed when the chosen check is explicitly stated. A completion marker must be written only after the same turn emits `turn/completed`; it must record actual compile status, artifact hashes/bytes, and any verification caveat.
### 1b. Verify the active Codex model before every launch

Before starting or resuming a Codex turn, read the active Codex config and verify the effective `model` and `model_reasoning_effort`. Treat a user-selected model/effort as a durable default for future research and coding tasks; do not infer the model from an older rollout log or from the parent Hermes model. Record the effective model and effort in the child handoff and final verification. If the requested model is not present in the catalog or the requested reasoning level is unsupported, stop and report the mismatch before launching.

### 1c. Separate independent topic framing from lab fit

When reviewing a proposed graduate research topic for a named supervisor, run two tracks instead of reverse-engineering a topic from the lab webpage:

1. **Independent core** — state the general scientific problem, one primary mechanism, the minimum experiment, non-goals, and what remains valid if the supervisor or application domain changes.
2. **Lab fit** — map the core to the supervisor's verified publications, datasets, platforms, and open research directions.

Explicitly test for overfitting to the lab: compare a general title with a lab-specific title, identify which keywords are only application context, and mark direct overlap versus adjacent inspiration. Do not claim that a supervisor has worked on a method (for example calibration, uncertainty, abstention, or conformal prediction) unless a source directly supports it. The final review should recommend a portable thesis formulation, a concise supervisor-contact formulation, and the questions needed to check unpublished overlap/resources.

### 2. Persist the prompt and output contract

For work longer than a short smoke test:

- Store the prompt in a stable workspace file, not only in `/tmp`.
- State the exact required artifact path, e.g. `BEURAN_TOPIC_REPORT.md`.
- Require source URLs/DOIs, a distinction between official sources, peer-reviewed papers, and preprints, and explicit `unverified` labels.
- Tell Codex not to modify credentials, configuration, unrelated code, or remote resources.
- Add a recovery instruction: if a tool or sandbox fails, continue with available sources and still save the report; do not stop at a progress update.

A progress message such as “literature scan completed” is not completion evidence. The artifact must exist and be independently inspected after the process exits.

### 3. Configure a local CC Switch route safely

Before changing routing configuration:

1. Back up the Codex live config and CC Switch database.
2. Record SHA-256 hashes in the backup directory.
3. Enable only the requested app route, normally Codex on `127.0.0.1`.
4. Verify the local proxy listener and `/v1/models` or another non-secret HTTP probe.
5. For an upstream Chat Completions provider, set provider metadata to `apiFormat = "openai_chat"` while leaving Codex's client-side `wire_api = "responses"`.
6. Preserve the selected reasoning capability only when the upstream actually supports it; configure the thinking parameter, effort parameter, value mapping, and output format explicitly.
7. If the upstream or local bridge does not support Responses WebSocket, set `supports_websockets = false` and use HTTPS. This is a protocol capability setting, not a reason to change the client protocol to Chat Completions.
8. Restart the CLI client or start a fresh Codex process after live config changes.

Do not print API keys, OAuth tokens, passwords, cookies, or authorization headers. Redact them in logs and summaries.

### 4. Run two separate verifications

**Remote daemon preflight:** before attempting a thread resume, run `codex remote-control start --json` and record the returned `environmentId`, daemon status, and socket path. `status: "alreadyRunning"` is a healthy idempotent result; do not restart an already-running daemon or create a second app-server proxy. Generate a pairing code only when a human Remote UI pairing is actually required. This preflight proves daemon availability, not thread execution.

**Local execution verification:** run a minimal prompt such as `Reply with exactly CODEX_READY and nothing else.` through `codex exec`. Check exit code 0 and exact response. This verifies routing and response handling only.

**Remote Control verification:** separately check the app-server/daemon status and generate a fresh pairing code with `codex remote-control pair`. The user must pair it in the Remote UI. A local `codex exec` job will not appear in the Remote task list. If the user wants the work visible remotely, start or pair the Remote Control environment and issue the task from that remote session rather than relying on a local background process. Treat a broken-pipe/relay error during `thread/resume` as a transport failure requiring inspection of the daemon/proxy process and a single clean reconnect, not as evidence that the thread or artifacts completed.

### 5. Review Remote Control approval requests precisely

Remote Control approval requests are not all the same. Inspect the live request before responding:

- A Serena `replace_content` MCP request is commonly surfaced as `mcpServer/elicitation/request`, with `serverName: "serena"`, `mode: "form"`, and `_meta.codex_approval_kind: "mcp_tool_call"`. The actual tool scope is in `_meta.tool_params` (`relative_path`, `mode`, `needle`, and `repl`).
- Validate the target path, operation mode, replacement range, and replacement content against the user’s requested scope. For a report-writing task, accept only the intended report file; do not accept a request that touches configuration, credentials, code, or unrelated files.
- For an explicitly validated one-off Serena request, answer the elicitation request with `{"action":"accept"}`. Do not use `acceptForSession` or persist an allow rule unless the user explicitly asks for broader future approval.
- Do not confuse this with `item/fileChange/requestApproval`, whose response uses `{"decision":"accept"}`. Do not confuse either with `item/permissions/requestApproval`, which is a broader capability request and should not be approved merely because a file write is desired.
- `approvalPolicy: "never"` does not necessarily suppress MCP elicitation requests. The app-server client must still handle the elicitation request explicitly.
- Approval is not execution evidence. After accepting, wait for the tool result and independently verify the artifact path, size, and readable content. If the tool returns an error, report the error and do not claim the file was written.

### 5a. Long-running approval broker

For a long-running Remote Control turn, a one-shot polling script is insufficient: it can time out while the turn remains blocked, and it may miss a later request whose tool name differs from the first observed request. Use a persistent app-server WebSocket listener in a separate process that:

1. connects, initializes, resumes the exact thread, and keeps reading frames continuously;
2. handles ping/pong and unsolicited notifications without waiting for a particular RPC response;
3. reconnects with bounded backoff after socket closure or timeout;
4. inspects every `mcpServer/elicitation/request` before responding;
5. accepts only a narrowly allowlisted operation and exact target path, using `{"action":"accept"}` for MCP elicitation;
6. declines Playwright, shell/command execution, `item/permissions/requestApproval`, `item/fileChange/requestApproval`, and all other unallowlisted requests;
7. never uses `acceptForSession`, persistent rules, or broad root grants unless the user explicitly requests them.

The allowlist must cover the actual Serena operation variants used by the turn. For example, a report-writing task may request either `Replace Content` with `relative_path == TARGET` or `Replace In Files` with `paths_include_glob == TARGET`; validate both the operation and selector. Do not approve based on the generic fact that the tool is called `replace_content`.

When updating the broker, restart the old instance before starting the new one; otherwise two WebSocket clients can race to consume the same approval request. A broker that only prints `connected` is not verified: observe an approval response, then independently verify the tool result and artifact.

See `references/approval-broker-pattern.md` for the request-shape matrix and reconnect/listener design.

### 5b. Continue an idle legacy thread and force final delivery

**Do not blanket-disable the tools needed for recovery.** If the task forbids shell, Serena, Playwright, or permission requests, the resumed turn may be unable to read local skills or write artifacts. Prefer least-privilege approvals and narrowly scoped workspace access when the user permits them; otherwise label the resulting limitation explicitly and do not claim successful skill loading or file verification.

When the user explicitly asks to continue an existing Remote Control thread, do not create a new research process or use `codex exec`. If the exact required thread cannot be resumed or the fresh turn cannot be started, stop the Remote Control path and report the blocked/incomplete state; do not launch an independent Codex turn as a substitute, even if it might produce a useful report:

1. Connect to the app-server control Unix socket (commonly `$CODEX_HOME/app-server-control/app-server-control.sock`) using a WebSocket client.
2. Send `initialize`, `initialized`, then `thread/resume` with the exact thread ID.
3. Start a fresh `turn/start` on that resumed thread, preserving the original workspace and research context. State the exact forbidden tools and the final-output contract in the new turn prompt.
4. For a report task where approvals are explicitly forbidden, decline every approval/elicitation request rather than attempting to broaden permissions. Do not let an approval broker silently approve Serena, shell, Playwright, or filesystem permission requests.
5. Monitor unsolicited events continuously until `turn/completed`; do not treat `item/started`, an idle transition, or a progress message as completion.
6. Capture the complete final agent-message stream, preferably from agent-message deltas and the completed item. If the requested target file is absent, save the captured full final text with a Hermes-managed file tool to the specified draft path, then independently verify absolute path, byte count, nonempty status, and first line.

A successful resumed turn may still fail to write the artifacts because the Codex tool route is unavailable. In that case, the full final message is the deliverable; report the write failure honestly and preserve the draft rather than fabricating target-file completion.

### 5e. Novelty-first topic reassessment on a legacy thread

When the user says the existing topic is low-novelty, do not merely rename or decorate it with additional keywords. Freeze an explicit novelty decision before proposing alternatives: state whether the incumbent is abandoned, demoted to a backup, or retained only as an evaluation axis, and explain the overlap mechanism (for example, a crowded combination of DP/FL/IoT/non-IID/drift/calibration). Require the resumed turn to generate several independent candidates whose novelty comes from a distinct object, threat model, or evidence protocol—not keyword stacking. For each candidate, require a direct overlap matrix against the incumbent, the closest baseline, and adjacent literatures, plus a master’s-scale minimum mechanism and falsifiable success criteria.

For artifact recovery, capture the complete final agent-message text before any post-processing. Write that exact text to both formal and fallback paths when Codex cannot write them; never copy a short diagnostic or a truncated excerpt. Then verify both files independently (nonzero bytes, identical hashes or byte counts, and the first line), and record thread ID, turn ID, `turn/completed`, and byte counts in a compact completion marker. If the final message honestly reports that local skill loading or database calls were unavailable, preserve that limitation in the artifact rather than upgrading it to a claim of successful execution.

### 5c. Independent-topic continuation and Hermes-side artifact recovery

When reusing a legacy thread for a new research question, persist a dedicated workspace prompt that freezes the new problem anchor, states that the topic is independent and transferable (not a lab-specific continuation), lists every required skill path and evidence obligation, and names both formal and fallback artifact paths. Start exactly one new `turn/start` on the resumed thread.

Stream until `turn/completed`, capturing the complete agent-message text from deltas and/or the completed agent-message item. If Codex cannot write the artifacts, save the captured final message with a Hermes file tool, copy the exact captured text to both requested paths, and independently verify each absolute path, nonzero byte count, and first line. A short pointer/stub is not an acceptable fallback when a complete draft was requested. Record thread ID, turn ID, completion event, byte counts, and source-verification limitations without inventing evidence.

For new-topic reviews, distinguish topic independence from lab fit, broad reliability/trustworthiness framing from one concrete mechanism, and verified sources from unverified claims. Preserve explicit caveats when the research model cannot honestly claim it loaded a local skill file or performed a live database query.

### 5d. Emit a completion marker before post-processing

The Codex process exit and the Hermes child result are separate milestones. As soon as the child observes `turn/completed` or a successful launcher exit, it must first write a compact local completion marker containing the thread ID, turn ID, timestamp, exit status, and captured-text byte count. Only then may it perform bounded artifact recovery and verification. Do not do additional research after completion. Keep post-processing to: save/copy the already captured final text, verify both paths, and return. This gives the parent a durable early status even if child-result delivery or the parent response is delayed/interrupted.

If the platform supports only one final child result, do not claim that the child result is an immediate callback from Codex; report the two timestamps separately. A network-interrupted parent response is a delivery failure, not evidence that Codex was still running.
After a long Codex process:

- Check process exit status.
- **Read the captured final agent message before treating same-name files as outputs.** If it explicitly reports blocked, incomplete, or unable-to-write status, classify the task as incomplete even when pre-existing target files are non-empty; compare timestamps/hashes against the pre-turn snapshot so stale artifacts cannot satisfy verification.
- Check the exact artifact path, file size, and readable opening section.
- A `turn/completed` event proves only that the turn ended; it does not prove skill loading, file writes, compilation, or verification. Require independent evidence for each deliverable and preserve explicit blocker text in the report/marker.
- If the artifact is missing, do not claim completion. Inspect the process log for whether the prompt was malformed, the stable prompt file was missing, sandbox restrictions blocked writes, or the agent stopped after tool calls.
- If sandbox namespace creation fails but a verified alternative is allowed by the user/environment, rerun with the least-privileged viable mode and label the security trade-off. Do not turn a setup-specific failure into a permanent claim that Codex cannot work.
- If the task was interrupted or the context was compacted, resume from the stable prompt and existing artifacts rather than recreating transient `/tmp` files.

### 5f. Current-year novelty research, artifact recovery, and web delivery

When the user asks for a more innovative research topic, do not stop after proving that the current-year search ran. The deliverable is a redesigned topic decision grounded in the fresh literature.

1. Freeze the incumbent decision first: retain, demote to backup, or abandon. Explain the concrete overlap mechanism rather than listing keywords.
2. Run explicit current-year searches in the Codex turn itself. Queries must contain the year or use an explicit publication-date filter. Inspect 2026+ records separately from 2025 records; distinguish formal publication, online-first, conference, preprint, web record, and indexing/update dates. A report mentioning the year is not search evidence.
3. Use the fresh literature to generate and eliminate candidates. For each candidate require: scientific problem, single primary innovation object (threat model, measurement object, evaluation protocol, or mechanism), closest-overlap matrix, minimum master's-scale experiment, falsifiable success/failure criterion, lab fit, portability, and downgrade path. Do not manufacture novelty by stacking DP + FL + IoT + non-IID + drift + poisoning.
4. If the user asks for a webpage, do not update it from an unverified draft. First verify the Codex turn and report, then compress the accepted conclusions into a mobile-readable HTML page. Preserve source links and evidence boundaries; remove stale titles and old conclusions rather than appending contradictory versions.
5. Verify delivery as two separate claims: (a) research artifact exists and is complete; (b) local/public webpage returns successfully and contains the new title/conclusion. For a public preview, check HTTP 200, the new title, the root index link, and absence of the superseded title. Include cache-busting only as a delivery aid, never as evidence of content correctness.
6. If Codex cannot write, capture its complete final message from the fresh turn/session log, save it with Hermes file tools, and verify bytes, hash, first line, and turn/completed. Never save a short diagnostic as a substitute for a complete report. If the turn times out before completion, report failure and do not reuse an older report.

## Research output contract

A lab/topic investigation should normally produce:

- a ranked list of 5–8 concrete, master's-scale topics;
- for each: problem, research question, method, data/experimental setting, metrics, scope, risks, lab fit, and user-background fit;
- a recent literature scan with publication-status labels;
- overlap/novelty risk for the top 2–3 topics without claiming absolute novelty;
- first/second/third recommendations;
- a professor-contact English title and 150–200 word abstract draft;
- five questions to confirm with the professor;
- a report file with source URLs/DOIs.

## Support reference

For the validated local-proxy/Remote Control distinction and protocol-routing notes, see `references/local-proxy-and-remote-control.md`.

## Class-level document/font revision workflow

For Codex Remote Control tasks revising an existing Typst/PDF artifact (especially CJK font or layout work), preserve the existing document body and structure unless content changes are explicitly requested. Require Codex to: enumerate installed font files/family names first; choose only a verified family; apply it consistently to CJK body text, headings, tables, and paragraphs while retaining readable Latin/math/URL fonts; compile the exact same PDF path; and independently verify font availability, compiler exit code, PDF page count/bytes/hash, extractable CJK text, required phrases, and embedded/subset font names. Never treat a fallback warning or unverified font name as successful font selection, and never let a stale completion marker overwrite the fresh turn identity.

Use a dedicated workspace prompt and launch exactly one fresh turn on the requested resumed thread. Keep the monitor attached until that same turn emits `turn/completed`; a listener timeout or killed launcher is not completion. For approvals, inspect `params._meta.tool_params`; accept only exact target files and operations, using `{"action":"accept"}` for MCP elicitation and `{"decision":"accept"}` only for an explicitly allowlisted command execution. Include every approved output path, including the PDF, in the allowlist. Capture the fresh `turn_id` from durable events and write the marker only after completion. Do not perform Hermes-side editing, compilation, or artifact substitution while Codex is active.

For a reusable CJK revision recipe, see `references/typst-cjk-font-revision.md`.

## Literature novelty research: direct-overlap and freshness gate

For a related-work or novelty check, freeze the proposal's exact object and independent search dimensions before searching. Search broad neighboring terms rather than the title alone, and include explicit current-year queries or publication-date filters when freshness matters. Use multiple sources (official publisher/conference pages, DOI/Crossref, Semantic Scholar/OpenAlex, arXiv) and distinguish formal publication, online-first, issue status, preprint, indexing date, and webpage update date.

Treat a failed or empty endpoint as a retrieval limitation, never as evidence that no related work exists. For every load-bearing direct-overlap paper, verify title, authors, venue, year, DOI/arXiv identifier, status, and the claimed contribution against canonical sources; use two sources where possible and mark unresolved metadata unverified. Build an overlap matrix across the proposal's audit object, evidence type, privacy unit, participation model, application setting, and verdict semantics. Do not claim absolute novelty: state the search-bounded result and the remaining combination/delta.

For this user's academic proposals, the final output must be conclusion-first and concise, separate direct overlap from method/application neighbors, and explicitly say whether the topic should be abandoned, renamed, or merely repositioned. Do not write internal audit-log or agent-process prose into the proposal itself.


- Do not say “Codex is usable” based only on `codex login status`; run an actual smoke test.
- Do not say “the research is done” based on search progress; verify the report file.
- Do not promise that a local `exec` task will show up in ChatGPT Remote Control.
- Do not change `wire_api` to Chat Completions merely because the upstream is Chat Completions; the bridge can translate at the provider boundary.
- Do not leave a background research process running indefinitely after it has stopped making progress; inspect, recover, or terminate it and report the actual state.
- When resuming a legacy thread, delayed events from the prior turn may arrive after the new `turn/start`. Filter every event by both `threadId` and the captured fresh `turnId`; prior-turn context compaction, agent messages, command items, and status notifications are not progress for the fresh turn. Accept only a `turn/completed` whose nested turn ID matches the captured ID, and never write a completion marker from an unfiltered event.
