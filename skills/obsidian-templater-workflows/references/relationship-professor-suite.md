# Reference: Professor-suite Templater session

## Observed live structure

Inspection of the OpenList vault showed:

```text
/dav/Obsidian/1-Project/MasterExam/套磁/
├── 套磁.base
├── 東科-佐久間淳/
├── 東科-栗原淳/
├── 東科-田中圭介/
├── 理科大-五十嵐保隆/
├── 理科大-松澤智史/
├── 理科大-桂田浩一/
├── 理科大-植松幸生/
├── 理科大-滝本宗宏/
├── 理科大-藤沢匡哉/
├── 立命館-上原哲太郎/
├── 立命館-宮地秀至/
├── 立命館-野島良/
├── 芝浦工-上岡英史/
├── 芝浦工-久住憲嗣/
├── 芝浦工-新熊亮一/
├── 芝浦工-福田浩章/
├── 都立大-酒井和哉/
├── 阪大-小泉佑揮/
└── 阪大-猪俣敦夫/
```

A complete entity generally contains three files:

```text
套磁信_{学校全称}_{教授/研究室简称}研.md
研究計画書_{学校全称}_{教授/研究室简称}研.md
面接準備_{学校全称}_{教授/研究室简称}研.md
```

Representative primary-note frontmatter uses:

```yaml
University: "[[東京科学大学]]"
Prof Name: 佐久間淳
Email: sakuma@comp.isct.ac.jp
Send Date:
Email Status: Not Send
Lab: Sakuma Lab @ Institute of Science Tokyo + RIKEN AIP
Lab HP: https://sites.google.com/view/junsakuma
Match: 3
Keywords:
  - "差分プライバシー"
  - "連合学習"
ResearchTheme: "差分プライバシーに基づく連合学習の敵対的ロバスト性向上"
研究計画書: "[[研究計画書_東京科学大学_Sakuma研]]"
面接準備: "[[面接準備_東京科学大学_Sakuma研]]"
```

The primary note body commonly includes:

- `#Relationship/Prof #Master/{school abbreviation}`
- `## Info`
- keyword and match callouts
- `## ⚠️ 发送前必须确认`
- `## 正式版 (日本語)`
- `## 中文对照与解说`
- `## 发送注意事项`
- `## カスタマイズ箇所チェックリスト`

The live vault has field variation: some notes include `Dept HP`; some use a romanized lab suffix, while others use the professor's Japanese name; some keyword values are YAML lists and some are inline lists. Prompting for the filename suffix and optional `Dept HP` is safer than deriving them.

One entity folder (`芝浦工-久住憲嗣`) existed with no files, so a template must not infer that every existing folder is complete.

## Existing Templater infrastructure

The target template directory is:

`/dav/Obsidian/0-Config/Templates/`

Existing helpers in `/dav/Obsidian/0-Config/Scripts/` include:

- `move_and_rename.js`: moves the current note and aborts if the destination exists.
- `prompt_list.js`: comma-separated prompt to trimmed array.
- `prompt_aliases.js`: delegates to `prompt_list`.
- `execution_guard.js`: short global lock against duplicate event execution.

The official Templater file-module API documents:

```javascript
await tp.file.create_new(templateOrContent, filename, open_new = false, folder)
```

Passing a content string as the first argument and a vault-relative target folder as the fourth argument is suitable for creating the two related child notes without invoking the suite template recursively.

## WebDAV validation recipe

For OpenList:

1. `OPTIONS /dav/` must succeed.
2. `PROPFIND /dav/` with `Depth: 1` must return `207 Multi-Status`.
3. `PROPFIND /dav/Obsidian/0-Config/Templates/` before writing.
4. PUT the template with URL-encoded path segments.
5. PROPFIND the template directory again and confirm the exact filename.
6. GET the file and compare bytes or SHA-256 with the local source.

In the session, the new template was uploaded as:

`/dav/Obsidian/0-Config/Templates/Relationship-Professor Suite.md`

The verified result was `201 Created`, followed by a directory listing showing a `7926`-byte file and a GET round-trip with matching SHA-256:

`c93c5c99b55972da1524bae458eb52367dc9ac1ad73009843a7c5ac714ad3cef`

This validates remote delivery only; actual Obsidian GUI/Templater execution still requires a local smoke test.
