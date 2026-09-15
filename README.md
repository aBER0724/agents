# aBER Agent Skills

A curated collection of the skills used regularly in this profile for Hermes, research, Japanese graduate admissions, Obsidian, automation, and software work.

The repository is intentionally small: stale, archived, duplicate, provider-specific, and unused runtime skills are excluded. Current curated set: **52 skills**.

## Curation rule

- Active skills used at least **15 times** are retained.
- Core Hermes, Obsidian, GitHub, and research skills are retained explicitly for recurring workflows.
- `.archive/`, curator backups, runtime caches, duplicate provider mirrors, and local session state are excluded.
- `skills-manifest.json` records source family, usage count, state, and copied files.

## Layout

```text
agent-skills/
├── README.md
├── skills-manifest.json
└── skills/
    ├── <skill-name>/SKILL.md
    └── ...
```

### Hermes and agents

- [codex-research-and-remote-workflows](skills/codex-research-and-remote-workflows/)
- [hermes-agent](skills/hermes-agent/)

### Creative

- [horoscope-daily](skills/horoscope-daily/)

### Operations

- [cloudpaste-webdav](skills/cloudpaste-webdav/)
- [daily-news](skills/daily-news/)
- [hermes-lifeos-integration](skills/hermes-lifeos-integration/)
- [oriendaily-cron-safety](skills/oriendaily-cron-safety/)

### GitHub

- [github-operations](skills/github-operations/)

### Obsidian and notes

- [obsidian](skills/obsidian/)
- [obsidian-templater-workflows](skills/obsidian-templater-workflows/)
- [obsidian-vault-architecture](skills/obsidian-vault-architecture/)
- [obsidian-webdav](skills/obsidian-webdav/)

### Productivity

- [anki-connect](skills/anki-connect/)
- [daily-morning-report](skills/daily-morning-report/)
- [dida365-daily-task](skills/dida365-daily-task/)
- [i-have-adhd](skills/i-have-adhd/)
- [jp-research-proposal](skills/jp-research-proposal/)
- [jp-university-admission-notion](skills/jp-university-admission-notion/)
- [obsidian-templater-entity-creation](skills/obsidian-templater-entity-creation/)
- [rote](skills/rote/)
- [ticktick-mcp](skills/ticktick-mcp/)

### Research

- [citation-audit](skills/citation-audit/)
- [grounded-citations](skills/grounded-citations/)
- [research-lit](skills/research-lit/)

### Software development

- [ai-slop-taste](skills/ai-slop-taste/)
- [hermes-agent-skill-authoring](skills/hermes-agent-skill-authoring/)
- [kill-ai-slop](skills/kill-ai-slop/)
- [gitlab-first-agent-development](skills/gitlab-first-agent-development/)
- [software-development-workflows](skills/software-development-workflows/)
- [trellis-before-dev](skills/trellis-before-dev/)
- [trellis-brainstorm](skills/trellis-brainstorm/)
- [trellis-break-loop](skills/trellis-break-loop/)
- [trellis-channel](skills/trellis-channel/)
- [trellis-check](skills/trellis-check/)
- [trellis-continue](skills/trellis-continue/)
- [trellis-finish-work](skills/trellis-finish-work/)
- [trellis-meta](skills/trellis-meta/)
- [trellis-session-insight](skills/trellis-session-insight/)
- [trellis-spec-bootstrap](skills/trellis-spec-bootstrap/)
- [trellis-start](skills/trellis-start/)
- [trellis-update-spec](skills/trellis-update-spec/)

## Quick start

```bash
git clone https://github.com/aBER0724/agent-skills.git
cd agent-skills
cp -R skills/obsidian-webdav ~/.agents/skills/
```

Personal credentials are not included. Credential-like values are replaced with placeholders before publication. Never add `.env`, private keys, session databases, or runtime caches.
