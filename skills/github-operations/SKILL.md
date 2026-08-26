---
name: github-operations
description: "GitHub operations umbrella: authentication, repository management, issues, pull requests, CI, and code reviews via git, gh, or REST."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, git, gh, pull-requests, issues, code-review, ci, repository-management]
---

# GitHub Operations

Use this umbrella for GitHub work that spans authentication, repositories, issues, pull requests, CI, and reviews. Prefer `gh` when available, use plain `git` for local repository state, and fall back to REST/curl only when `gh` is unavailable or insufficient.

## Preflight

1. Confirm repository context with `git status` and remotes.
2. Confirm GitHub auth with `gh auth status` when PR/issue/API work is needed.
3. Use the repository's existing branch, commit, and PR conventions.
4. Never commit, push, merge, or delete branches unless the user requested that side effect.

## Authentication

- Set up `gh` auth for API-rich workflows.
- Use HTTPS tokens or SSH keys when only `git` transport is needed.
- Keep secrets out of command output and do not paste tokens into chat.

## Repository management

- Clone, fork, create repositories, configure remotes, and manage releases as repository-level operations.
- Verify remote URLs and default branches before destructive operations.

## Issues

- Search existing issues before creating new ones.
- For triage, capture labels, assignees, milestone/project, reproduction notes, and acceptance criteria.
- Prefer concise issue bodies with enough diagnostic context to reproduce.

## Pull request lifecycle

- Branch from the correct base, keep diffs focused, and write PR bodies with motivation, changes, tests, and risks.
- For CI, inspect failing jobs/logs before proposing fixes.
- Avoid merging unless the user explicitly asks.

## Code review

- Review local diffs or PR diffs for correctness, regressions, tests, security, and maintainability.
- Prioritize actionable findings over exhaustive style commentary.
- If posting inline comments, verify exact file/line positions from the current diff.
