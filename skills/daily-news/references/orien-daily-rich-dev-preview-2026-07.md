# Orien Daily dev/manual preview + Rich Message lessons (2026-07-12)

## What went wrong

A production `orien-daily-morning` cron was manually run while trying to preview a new format. The outer cron `deliver` only controlled the framework callback, but the prompt contained inner Bot API code that sent the real post to the production channel. This polluted `@OrienDaily` with messages `2006–2009`, later deleted after explicit user authorization.

The session also produced several workflow errors:

1. A hand-built Rich Message was sent to dev with raw English titles and no Chinese editorial summarization.
2. Dev/manual clone jobs were created, but the first clone still used old `sendPhoto + caption`, so it did not test Rich Message.
3. A Rich attempt failed with 404 because the model hand-wrote the Bot API call incorrectly and then misdiagnosed it as “Bot does not support sendRichMessage”. The bot was later verified to support `sendRichMessage` via a DM probe (`message_id 10071`).

## Durable rules

1. Never preview OrienDaily by running production jobs:
   - `89448861115d` `orien-daily-morning`
   - `7c8f832fc939` `orien-daily-evening`
2. Maintain separate manual dev jobs for previews. They should be clones of production content logic, but every inner Bot API send target must be dev-only.
3. When the user says “发到测试频道/开发频道预览”, run only the dev/manual job, never the production job.
4. A dev clone must not contain the production channel ID anywhere in its prompt. A literal string search for `-1003939091309` should return false.
5. If using parked schedules, set the dev job to a far-future one-shot time such as `2099-01-01T00:00:00+00:00`; after manual run it may become `completed/enabled=false`, so re-arm before reuse.
6. If the user asks for Rich Message, do not test with `sendPhoto`; a `sendPhoto` dev clone is not a Rich test.

## Current dev/manual jobs after this session

- 朝刊 Rich dev manual: `86e8e9b5fb41` (`orien-daily-morning-rich-dev-manual`)
- 晚刊 dev manual originally created: `a4f18ac6030b` (`orien-daily-evening-dev-manual`)

Do not trust names alone; verify prompt body before running.

## Verified Rich Message sender

Do not let the model hand-code the Bot API request in every cron run. Use the deterministic wrapper:

```bash
python3 <HERMES_SCRIPTS>/telegram_send_rich.py --dev-only --chat-id -1003993864069 /tmp/orien_daily_rich.md
```

Wrapper behavior:

- Reads only the active, non-commented `TELEGRAM_BOT_TOKEN=` line from `<HERMES_HOME>/.env`.
- Calls `https://api.telegram.org/bot{token}/sendRichMessage`.
- With `--dev-only`, refuses any chat ID except `-1003993864069` and refuses markdown containing the prod channel ID.

Use this in Rich dev/manual cron prompts after the LLM has written the final markdown to `/tmp/orien_daily_rich.md`.

## Rich Message migration requirements

The user’s actual request was not merely “send a dev copy”; it was to migrate 朝刊/晚刊 preview to Telegram Bot API 10.1 Rich Messages.

Use `sendRichMessage`, not `sendPhoto`, for Rich tests:

```python
payload = {
    "chat_id": "-1003993864069",
    "rich_message": {"markdown": markdown},
}
```

Rich markdown can contain a first-line image block for a head image:

```markdown
![](https://example.com/orien_daily_card.png)

#News 🌅 **早报 7.12**

1. [GPU融资绕圈](URL) — 泡沫风险升温
...
```

Important pitfall: Rich Markdown image blocks need a retrievable URL. A local path like `<HOME>/orien_daily_card.png` is not a public image URL and will not work as a rich photo block. Do not silently replace this with a test image and call it a production-faithful preview; say the head-image hosting/file-id problem remains.

## Token-reading pitfall

`<HERMES_HOME>/.env` can contain commented `# TELEGRAM_BOT_TOKEN=` lines before the active token. Do not parse tokens with:

```python
open("<HERMES_HOME>/.env").read().split("TELEGRAM_BOT_TOKEN=")[1]
```

That can select the commented empty token and cause Bot API 404.

Use line-based parsing:

```python
token = ""
for line in open("<HERMES_HOME>/.env"):
    line = line.strip()
    if line.startswith("TELEGRAM_BOT_TOKEN=") and not line.startswith("#"):
        token = line.split("=", 1)[1].strip().strip('"').strip("'")
if not token:
    raise RuntimeError("TELEGRAM_BOT_TOKEN missing or commented")
```

Patch both production and dev prompts when this bug appears; otherwise dev tests can fail while prod remains dangerous.

## Preview output expectations

When previewing Rich Message, the user expects the same editorial output as production:

- Chinese titles, not raw English/Japanese titles.
- Chinese summaries, not raw `desc`.
- Real 8-item news selection.
- Head image at the top.
- No explanatory/test text in the channel body.
- Final agent response can be a short confirmation only.

A raw script JSON or untranslated list is not a valid preview.

## Compact one-line style requirement

aBER corrected the Rich preview layout: long translated titles cause Telegram to wrap too much. For Rich 朝刊/晚刊:

- Do not literally translate titles; rewrite them.
- Title: 6–12 Chinese characters, maximum 14.
- Summary: 8–14 Chinese characters, keyword-style judgment, not a full sentence.
- Target each item to fit one line where possible: `[短标题](URL) — 关键词摘要`.
- Avoid colons, subtitles, parenthetical explanations, and long proper-name chains.
- The channel header should be short. For 朝刊, remove `Orien Daily`; use `#News 🌅 **早报 M.D**`, where M.D is the JST month.day.

Good examples:

```markdown
1. [GPU融资绕圈](URL) — 泡沫风险升温
2. [Mesh跑LLM](URL) — 分布式推理实验
3. [Tao试AI编码](URL) — 旧应用重构样本
4. [无人车遭施压](URL) — 监管压力加大
```

Bad:

```markdown
1. [Nvidia、CoreWeave 与 Nebius：GPU 热潮里的循环融资结构](URL) — ...
```

## Remaining production migration concern

The old production jobs still use `sendPhoto + caption` unless explicitly migrated. Do not claim production is Rich-enabled just because the dev Rich clone exists.

When migrating production:

1. First make the dev/manual Rich clone pass visual review.
2. Then sync the final prompt and deterministic sender path into production jobs.
3. Preserve production target only in the production prompt; never in dev prompt.
4. Re-check `prompt_preview`, `script`, `workdir`, and `enabled_toolsets` after update.
