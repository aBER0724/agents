# aBER Agent Skills

A curated collection of the skills used regularly in this profile for Hermes, research, Japanese graduate admissions, Obsidian, automation, and software work.

The repository is intentionally small: stale, archived, duplicate, provider-specific, and unused runtime skills are excluded. Current curated set: **25 skills**.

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

- `codex-research-and-remote-workflows`
- `hermes-agent`

### Creative

- `horoscope-daily`

### Operations

- `cloudpaste-webdav`
- `daily-news`
- `hermes-lifeos-integration`
- `oriendaily-cron-safety`

### GitHub

- `github-operations`

### Obsidian and notes

- `obsidian`
- `obsidian-templater-workflows`
- `obsidian-vault-architecture`
- `obsidian-webdav`

### Productivity

- `anki-connect`
- `daily-morning-report`
- `dida365-daily-task`
- `jp-research-proposal`
- `jp-university-admission-notion`
- `obsidian-templater-entity-creation`
- `rote`
- `ticktick-mcp`

### Research

- `citation-audit`
- `grounded-citations`
- `research-lit`

### Software development

- `hermes-agent-skill-authoring`
- `software-development-workflows`

## Quick start

```bash
git clone https://github.com/aBER0724/agent-skills.git
cd agent-skills
cp -R skills/obsidian-webdav ~/.agents/skills/
```

Personal credentials are not included. Credential-like values are replaced with placeholders before publication. Never add `.env`, private keys, session databases, or runtime caches.
