---
name: gitlab-first-agent-development
description: Develop through GitLab and promote to GitHub safely.
version: 0.9.0
author: aBER0724
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [gitlab, github, git, collaboration, identity, release]
    related_skills: [github-operations, software-development-workflows]
---

# GitLab-First Agent Development

Use a GitLab mirror as the default collaboration workspace for agent-assisted development. GitHub remains the user-controlled upstream or publication destination; nothing is promoted there until the user gives final confirmation, and every GitHub-side operation must use the user's verified identity.

## When to Use

- An agent develops, reviews, or maintains a project that has a GitHub repository and a GitLab mirror.
- The agent performs repository work through the user's verified GitLab and Git identities.
- The user wants to review and collaborate in GitLab before publishing accepted work to GitHub.
- A completed GitLab change may later be promoted to GitHub.

Do not use this workflow when the user explicitly chooses another forge as the active collaboration system, or when no GitLab workspace is authorized.

## Core Policy

1. **The user owns every project repository.** GitLab projects, groups, namespaces, mirrors, and their GitHub publication destinations must be owned or controlled by the user. The agent is a collaborator/member only and must not create project repositories under its own personal namespace.
2. **GitLab is the working forge and default referent.** Agent development and agent-user collaboration happen in the user's GitLab project by default. If the user says "仓库", "远端", "提交", "推送", "issue", "MR/PR", "里程碑", "wiki", or similar without explicitly naming a forge, interpret it as GitLab.
3. **Milestones require user confirmation.** Before implementation, propose the project milestones, deliverables, dependencies, acceptance criteria, and review checkpoints; begin milestone execution only after the user confirms them.
4. **Progress and knowledge must be visible in GitLab.** Represent active, completed, blocked, deferred, and newly discovered work through GitLab milestones, issues, merge requests, comments, labels, CI, and Wiki rather than keeping the only record in local notes or chat.
5. **All forge activity uses the user's identity.** Commits, pushes, issues, milestones, merge requests, comments, Wiki edits, pipelines, merges, tags, and releases must use credentials and attribution belonging to the user-designated account. Do not require or use a separate shared agent, bot, or service identity unless the user explicitly opts into one for a specific operation.
6. **The agent maintains the backlog.** Create GitLab issues for future TODOs, discovered bugs, feature requests, technical debt, follow-up tests, documentation work, and risks when they should survive the current session.
7. **The GitLab Wiki is the project knowledge base.** Maintain durable architecture, setup, operations, decisions, conventions, and milestone summaries in the user's GitLab Wiki; update affected pages as part of the same work that changes the project.
8. **Collaboration history stays in GitLab.** Do not copy GitLab issues, milestones, merge requests, comments, mentions, boards, progress logs, decision discussions, or Wiki pages to GitHub.
9. **Mention the user selectively.** Use `@username` when a decision, approval, clarification, access change, product judgment, or blocking review genuinely requires the user's attention; do not mention them for routine status noise.
10. **GitHub is a clean code-output destination.** Synchronize only the final approved code deliverables and repository files needed to build, test, run, license, and use the project. Exclude GitLab collaboration records and internal coordination material.
11. **GitHub must be named explicitly.** Never infer GitHub from generic requests such as "提交推送", "发布", "建 PR", or "同步远端". A GitHub write requires the user to explicitly say GitHub and approve the exact final code candidate and destination.
12. **Final confirmation is mandatory.** Do not push code, open or update a GitHub pull request, merge, tag, publish a release, or otherwise synchronize final code to GitHub until the user explicitly approves the final GitLab result.
13. **Identity must be verified, not inferred.** Before GitLab or GitHub writes, verify that the active credentials belong to the user-designated account. If identity is absent, ambiguous, shared, automated, or wrong, stop and ask the user to authenticate or select the correct credentials.
14. **Do not leak credentials across forges.** Keep each forge's user credentials isolated in its intended credential store; never request that credentials be pasted into chat.

## Remote Model

Prefer explicit remote names:

```text
gitlab  -> authorized GitLab mirror used for daily work
origin  -> user-owned GitHub upstream, or
github  -> user-owned GitHub upstream when origin already means GitLab
```

