---
name: gitlab-first-agent-development
description: Develop through GitLab and promote to GitHub safely.
version: 0.5.0
author: aBER0724, Hermes Agent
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
- The agent needs its own identity for branches, commits, issues, merge requests, comments, or CI work.
- The user wants to review and collaborate in GitLab before publishing accepted work to GitHub.
- A completed GitLab change may later be promoted to GitHub.

Do not use this workflow when the user explicitly chooses another forge as the active collaboration system, or when no GitLab workspace is authorized.

## Core Policy

1. **The user owns every project repository.** GitLab projects, groups, namespaces, mirrors, and their GitHub publication destinations must be owned or controlled by the user. The agent is a collaborator/member only and must not create project repositories under its own personal namespace.
2. **GitLab is the working forge and default referent.** Agent development and agent-user collaboration happen in the user's GitLab project by default. If the user says "仓库", "远端", "提交", "推送", "issue", "MR/PR", "里程碑", "wiki", or similar without explicitly naming a forge, interpret it as GitLab.
3. **Milestones require user confirmation.** Before implementation, propose the project milestones, deliverables, dependencies, acceptance criteria, and review checkpoints; begin milestone execution only after the user confirms them.
4. **Progress and knowledge must be visible in GitLab.** Represent active, completed, blocked, deferred, and newly discovered work through GitLab milestones, issues, merge requests, comments, labels, CI, and Wiki rather than keeping the only record in local notes or chat.
5. **The agent uses its own GitLab identity as a collaborator.** It may create and self-assign branches, commits, issues, merge requests, comments, pipelines, and review artifacts inside the user's project under its authorized agent account. Agent identity grants operational attribution, not repository ownership.
6. **The agent maintains the backlog.** Create GitLab issues for future TODOs, discovered bugs, feature requests, technical debt, follow-up tests, documentation work, and risks when they should survive the current session.
7. **The GitLab Wiki is the project knowledge base.** Maintain durable architecture, setup, operations, decisions, conventions, and milestone summaries in the user's GitLab Wiki; update affected pages as part of the same work that changes the project.
8. **Collaboration history stays in GitLab.** Do not copy GitLab issues, milestones, merge requests, comments, mentions, boards, progress logs, decision discussions, or Wiki pages to GitHub.
9. **Mention the user selectively.** Use `@username` when a decision, approval, clarification, access change, product judgment, or blocking review genuinely requires the user's attention; do not mention them for routine status noise.
10. **GitHub is a clean code-output destination.** Synchronize only the final approved code deliverables and repository files needed to build, test, run, license, and use the project. Exclude GitLab collaboration records and internal coordination material.
11. **GitHub must be named explicitly.** Never infer GitHub from generic requests such as "提交推送", "发布", "建 PR", or "同步远端". A GitHub write requires the user to explicitly say GitHub and approve the exact final code candidate and destination.
12. **Final confirmation is mandatory.** Do not push code, open or update a GitHub pull request, merge, tag, publish a release, or otherwise synchronize final code to GitHub until the user explicitly approves the final GitLab result.
13. **GitHub operations use the user's identity.** Never use the agent's GitHub account, token, SSH key, bot identity, or commit-signing identity for promotion.
14. **Identity must be verified, not inferred.** Before promotion, verify that the active GitHub credentials belong to the user-designated account. If identity is absent, ambiguous, or wrong, stop and ask the user to authenticate or select the correct credentials.
15. **Do not leak credentials across forges.** Keep GitLab agent credentials and GitHub user credentials isolated in their intended credential stores.

## Remote Model

Prefer explicit remote names:

```text
gitlab  -> authorized GitLab mirror used for daily work
origin  -> user-owned GitHub upstream, or
github  -> user-owned GitHub upstream when origin already means GitLab
```

Inspect the existing repository before changing names. Do not silently replace working remotes or assume that `origin` is GitHub.

Generic repository operations target the GitLab working remote. GitHub is never an implicit default; it becomes a target only when the user explicitly names GitHub and passes the final publication gate.

## Procedure

### 1. Establish repository roles

Inspect repository status, current branch, remote URLs, default branches, tracking relationships, GitLab namespace ownership, and project membership. Identify exactly one user-owned GitLab working remote and one user-owned GitHub publication remote.

