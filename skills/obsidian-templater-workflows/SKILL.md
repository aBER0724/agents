---
name: obsidian-templater-workflows
description: Use for Obsidian Templater multi-note entity workflows.
tags: [Obsidian, Templater, WebDAV, MasterExam, 套磁]
---

# Obsidian Templater Workflows

Use this class-level skill when creating, repairing, or syncing Obsidian Templater templates that turn one input into a structured entity folder and related notes. It is especially relevant to project entities such as `1-Project/MasterExam/套磁/{school}-{professor}/`, but the workflow generalizes to other multi-note domains.

## Governing principles

1. **Inspect before designing.** The live vault is authoritative for folder names, filename conventions, frontmatter keys, tags, and section order. Do not design from memory or from a generic template.
2. **Treat an entity folder as the unit of work.** If the vault groups an entity's email, research plan, and interview preparation together, the template should create or update the whole group rather than producing a flat standalone note.
3. **Create complete useful notes.** The primary note must contain the full working body (not only frontmatter); related notes should have a usable scaffold and reciprocal wikilinks.
4. **Preserve project boundaries.** MasterExam application materials belong under `1-Project/MasterExam/`; do not route them to `3-Resource/Article/` or an archive relationship folder.
5. **Separate remote delivery from local execution claims.** Uploading and GET-verifying a template over WebDAV does not prove that Templater executed it inside Obsidian. Report these as separate verification layers.

## Proven workflow

### 1. Establish the live WebDAV context

For this vault, use the OpenList WebDAV host `openlist.aberrrrrrr.space` and the vault root `/dav/Obsidian/`.

Before any write, perform a read-only preflight:

- `OPTIONS /dav/`
- `PROPFIND /dav/` with `Depth: 1`

Stop if either check fails. Then list the exact parent directory before creating a folder or file. URL-encode every path segment when using raw `http.client`; this is required for spaces and CJK paths.

Use the WebDAV procedures in `obsidian-webdav` and the detailed reproduction notes in `references/relationship-professor-suite.md`.

### 2. Inspect the target entity domain

For a professor-contact/template task, inspect in this order:

1. `1-Project/MasterExam/` to confirm the project boundary.
2. `1-Project/MasterExam/套磁/` to enumerate existing entity directories and the `.base` view.
3. At least one representative entity folder, preferably more than one school, to see naming variation.
4. The representative `套磁信_*.md`, `研究計画書_*.md`, and `面接準備_*.md` files.
5. `0-Config/Templates/` and `0-Config/Scripts/` to reuse existing Templater helpers rather than inventing parallel conventions.

Record differences instead of normalizing them blindly. Existing files vary in whether they include `Dept HP`, how they format `Keywords`, and whether the filename suffix is a surname, romanization, or lab nickname. Make those values explicit prompts in the new template.

### 3. Match the live 套磁 structure

The observed canonical entity shape is:

```text
1-Project/MasterExam/套磁/
└── {学校略称}-{教授名}/
    ├── 套磁信_{学校全称}_{教授/研究室简称}.md
    ├── 研究計画書_{学校全称}_{教授/研究室简称}.md
    └── 面接準備_{学校全称}_{教授/研究室简称}.md
```

The primary contact note normally uses:

```yaml
University: "[[大学名]]"
Prof Name: 教授姓名
Email: 
Send Date: 
Email Status: Not Send
Lab: 
Lab HP: 
Match: 
Keywords:
  - ""
ResearchTheme: ""
研究計画書: "[[研究計画書_...]]"
面接準備: "[[面接準備_...]]"
```

Its body should include, at minimum:

- `#Relationship/Prof #Master/{学校略称}`
- `## Info`
- a keyword/match callout
- a pre-send checklist
- `## 正式版 (日本語)`
- `## 中文对照与解说`
- `## 发送注意事项`
- `## カスタマイズ箇所チェックリスト`

The research-plan and interview-prep notes should carry the same professor identity and research theme in frontmatter and link back to the contact note. Keep them as distinct files because the live vault treats them as distinct deliverables.

### 4. Implement the Templater flow

Use the vault's existing helpers where applicable:

