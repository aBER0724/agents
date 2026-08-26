---
name: obsidian-templater-entity-creation
description: Use for Obsidian Templater entity records over WebDAV.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Obsidian, Templater, WebDAV, professor-records]
    related_skills: [obsidian-webdav, obsidian-vault-architecture]
---

# Obsidian Templater Entity Creation

## When to Use

Use this skill when creating structured Obsidian entity records from a Templater template, especially professor/contact suites over OpenList WebDAV.

## Core contract

A Templater file is a **rendering recipe**. The target entity folder must contain finished Markdown notes, not the raw Templater source and not an accidental `Untitled.md` copy.

For the professor suite used by aBER, the expected structure is:

```text
1-Project/MasterExam/套磁/{学校略称}-{教授名}/
├── 套磁信_{学校全称}_{教授/研究室简称}.md
├── 研究計画書_{学校全称}_{教授/研究室简称}.md
└── 面接準備_{学校全称}_{教授/研究室简称}.md
```

## Workflow

1. **Preflight before any write**
   - Use the configured OpenList host and the vault prefix from the active WebDAV skill.
   - Perform read-only `OPTIONS /dav/`, then `PROPFIND /dav/` with `Depth: 1`.
   - If either fails, stop before `MKCOL`, `PUT`, `GET`, or `DELETE`.

2. **Inspect live structure**
   - List the exact parent directory before creating an entity.
   - If the target entity directory exists, list it and inspect all existing files.
   - Treat stale `Untitled.md`, duplicate near-names, or partial suites as evidence requiring cleanup/repair decisions; never silently overwrite or leave them behind.
   - Inspect the relevant `.base` view and at least one representative entity note to preserve the vault's actual schema and link conventions.

3. **Resolve factual metadata**
   - Prefer official university/lab pages and researchmap.
   - Record university, lab name, lab URL, department/profile URL, research keywords, and a research theme.
   - Never infer an email address from a naming pattern. If no authoritative email is published, leave `Email:` blank and preserve the official profile URL in `Lab HP` or `Dept HP`.
   - Mark uncertain fields explicitly in the note body or checklist rather than presenting them as confirmed.

4. **Render the suite**
   - If Obsidian GUI and Templater are available, use the Templater prompts and create the suite in the vault.
   - If GUI execution is unavailable, reproduce the template's resolved output deterministically with a script and upload the finished Markdown directly. Keep the same filenames, frontmatter keys, headings, links, and checklist structure.
   - Preserve the common frontmatter keys: `University`, `Prof Name`, `Email`, `Send Date`, `Email Status`, `Lab`, `Lab HP`, `Match`, `Keywords`, `ResearchTheme`, `研究計画書`, and `面接準備`.
   - Ensure the three notes link to one another with local wikilinks.
   - Keep research-plan and interview notes substantive enough to be useful; avoid an empty shell when the source metadata supports an initial outline.

5. **Verify remote results**
   - After each entity, list the directory and confirm the expected three filenames.
   - `GET` every created file and compare exact bytes or SHA-256 to the local rendered content.
   - Before reporting success, perform a final parent listing and confirm all requested entity directories are present.

## Important pitfalls

- Do not upload the raw template into a professor folder. A raw template has `<% ... %>` blocks and may appear as `Untitled.md` if the GUI/template run was not completed.
- Do not guess a professor's email. Blank is safer than a plausible but false address.
- Do not assume a target directory is empty merely because it was recently created; list it after `MKCOL` and after every batch.
- Do not use `client.check()` as the only verification on OpenList/Alist; use directory listing plus GET round-trip.
- Do not create a second entity folder when an exact target already exists. Preserve the user's existing `{school-short}-{professor}` naming convention character-for-character.

## Support reference

See `references/professor-suite-creation.md` for the validated field mapping, source facts, and the exact OpenList preflight/upload/verification sequence used for this vault.