Inspect the existing repository before changing names. Do not silently replace working remotes or assume that `origin` is GitHub.

Generic repository operations target the GitLab working remote. GitHub is never an implicit default; it becomes a target only when the user explicitly names GitHub and passes the final publication gate.

## Forge-Specific Submodule Publication

Submodules are forge-specific publication metadata. When a parent repository and its submodule are published to both GitLab and GitHub, maintain two valid parent variants rather than pushing one forge's `.gitmodules` and gitlink unchanged to the other forge:

| Parent destination | `.gitmodules` URL | Gitlink commit |
|---|---|---|
| GitLab parent | User-owned GitLab submodule URL | Commit that exists in the GitLab submodule repository |
| GitHub parent | User-owned GitHub submodule URL | Commit that exists in the GitHub submodule repository |

The GitLab and GitHub child commits may have identical content but different SHAs because publication can recreate commits with a forge-specific verified identity. Never assume content equivalence makes a foreign SHA clickable or fetchable. Verify the exact gitlink SHA through the destination forge's child repository before publishing the parent.

Use this sequence when a changed repository is referenced as a submodule by a parent repository:

1. Publish and verify the child candidate on GitLab.
2. Update the GitLab parent variant so `.gitmodules` points to the GitLab child and its gitlink points to the verified GitLab child SHA; push and verify the GitLab parent.
3. Publish and verify the child candidate on GitHub using the approved GitHub identity and history strategy.
4. Build a separate GitHub parent publication candidate from the intended GitHub parent base. Set `.gitmodules` to the GitHub child URL and the gitlink to the verified GitHub child SHA.
5. Before the GitHub parent write, scan the complete candidate tree and all commits that will become reachable from the target branch for private GitLab hostnames, SSH URLs, internal namespaces, and other GitLab-only metadata.
6. Push the GitHub parent candidate only after its submodule link resolves on GitHub; read back the GitHub parent tree and child commit.

**Do not round-trip forge-specific parent commits.** A GitLab parent commit containing a GitLab submodule URL must not be pushed or merged into GitHub and then “fixed” in a later commit, because the private URL remains exposed in GitHub history. Likewise, do not copy the GitHub parent variant back over the GitLab parent. Keep separate publication commits or branches whose trees are appropriate for their destination.

If a private GitLab URL or GitLab-only child SHA was already published to GitHub, a tip-only correction is insufficient when privacy requires removal. With explicit user authorization, rebuild GitHub history from the last clean public commit, preserve the intended current public tree, verify that the private string is absent from the entire reachable history, and use a lease-protected force update. Never rewrite GitLab history as part of that cleanup unless the user separately requests it.

## GitHub Request Execution Order
An explicit request to commit or push to GitHub does not bypass GitLab-first collaboration. Interpret `提交/推送到 GitHub`, `commit/push to GitHub`, or equivalent as a two-stage operation:

1. Prepare and validate the code locally under the confirmed scope.
2. Commit the candidate using the verified user Git identity.
3. Push the candidate to the GitLab working remote first, using the verified user GitLab identity.
4. Update and verify the linked GitLab Issue/MR, milestone status, and any affected Wiki pages.
5. Present the exact GitLab candidate (commit SHA, branch, MR, checks, and destination) and obtain the explicit GitHub publication confirmation required by this skill.
6. Only then verify GitHub identity and perform the approved GitHub operation.

An explicit, unambiguous user instruction naming the current GitHub destination—such as “将当前版本推送到 GitHub main”—counts as the GitHub publication confirmation for that candidate. Do not ask for a redundant second approval unless the candidate, destination, history strategy, or scope changes after the instruction or the request remains ambiguous.

**Ordering invariant:** no GitHub push, pull request, merge, tag, release, or other GitHub write may occur before the corresponding code candidate exists on GitLab and its GitLab tracking record has been updated and verified. A local commit alone is not sufficient.

If the user explicitly asks for both forges in one sentence, the request authorizes the GitHub stage only after the GitLab stage succeeds; it does not authorize parallel pushes or skipping the GitLab Issue/MR, milestone, Wiki, identity, or final-candidate checks. If GitLab push or tracking fails, stop before GitHub and report the blocker.

## Proactive GitLab Update Loop

