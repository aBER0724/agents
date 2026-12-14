---
name: software-development-workflows
description: "Software development workflow methods: planning, spikes, debugging, TDD, debugger attachment, and pre-commit review."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [software-development, planning, spike, debugging, tdd, code-review, python, node]
---

# Software Development Workflows

Use this umbrella when the user asks for a coding workflow method rather than a product-specific integration: implementation planning, throwaway validation spikes, systematic debugging, test-driven development, debugger attachment, or pre-commit review.

## Pick the method

- **Plan:** when the user asks for an actionable implementation plan or explicitly wants planning before edits.
- **Spike:** when uncertainty is high and a small disposable experiment can validate feasibility before building.
- **Systematic debugging:** when behavior is broken and root cause must be understood before patching.
- **TDD:** when the user asks for tests-first development or the safest path is RED-GREEN-REFACTOR.
- **Debugger attachment:** when runtime inspection beats logs, especially Python `debugpy` or Node `--inspect` flows.
- **Pre-commit review:** when changes are ready and need security/quality gates before handoff.

## Planning workflow

1. Identify scope, constraints, files likely to change, and validation commands.
2. Break work into bite-sized, ordered tasks with acceptance criteria.
3. Do not turn planning into implementation unless the user asked for execution.

## Spike workflow

1. Build the smallest disposable artifact that tests the risky assumption.
2. Keep it isolated from production paths unless the user wants it promoted.
3. Record the result, decision, and cleanup/promotion path.

## Systematic debugging workflow

1. Reproduce or observe the failure.
2. Localize the failing layer with logs, instrumentation, tests, or debugger state.
3. Fix the root cause, not the symptom.
4. Verify the original failure path and avoid unrelated fixes.

## TDD workflow

1. Write or identify a failing test that captures the desired behavior.
2. Make the minimal change to pass.
3. Refactor while keeping tests green.

## Debugger workflows

- For Python, use `debugpy`/DAP or targeted `pdb` only when interactive runtime state is necessary.
- For Node, use `--inspect` and Chrome DevTools Protocol style inspection when event-loop/runtime state matters.
- Always detach/stop debug processes cleanly.

## Review workflow

- Inspect diffs for correctness, regressions, tests, security, and maintainability.
- Run focused validation where practical.
- Report only actionable findings and clearly separate confirmed issues from risks.
