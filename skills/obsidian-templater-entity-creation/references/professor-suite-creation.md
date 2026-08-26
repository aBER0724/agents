# Professor suite creation reference

## Validated target shape

```text
Obsidian/1-Project/MasterExam/套磁/{学校略称}-{教授名}/
├── 套磁信_{学校全称}_{教授/研究室简称}.md
├── 研究計画書_{学校全称}_{教授/研究室简称}.md
└── 面接準備_{学校全称}_{教授/研究室简称}.md
```

## Required common frontmatter

Keep the schema aligned with `套磁.base` and existing notes:

```yaml
University: "[[大学名]]"
Prof Name: 教授姓名
Email: 
Send Date: 
Email Status: Not Send
Lab: 研究室名
Lab HP: https://official-lab-or-profile-url
Match: 0
Keywords:
  - "keyword"
ResearchTheme: "研究主题"
研究計画書: "[[研究計画書_...]]"
面接準備: "[[面接準備_...]]"
```

The research-plan note should also link back to `套磁信` and forward to `面接準備`; the interview note should link to both related notes.

## Session-validated source facts

- 久住憲嗣: 芝浦工業大学; `hisazumi@shibaura-it.ac.jp` was confirmed on the official Hisazumi Lab homepage. Official lab URL: `https://hisazumi.jp/`. Research directions visible on the lab site: software engineering, LLM-driven automatic bug fixing/test generation, dependable autonomous systems/Cyber-Physical Systems, context-oriented programming, tangible programming.
- 杉本徹: 芝浦工業大学 工学部 教授; official language-processing lab URL: `http://www.lang.ise.shibaura-it.ac.jp/`; profile URL: `https://researchmap.jp/read0080392`. Public profile confirms natural language processing, artificial intelligence, dialogue, information retrieval/recommendation, language generation. No authoritative public email was confirmed, so `Email:` remains blank.

## OpenList verification recipe

1. `OPTIONS /dav/` -> expect `200`.
2. `PROPFIND /dav/` with `Depth: 1` -> expect `207`.
3. `PROPFIND /dav/Obsidian/1-Project/MasterExam/套磁/` -> inspect target directory.
4. `MKCOL` only if the exact entity directory is absent.
5. `PUT` each rendered Markdown note with `Content-Type: text/markdown; charset=utf-8`.
6. List each entity directory and verify all three filenames.
7. `GET` every uploaded note and compare byte length plus SHA-256 to the local rendered content.

## Failure signature to avoid

If a raw Templater source containing `<%* ... %>` appears as `Untitled.md` inside the entity directory, the template was copied rather than rendered. Remove or repair it only after checking the directory and preserving any user-authored content.