Treat GitLab state updates as part of execution, not as optional end-of-task reporting. After the initial milestone and issue setup, keep a tight update loop:

**Execution rule:** do not merely recommend an update or include it only in the chat response. Use the available authenticated GitLab write surface—native GitLab/MCP tools first, then an established GitLab CLI or browser/API workflow—to perform the write during execution. If no verified write surface is available, treat tracking as blocked, state exactly which capability or authentication is missing, and ask the user to enable it.

1. **Start:** immediately comment on the primary issue (or MR) with the current scope, branch, owner, milestone, and the next concrete action; move the issue to the project's in-progress state.
2. **Checkpoint:** after each meaningful unit—design decision, code slice, test result, dependency discovery, or review handoff—update the linked issue/MR. Prefer one concise comment with `Status`, `Changes`, `Evidence`, `Risks/Blockers`, and `Next`. Update the milestone description or progress notes when the checkpoint changes milestone-level scope or forecast.
3. **Block or change scope:** record the blocker or new assumption immediately, link the relevant issue, set the appropriate label/state, and mention the user only when a decision or access is required. Do not wait for the next chat turn.
4. **Durable knowledge:** when a decision, setup instruction, architecture fact, operational procedure, or convention becomes stable, update the affected Wiki page in the same checkpoint. Add links back to the issue/MR and milestone.

**Wiki write-through rule:** do not defer durable knowledge until the final report. As soon as implementation establishes or changes a reusable fact, update the affected Wiki page in the same checkpoint, before moving to the next phase. This includes confirmed architecture and design decisions, setup/configuration steps, operational runbooks, conventions, troubleshooting findings, and milestone-level outcomes.

Use the Wiki for stable, reusable knowledge—not every transient progress message. Keep temporary status, detailed test logs, and step-by-step execution history on the primary Issue/MR; promote the final decision or reusable lesson to the Wiki and link back to the source Issue/MR.

For each Wiki update: search/read the existing page first, preserve unrelated content, edit the smallest necessary section, add the related Issue/MR and milestone links, and read back the page after writing. If no suitable page exists, create a focused page rather than adding unrelated material to a catch-all page.

5. **Finish:** before declaring completion, update the issue checklist and MR with validation evidence, mark the issue complete/close it only if acceptance criteria pass, update milestone progress, and add a short Wiki milestone note when the work changed durable knowledge.

**Minimum cadence:** make at least one GitLab update at start, at every meaningful checkpoint, on every blocker/scope change, and at finish. A long-running task must not go silent merely because implementation is continuing locally.

**Write-through rule:** if a decision or progress fact matters after this session, write it to GitLab before proceeding to the next phase. Chat summaries supplement GitLab; they never replace these updates.

**Failure handling:** if a GitLab write fails, retry once with the same idempotent content, then continue only if local work can safely proceed; record the failed update and recovery action in the next available issue/MR comment. Do not claim GitLab tracking is current until the write is verified.

## Procedure

### 1. Establish repository roles

Inspect repository status, current branch, remote URLs, default branches, tracking relationships, GitLab namespace ownership, and project membership. Identify exactly one user-owned GitLab working remote and one user-owned GitHub publication remote.

When submodules are present, also inspect `.gitmodules`, every submodule path, each submodule's remotes, and the gitlink recorded in the parent tree. Classify each URL and SHA as GitLab-working or GitHub-publication metadata before making any parent commit.

If the GitLab project does not yet exist, create it only through the user's verified GitLab account in a namespace owned or controlled by the user. If the current credentials cannot create it there, ask the user to authenticate or create the project. Never fall back to an agent, bot, service, or unrelated namespace.

**Complete when:** each remote's forge, user-owned namespace, repository path, purpose, default branch, and verified user account are known; no uncommitted user work has been disturbed.

### 2. Confirm the project milestones with the user

Before implementation, translate the request into a proposed milestone structure. For each milestone, state:

- Intended outcome and concrete deliverables.
- Included and excluded scope.
- Dependencies and ordering constraints.
- Acceptance criteria and required tests or evidence.
- GitLab issues or merge requests expected to carry the work.
- User review or decision checkpoints.
- Known risks, assumptions, and likely follow-up work.