- `tp.system.prompt()` for free-text fields.
- `tp.system.suggester()` for controlled values such as `Email Status`.
- `tp.user.prompt_list(tp, "Keywords")` for comma-separated lists.
- `tp.user.move_and_rename(tp, targetDir, newName)` when the current note should become the primary entity note.

For a one-shot suite template, the robust sequence is:

1. Prompt for school short name/full name, professor name, filename/lab suffix, contact fields, research theme, keywords, status, and send date.
2. Build one canonical `targetDir` such as `1-Project/MasterExam/套磁/${schoolShort}-${profName}`.
3. Create the directory only if it does not already exist.
4. Move the current file to the primary contact filename, e.g. `套磁信_${schoolFull}_${suffix}`.
5. Create the two related files with `tp.file.create_new(content, filename, false, targetDir)`.
6. Write reciprocal wikilinks and the same identity fields into all three notes.
7. Finish the primary note with the complete email workflow body, not a placeholder-only shell.

`tp.file.create_new` accepts a content string as its first argument and a vault-relative folder as its fourth argument. Passing a content string is useful here because it creates the child notes without recursively invoking the suite template. The official Templater file-module API documents this signature; keep the usage in the template explicit.

### 5. Make filenames and values safe

- Prompt for the filename suffix instead of deriving a potentially wrong romanization.
- Sanitize `/` and `\\` in user-entered filename components before constructing paths.
- Use the exact existing CJK school spelling found during inspection.
- Do not silently overwrite an existing entity file. The existing `move_and_rename` helper aborts when the destination exists; retain that safety behavior or add an explicit overwrite decision.
- Keep frontmatter values valid YAML. Quote URLs and research titles when they can contain punctuation; escape embedded double quotes.

### 6. Upload and verify the template

When the template is stored remotely:

1. Preflight `/dav/` as above.
2. `PROPFIND` the exact `0-Config/Templates/` directory.
3. Confirm whether the target filename already exists.
4. Upload with raw `http.client` PUT when it avoids library/path-encoding issues.
5. Check the target directory listing for the filename.
6. GET the file back and compare bytes or SHA-256 with the local source.

Do not use `client.check()` as the only existence or upload test; OpenList/Alist can return false positives for it. If Remotely Save is used, the user may need to trigger a manual sync after the upload. If Templater's `trigger_on_file_creation` is enabled, disable it temporarily before syncing a newly uploaded template or generated note, then re-enable it after the sync is confirmed.

## Verification checklist

Before reporting completion, verify all applicable layers separately:

- [ ] The target parent was listed before writing.
- [ ] The template is in the intended `0-Config/Templates/` directory.
- [ ] Remote directory listing shows the file.
- [ ] Remote GET round-trip matches the local bytes.
- [ ] The template contains the expected target directory and three filename patterns.
- [ ] Frontmatter keys and tags match representative live notes.
- [ ] The primary note contains full Japanese, Chinese, sending-notes, and customization sections.
- [ ] Obsidian GUI execution has been smoke-tested, or is explicitly marked as not yet tested.

## Common pitfalls

- **Wrong account/path:** the OpenList `Orien` view exposes the vault under `/dav/Obsidian/`; do not assume the legacy account's root layout.
- **Wrong CJK variant:** list the parent and copy the exact directory name; `募集要項` and `募集要项` are different paths.
- **Flat output:** do not create three files directly under `套磁/`; create the professor entity subdirectory.
- **Incomplete contact note:** frontmatter-only output is not a finished 套磁信.
- **Template recursion:** creating child notes from another template can recursively trigger prompts; use a content string with `tp.file.create_new` for the child scaffolds.
- **False success:** a `201 Created` or a successful remote listing proves upload, not that Obsidian/Templater ran the template.
- **Duplicate entity:** list the entity directory first and stop or ask before creating near-duplicate folders.

## Related skills and support files

- Use `obsidian-vault-architecture` for PARA boundaries, entity-folder rules, tags, naming, and project-vs-area decisions.
- Use `obsidian-webdav` for OpenList connection, URL encoding, WebDAV verification, rate limiting, and sync safety.
- See `references/relationship-professor-suite.md` for the observed live structure, field variations, and a reproducible validation recipe.