If the GitLab project does not yet exist, create it only in a namespace owned or controlled by the user. If the agent lacks permission to create there, ask the user to create the project or grant the minimum required group/project permission. Never fall back to the agent's personal namespace.

**Complete when:** each remote's forge, user-owned namespace, repository path, purpose, default branch, and the agent's collaborator role are known; no uncommitted user work has been disturbed.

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

**Complete when:** the user has explicitly confirmed the milestone plan and the confirmed structure is represented in GitLab.

### 3. Verify GitLab agent identity

Verify the GitLab CLI/API or Git transport identity before creating remote artifacts. Confirm that it is the authorized agent account acting as a member of the user's project, not as the project owner and not as the user's identity. Verify the project path remains under the user's namespace.

Use a dedicated agent branch namespace where practical, such as:

```text
agent/<task-slug>
```

Before the first agent-authored commit in each repository, set the approved agent author and committer identity using repository-local configuration only. For this profile, use:

```bash
git config --local user.name "Agent Bot"
git config --local user.email "agent@aberrrrrrr.space"
```

Never change `--global` or `--system` Git identity. Do not inherit the user's identity for agent-authored development commits. If another agent profile is authorized, use its explicitly approved name and email instead of inventing values.

Verify the effective identity before committing:

```bash
git config --local --get user.name
git config --local --get user.email
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

The expected author and committer must both resolve to the authorized agent identity. An empty local value, a user-owned identity, or an unexpected inherited identity is a stop condition: correct the repository-local configuration before committing.

After each commit, verify its recorded attribution:

```bash
git show -s --format='Author: %an <%ae>%nCommitter: %cn <%ce>' HEAD
```

Commit metadata and forge authentication are separate controls. Also verify that GitLab API, HTTPS, SSH, or CLI operations authenticate as the authorized `agent` account. A correct `Agent Bot` commit does not prove the push used the agent account, and a correct GitLab login does not prove commit attribution.

Ordinary development commits must use the agent as both author and committer. A protected-branch merge commit may use the user's GitLab identity when repository policy requires the owner to merge, but it must not rewrite the underlying agent-authored commits or imply that the user authored them.

**Complete when:** the repository-local author and committer are the approved agent identity, the GitLab transport/API account is the authorized agent collaborator, the project remains user-owned, and the branch is based on the intended GitLab target branch.

### 4. Track development and backlog in GitLab

Perform development in focused GitLab branches. Use the confirmed milestone as the project-level container, issues as durable units of work, merge requests as implementation and review records, and CI as validation evidence.

Maintain visible progress throughout development:

- Link branches and merge requests to their issues and milestone.
- Self-assign issues the agent owns and move them through the project's workflow labels or board states.
- Post concise updates when work starts, reaches a meaningful checkpoint, becomes blocked, changes scope, or finishes.
- Reflect progress in issue checklists, milestone completion, merge-request descriptions, and pipeline results.
- Record decisions and validation in GitLab even when the discussion also occurred in chat.
- Close issues only when their acceptance criteria are met; otherwise leave them open with the remaining work stated explicitly.
- Update the GitLab Wiki when implementation changes durable setup, architecture, operational procedures, conventions, or decisions.
- Keep Wiki pages focused on internal project knowledge; link them to relevant GitLab issues and merge requests for traceability.
- Do not prepare GitHub Wiki copies or export collaboration pages into the code repository.

Create a new self-assigned issue when discovered work should persist beyond the immediate edit. Use the project's existing issue types and labels; when none exist, prefer clear categories such as:

- `type::bug` for reproducible defects or regressions.
- `type::feature` for new user-facing capability.
- `type::enhancement` for improvement to existing behavior.
- `type::technical-debt` for maintainability or architecture cleanup.
- `type::docs` and `type::test` for substantial documentation or test work.
- `todo` or `follow-up` for concrete future work that does not yet justify implementation in the current milestone.

Every created issue should include the observed need, rationale, proposed outcome, acceptance criteria, relevant links, priority or severity when known, milestone or backlog placement, and explicit ownership. Avoid creating duplicate or vague issues; search first, then comment on or extend an existing issue when appropriate.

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
| GitLab issue/backlog/progress updates | Authorized agent GitLab identity | No, within confirmed milestones |
| GitLab Wiki updates | Authorized agent GitLab identity | No, within confirmed milestones; never copied to GitHub |
| GitLab `@user` decision request | Agent identity | Only when user input is actionable and needed |
| GitLab branch/commit/MR/comment/CI | Authorized agent GitLab identity | No, within assigned task scope |
| GitLab merge to working target | Agent identity only if repository policy permits | Follow project merge policy |
| GitHub fetch/read/check status | User-owned or anonymous read access | No write approval implied |
| GitHub push/PR/merge/tag/release | Verified user GitHub identity | Yes, explicit final confirmation |
| Rewriting authorship or signing as user | Verified user identity and signing setup | Yes, explicit instruction |

## Pitfalls

- Creating a project under the agent's personal namespace makes the agent the owner and breaks the collaboration model. Create only under a user-owned namespace, or stop and request access.
- Agent Developer or Maintainer permissions do not transfer ownership. The user remains the namespace/project owner and controls membership, visibility, archival, transfer, and deletion.
- Starting implementation before milestone confirmation turns assumptions into committed scope. Stop after planning until the user confirms.
- Local TODO lists and chat updates are not durable project tracking. Important future or discovered work belongs in GitLab issues.
- Creating an issue for every minor thought produces backlog noise. Create issues only for actionable work with a clear outcome and acceptance criteria.
- Overusing `@username` makes real blockers easy to miss. Mention the user only with a specific decision or action request.
- Treating an unspecified "push" or "publish" request as GitHub violates the forge boundary. Default to GitLab unless the user explicitly names GitHub.
- Mirroring the GitLab Wiki or copying issue/MR discussions into GitHub leaks the collaboration process. GitHub receives only approved final code output.
- Public usage documentation may be part of the code deliverable, but it must be purpose-written for users rather than exported from internal GitLab Wiki or discussion history.
- A GitLab mirror can be stale. Fetch and compare before branching and again before promotion.
- Setting only `user.name`, relying on an inherited email, or checking identity only after committing can misattribute agent work. Configure and verify both repository-local fields before the first commit.
- `git config user.name` does not prove remote authentication identity. Verify both commit metadata and forge credentials.
- An authenticated `gh` session may point to the agent's account. Never treat successful authentication as sufficient identity proof.
- SSH host aliases may select different keys. Verify which account the GitHub remote authenticates as before writing.
- Mirroring tools, CI jobs, or webhooks may auto-push to GitHub and bypass the confirmation gate. Disable or constrain automatic write-back unless the user has explicitly approved that automation.
- GitLab approval is not automatically GitHub publication approval. The final gate must name the current candidate and destination.
- Do not rewrite agent-authored history merely to make it appear user-authored. Authorship must remain truthful unless the user deliberately creates an approved final commit under their identity.

## Verification Checklist

- [ ] GitLab and GitHub remote roles are explicit.
- [ ] Every project is under a user-owned namespace; the agent is only a member/collaborator.
- [ ] The agent did not create or retain a project under its personal namespace.
- [ ] Unqualified repository actions were interpreted as GitLab; GitHub was targeted only when explicitly named.
- [ ] Daily development and collaboration occurred in GitLab.
- [ ] GitLab write operations used the authorized agent identity.
- [ ] Repository-local `user.name` and `user.email` match the approved agent identity.
- [ ] Agent-authored commits record the agent as both author and committer.
- [ ] GitLab transport/API authentication was verified separately from commit metadata.
- [ ] No global or system Git identity was modified.
- [ ] Milestones, issues, MR discussions, progress logs, decisions, and Wiki pages remain GitLab-only.
- [ ] The GitHub candidate contains only final code deliverables and necessary public repository files.
- [ ] The final candidate is identified by commit SHA or immutable MR state.
- [ ] The user explicitly approved synchronization of that candidate to that GitHub destination.
- [ ] GitHub credentials were verified as belonging to the user-designated account.
- [ ] No agent or bot GitHub credential was used.
- [ ] Destination divergence, branch protections, tests, and CI were checked.
- [ ] GitHub contains exactly the approved content and history operation.
- [ ] GitLab records the resulting GitHub commit, pull request, tag, or release.