Ask the user to confirm or revise the milestones. Planning approval authorizes work within those milestones, but it does not authorize GitHub publication. If scope changes materially during development, update the proposed milestone and obtain user confirmation before treating the new scope as committed work.

After confirmation, create or update the corresponding GitLab milestone and seed its initial issues. Link each issue to the milestone and make ownership visible.

**Issue placement rule:** every newly created GitLab issue must have an explicit placement decision, but not every issue needs a milestone. Issues committed to the current scope, release, or delivery window must be linked to the corresponding milestone. Deferred or accepted follow-up work should use the project's `Backlog` / `Future work` milestone when one exists. Uncommitted discoveries may remain without a milestone only when they are explicitly marked for triage (for example, with a `triage` or `unplanned` label) and their description states why they are not yet committed scope.

Do not create a silently unassigned issue. Before creation, search for an existing issue, classify the new issue as `committed`, `backlog`, or `triage`, and set the milestone and labels accordingly. A label, issue description, comment, or local TODO cannot conceal a missing placement decision. If a committed issue lacks a suitable milestone, create or update the milestone first when covered by the confirmed plan; otherwise ask the user to choose or approve one.

**Complete when:** the user has explicitly confirmed the milestone plan and the confirmed structure is represented in GitLab.

### 3. Verify the user's GitLab and Git identities

Before creating commits or remote artifacts, verify that GitLab API, HTTPS, SSH, browser, or CLI access belongs to the user-designated GitLab account and that the project path remains under a namespace owned or controlled by the user. Do not use a shared agent token, agent account, bot account, or service identity by default.

Use a focused branch name that follows the repository's conventions. An `agent/` prefix may describe the workflow but does not imply a separate forge identity.

Commit metadata and forge authentication are separate controls. Configure repository-local Git author information only when the effective identity is missing or does not match the user's approved identity:

```bash
git config --local user.name "<verified user name>"
git config --local user.email "<verified user email>"
```

Use only name and email values verified by the user or already established for that repository. Never invent them. Do not change `--global` or `--system` identity unless the user explicitly asks to change their own Git configuration.

Verify the effective author and committer before committing:

