---
name: claude-design-system-prompt-main
description: Use the Claude Design System Codex prompt and its procedural design skills for UI direction, prototypes, design-system extraction, accessibility review, anti-slop audits, hierarchy/rhythm review, interaction states, and polish passes.
user-invocable: true
---

# Claude Design System Prompt

Use this skill for design-oriented frontend work, product UI exploration, interactive prototypes, design-system extraction, visual review, accessibility review, AI-slop review, hierarchy/rhythm review, interaction-state review, and final polish passes.

This installed package contains both Claude and Codex variants. In Codex, prefer the Codex variant unless the user explicitly asks to inspect or adapt the Claude version.

## Required Loading

1. Read `codex/system-prompt.md` completely before taking design actions.
2. If the request matches a procedural skill listed in chapter 20 of `codex/system-prompt.md`, read the matching file in `codex/skills/` completely before acting.
3. Read `codex/AGENTS.md` for the package-specific Codex operating notes when applying this skill.
4. Follow the selected procedural skill in sequence. Verification stays in-loop: render or inspect the output yourself and report concrete findings.

## Included Codex Procedures

- `accessibility-audit`
- `ai-slop-check`
- `component-extract`
- `design-system-extract`
- `discovery-questions`
- `frontend-aesthetic-direction`
- `generate-variations`
- `hierarchy-rhythm-review`
- `interaction-states-pass`
- `make-a-deck`
- `make-a-prototype`
- `make-tweakable`
- `polish-pass`
- `wireframe`
