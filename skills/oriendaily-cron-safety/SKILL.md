---
name: oriendaily-cron-safety
description: Safe OrienDaily cron testing and Rich Message preview workflow.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [oriendaily, telegram, cron, rich-message, safety]
---

# OrienDaily Cron Safety

Use this when testing, previewing, or modifying OrienDaily Telegram channel jobs.

## Hard rule

Never run production OrienDaily cron jobs just to preview content.

Production jobs may contain inner Telegram Bot API calls that post directly to the real channel, regardless of the cron `deliver` field. The cron `deliver` field can be only a callback/log destination; it is not proof that channel content is safe.

## Channels

- Production OrienDaily: `-1003939091309`
- Dev preview channel: `-1003993864069`

## Existing safety pattern

Create separate manual dev jobs for previewing. They must:

1. Copy the production prompt/content logic.
2. Replace every channel target with dev channel only.
3. Remove the production channel ID from the prompt entirely when possible.
4. Use a far-future one-shot schedule such as `2099-01-01T00:00:00+00:00` so it never auto-runs.
5. Be triggered only by explicit `cronjob run`.
6. Be re-armed after each run if the scheduler marks it completed.
7. Lock deterministic side effects to helper scripts: fixed card generator, ImgBed uploader, and rich sender; do not let the model improvise those HTTP calls or generate card artwork.

Known dev Rich Message preview job:

- `86e8e9b5fb41` — `orien-daily-morning-rich-dev-manual`

## Rich Message sending

Do not let the model hand-write raw `sendRichMessage` HTTP calls in prompts. Use the verified wrapper:

```bash
python3 <HERMES_SCRIPTS>/telegram_send_rich.py --dev-only --chat-id -1003993864069 /tmp/orien_daily_rich.md
```

The wrapper:

- Reads the active, uncommented `TELEGRAM_BOT_TOKEN` from `<HERMES_HOME>/.env`.
- Calls Telegram Bot API `sendRichMessage`.
- Refuses non-dev targets when `--dev-only` is set.
- Refuses markdown containing the production channel ID.

For local images in Rich Messages, upload them to CloudFlare-ImgBed first; Rich Markdown media blocks require HTTP/HTTPS URLs. See `references/rich-message-imgbed.md` for the verified upload API, helper scripts, and the current preferred whole-line `<sup>...</sup>` news format.

## Hashtag and spacing validation for Rich Message previews

Rich Markdown parses a line beginning with `#` as a heading/H1. For visible Telegram hashtags that must remain hashtags without becoming headings, never place the hashtag at the beginning of a line and do not rely on backslash or HTML-entity escaping. Use ordinary text before it, for example:

```markdown
频道：#早报
```

Keep the news list visually separated: leave at least one blank line between the channel title and item 1, between every news item, and between item 8 and the trailing tag line (`频道：#早报` or `频道：#晚报`). Before triggering a DEV preview, inspect both the morning and evening templates and the final generated content; verify there are no lines matching `^\s*#`, `^\s*\\#`, or heading-like entity workarounds where a visible hashtag is intended. Then run only the manual DEV job and verify its execution result and, when available, the sender/helper log or channel receipt; a scheduler `execution_success` alone is not proof that Telegram delivered the Rich Message.

## Editing existing Rich Messages

Do **not** edit production Rich Messages unless the edit path is verified to preserve Rich structure. A dev-channel probe showed:

- `editRichMessage` → Bot API `404 Not Found`
- `editMessageRich` → Bot API `404 Not Found`
- `editMessageText` → succeeds, but converts the Rich Message into a normal text message and destroys the Rich layout

Therefore, if the user asks to modify already-published OrienDaily Rich posts, do not use `editMessageText` as a fallback. Treat that as a layout-breaking downgrade. If no verified Rich-preserving edit API is available, leave old posts unchanged and patch future templates/prompts instead.

## Style rules for Rich Message news previews

Rich Message removes the old `sendPhoto caption` 1024-character limit, but long titles still ruin the layout.

For each news item, the current preferred Rich format is whole-line superscript with normal numeric labels:

```markdown
<sup>1. [短中文标题](URL) — 关键词摘要</sup>
```

Constraints:

- Use normal numeric labels `1.` ... `8.`, not emoji labels.
- Wrap the entire item line in `<sup>...</sup>`, not just the number.
- Leave a blank line before `频道：@OrienDaily` so it does not stick to item 8.
- Title: rewrite, do not translate literally.
- Title length: 6–12 Chinese characters, maximum 14.
- Summary: 8–14 Chinese characters, keyword-style judgment.
- No English/Japanese long titles in display text.
- No colon-heavy subtitles, bracket explanations, or long clauses.
- Goal: each item should fit roughly one visual line on Telegram.

Good examples:

```markdown
1. [GPU融资绕圈](URL) — 泡沫风险升温
2. [Mesh跑LLM](URL) — 分布式推理实验
3. [Tao试AI编码](URL) — 旧应用重构样本
4. [无人车遭施压](URL) — 监管压力加大
```

## Incident to avoid repeating

A production morning cron was once run during preview testing. Its prompt contained an inner Bot API call to the production channel, which caused accidental real-channel posts. Those posts had to be deleted. Do not repeat this failure.