```bash
git config --get user.name
git config --get user.email
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

After committing, verify the recorded attribution:

```bash
git show -s --format='Author: %an <%ae>%nCommitter: %cn <%ce>' HEAD
```

The user's GitLab credentials must also be used for pushes, issues, milestones, merge requests, comments, Wiki operations, pipelines, merges, tags, and releases. An email-associated commit does not determine who performed those GitLab actions; the access token, SSH key, OAuth session, or browser session does.

If a separate agent or bot identity is already configured, stop before using it. Either switch to the user's verified identity or obtain explicit user approval for that specific operation. Do not silently preserve a legacy shared-agent workflow.

**Complete when:** commit author and committer resolve to the approved user identity, GitLab operations authenticate as the user-designated account, the project remains user-owned, and the branch is based on the intended GitLab target branch.

### 4. Track development and backlog in GitLab

Perform development in focused GitLab branches. Use the confirmed milestone as the project-level container, issues as durable units of work, merge requests as implementation and review records, and CI as validation evidence.

Maintain visible progress throughout development:

Use this update template to keep execution legible without producing notification noise:

```markdown
### Status update — <phase/checkpoint>
- **Status:** in progress | blocked | ready for review | complete
- **Issue/MR:** #<number> / !<number>
- **Changes:** <what changed since the previous update>
- **Evidence:** <tests, commit SHA, pipeline, link, or inspection result>
- **Risks/Blockers:** <none, or owner + required action>
- **Next:** <single next action and expected checkpoint>
```

Do not batch several missed updates into a vague final comment. If multiple local steps occurred without a checkpoint, publish a factual catch-up update before starting new work.

- Link branches and merge requests to their issues and milestone.
- Assign issues to the user-designated GitLab account when explicit ownership is useful, and move them through the project's workflow labels or board states.
- Post concise updates when work starts, reaches a meaningful checkpoint, becomes blocked, changes scope, or finishes.
- Reflect progress in issue checklists, milestone completion, merge-request descriptions, and pipeline results.
- Record decisions and validation in GitLab even when the discussion also occurred in chat.
- Close issues only when their acceptance criteria are met; otherwise leave them open with the remaining work stated explicitly.
- Update the GitLab Wiki when implementation changes durable setup, architecture, operational procedures, conventions, or decisions.
- Keep Wiki pages focused on internal project knowledge; link them to relevant GitLab issues and merge requests for traceability.
- Do not prepare GitHub Wiki copies or export collaboration pages into the code repository.
- After every GitLab write, read back the issue, milestone, MR, or Wiki page (or inspect the API response) and verify the intended state is visible. Creation or update success is not assumed from a command exit alone.
- Keep one primary issue or MR as the execution log. Cross-link secondary issues instead of duplicating the same progress comment everywhere.
- Update milestone-level status only for information that affects aggregate delivery, scope, dependencies, acceptance, or forecast; routine implementation details stay on the issue/MR.
- Use a Wiki update decision at each checkpoint: `update now` when a fact is stable/reusable, `Issue/MR only` when it is transient, or `defer` only when the fact is still explicitly unresolved. Never use `defer` for a decision that has already become stable.

Create and, when useful, assign a new issue to the user-designated GitLab account when discovered work should persist beyond the immediate edit. Use the project's existing issue types and labels; when none exist, prefer clear categories such as:

- `type::bug` for reproducible defects or regressions.
- `type::feature` for new user-facing capability.
- `type::enhancement` for improvement to existing behavior.
- `type::technical-debt` for maintainability or architecture cleanup.
- `type::docs` and `type::test` for substantial documentation or test work.
- `todo` or `follow-up` for concrete future work that does not yet justify implementation in the current milestone.

Every created issue should include the observed need, rationale, proposed outcome, acceptance criteria, relevant links, explicit placement (`committed` with a milestone, `backlog` with a backlog milestone, or `triage` with the reason no milestone is assigned), and explicit ownership. Avoid creating duplicate or vague issues; search first, then comment on or extend an existing issue when appropriate.

Mention the user with `@username` only when their input is actionable and necessary—for example, milestone approval, product choice, ambiguous requirement, access or secret provision, risk acceptance, scope change, blocked review, or final GitHub promotion. In the mention, state the decision needed, available options or recommendation, impact of delay, and a clear response request. Do not mention the user on every update or use mentions merely as notifications.

**Complete when:** GitLab shows the current state of every committed work item, durable follow-ups have issues, blockers and decisions have owners, and the proposed change is reviewable with validation evidence.

### 5. Prepare a final candidate

Resolve requested changes, run the relevant verification, and present the final GitLab commit or merge-request state to the user. State precisely which code commit and repository files would be synchronized to which GitHub repository and branch, the history strategy, tags/releases, and expected CI effects. Explicitly state that GitLab issues, milestones, merge requests, comments, mentions, boards, progress logs, decision discussions, and Wiki content remain GitLab-only.

Final confirmation must be explicit and apply to the current candidate. Earlier approval of a plan, draft, or materially different commit does not count.

Examples of sufficient confirmation:

- "确认，把 GitLab MR !42 的当前版本同步到 GitHub main。"
- "Approved. Push commit `<sha>` to the GitHub branch we discussed."

Silence, a review comment, test approval, or approval to merge only in GitLab is insufficient.

**Complete when:** the user explicitly approves a uniquely identified candidate and destination.

### 6. Verify GitHub user identity

Immediately before any GitHub write:

- Verify the active GitHub CLI account, HTTPS credential, or SSH identity.
- Match it to the account designated by the user or to a previously established user-owned account for this repository.
- Recheck the destination remote URL and branch protection expectations.
- Fetch first and stop on divergence rather than force-pushing by default.

If the verified account is an agent, bot, service account, or unknown identity, do not proceed. Ask the user to authenticate with their GitHub account. Never request that the user paste a token into chat.

Git transport attribution and commit authorship are separate. Preserve truthful existing authorship by default. If the user explicitly requests a squash/cherry-pick authored by them, use only their verified name, email, and signing setup; never invent identity fields or forge a signature.

**Complete when:** the GitHub write credentials are verified as user-owned, the destination is current, and the approved candidate has not changed.

### 7. Promote the approved candidate

Use the least surprising history-preserving strategy agreed with the user, and transfer code output only:

- Build the publication candidate from the approved code commit or an explicitly approved clean export.
- Include source, tests, build/runtime configuration, public documentation required to use the code, and licensing files.
- Exclude GitLab issues, milestones, merge requests, comments, mentions, boards, progress logs, internal decision discussions, and Wiki content.
- Fast-forward or push the approved code branch when its history contains only appropriate publication content.
- Open or update a GitHub pull request under the user's identity only when GitHub review or protected branches require it; keep its body limited to final product-facing change and verification information rather than copying GitLab collaboration history.
- Squash, cherry-pick, tag, or release only when included in the user's approval.
- Never force-push, merge, publish a release, or delete branches unless separately authorized.

If any material fact changes after approval—new commits, conflicts, rewritten history, failing checks, different destination, or expanded scope—stop and obtain renewed confirmation.

**Complete when:** GitHub contains exactly the approved candidate through the approved mechanism.

### 8. Reconcile and report

Record the resulting GitHub code commit, pull request, tag, or release in the GitLab merge request or issue, without exposing credentials. Report source and destination SHAs, the GitHub identity used, tests/checks, excluded GitLab-only collaboration artifacts, and any remaining branch cleanup. Do not create a reciprocal GitHub record of the GitLab collaboration process.

**Complete when:** GitLab retains the full collaboration and promotion record, while GitHub contains only the approved final code output.

## Identity Matrix

| Operation | Default identity | User confirmation needed? |
|---|---|---|
| Milestone proposal and scope changes | Agent proposes; user confirms | Yes, before executing new committed scope |
| GitLab issue/backlog/progress/Wiki updates | Verified user GitLab identity | No, within confirmed milestones |
| GitLab branch/commit/push/MR/comment/CI | Verified user GitLab and Git identities | No, within confirmed task scope |
| GitLab merge/tag/release | Verified user GitLab identity | Follow project policy and the user's instruction |
| GitLab execution-status comments, issue state/checklists, milestone progress, and Wiki maintenance | Verified user GitLab identity | No, within confirmed milestones |
| Explicit GitHub commit/push request: GitLab commit + push and tracking first | Verified user GitLab and Git identities | No, GitLab stage within confirmed scope; GitHub stage follows publication confirmation |
| GitHub fetch/read/check status | User-owned or anonymous read access | No write approval implied |
| GitHub push/PR/merge/tag/release | Verified user GitHub identity | Yes, explicit final confirmation |
| Separate agent, bot, or service identity | Disabled by default | Yes, explicit opt-in for the named operation |

## Pitfalls

- Creating a project outside the user's namespace breaks the ownership model. Create only under a user-owned namespace, or stop and request access.
- A shared agent, bot, or service credential obscures who performed GitLab actions. Use the user's verified credentials unless the user explicitly opts into a separate identity for a named operation.
- Starting implementation before milestone confirmation turns assumptions into committed scope. Stop after planning until the user confirms.
- Local TODO lists and chat updates are not durable project tracking. Important future or discovered work belongs in GitLab issues.
- Creating an issue for every minor thought produces backlog noise. Create issues only for actionable work with a clear outcome and acceptance criteria.
- Treating GitLab updates as an end-of-task report causes silent execution. Use the proactive update loop and publish start, checkpoint, blocker/scope, and finish updates.
- Updating only issues misses project-level forecast and durable knowledge. Update the milestone when aggregate status changes and the Wiki when the knowledge is stable and reusable.
- Treating Wiki updates as optional documentation makes durable decisions disappear. Apply the Wiki write-through rule at the checkpoint where the knowledge becomes stable.
- Copying every execution detail into the Wiki makes it noisy and hard to maintain. Put transient status and raw evidence in the Issue/MR; put reusable conclusions and procedures in the Wiki.
- Assuming a successful CLI/API call means the remote changed hides auth, target, and idempotency failures. Read back every important write and report unverified state honestly.
- Overusing `@username` makes real blockers easy to miss. Mention the user only with a specific decision or action request.
- A GitHub request does not authorize skipping GitLab-first sequencing. Never push to GitHub before the candidate is pushed to GitLab and its tracking state is verified.
- Treating an unspecified "push" or "publish" request as GitHub violates the forge boundary. Default to GitLab unless the user explicitly names GitHub.
- Mirroring the GitLab Wiki or copying issue/MR discussions into GitHub leaks the collaboration process. GitHub receives only approved final code output.
- Treating a submodule as forge-neutral breaks parent links. Keep GitLab and GitHub parent variants with destination-specific `.gitmodules` URLs and reachable child SHAs.
- Fixing a leaked GitLab URL with a later GitHub commit does not remove it from history. If privacy matters, rewrite the GitHub branch from a clean public base and scan all reachable commits.
- Public usage documentation may be part of the code deliverable, but it must be purpose-written for users rather than exported from internal GitLab Wiki or discussion history.
- A GitLab mirror can be stale. Fetch and compare before branching and again before promotion.
- A matching commit email does not prove who pushed or created an Issue, MR, comment, or Wiki edit. Verify both commit metadata and forge credentials.
- An authenticated forge session may point to a shared, bot, or wrong account. Never treat successful authentication as sufficient identity proof.
- SSH host aliases may select different keys. Verify which user account the remote authenticates as before writing.
- Mirroring tools, CI jobs, or webhooks may auto-push to GitHub and bypass the confirmation gate. Disable or constrain automatic write-back unless the user has explicitly approved that automation.
- GitLab approval is not automatically GitHub publication approval. The final gate must name the current candidate and destination.
- Do not fabricate identity fields or signatures. Use the user's verified Git and forge identity, and preserve existing truthful authorship unless the user explicitly approves a history transformation.

## Verification Checklist

- [ ] GitLab and GitHub remote roles are explicit.
- [ ] Every project is under a user-owned or user-controlled namespace.
- [ ] Unqualified repository actions were interpreted as GitLab; GitHub was targeted only when explicitly named.
- [ ] Every created Issue has an explicit placement: committed + milestone, backlog + backlog milestone, or triage + documented reason for no milestone.
- [ ] A primary Issue/MR was updated at start, meaningful checkpoints, blockers or scope changes, and finish.
- [ ] Daily development and collaboration occurred in GitLab.
- [ ] Milestone status reflects current aggregate scope, dependencies, acceptance, and forecast.
- [ ] Durable decisions, setup, architecture, operations, and conventions were written to the affected Wiki pages.
- [ ] At each meaningful checkpoint, Wiki applicability was decided; stable/reusable knowledge was updated before proceeding.
- [ ] Each Wiki edit preserved unrelated content, linked the source Issue/MR and milestone, and was read back for verification.
- [ ] Every important GitLab write was read back or verified through its API response.
- [ ] GitLab writes, including Issues, MRs, comments, Wiki edits, pushes, and merges, used the verified user-designated account.
- [ ] Commit author and committer match the user's approved Git identity.
- [ ] Forge authentication was verified separately from commit metadata.
- [ ] No shared agent, bot, or service identity was used without explicit opt-in.
- [ ] No global or system Git identity was modified without explicit user instruction.
- [ ] Milestones, issues, MR discussions, progress logs, decisions, and Wiki pages remain GitLab-only.
- [ ] The GitHub candidate contains only final code deliverables and necessary public repository files.
- [ ] The final candidate is identified by commit SHA or immutable MR state.
- [ ] For an explicit GitHub commit/push request, the candidate was committed, pushed, and tracked in GitLab before any GitHub write.
- [ ] The user explicitly approved synchronization of that candidate to that GitHub destination.
- [ ] GitHub credentials were verified as belonging to the user-designated account.
- [ ] No agent or bot GitHub credential was used.
- [ ] Destination divergence, branch protections, tests, and CI were checked.
- [ ] Every GitLab parent submodule URL points to GitLab and every recorded gitlink SHA exists in the GitLab child repository.
- [ ] Every GitHub parent submodule URL points to GitHub and every recorded gitlink SHA exists in the GitHub child repository.
- [ ] No GitLab-specific parent commit was round-tripped into GitHub; the GitHub candidate's full reachable history contains no private GitLab URL or internal metadata.
- [ ] GitHub contains exactly the approved content and history operation.
- [ ] GitLab records the resulting GitHub commit, pull request, tag, or release.
