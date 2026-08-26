# Telegram Rich Messages for Orien Daily

Session finding: Telegram Bot API 10.1 `sendRichMessage` works for Orien Daily previews and removes the old `sendPhoto.caption` 1024-character bottleneck.

## What was verified

- `sendRichMessage` to dev channel `-1003993864069` succeeded.
- Rich Markdown image syntax `![](https://...)` rendered as a Telegram `photo` block.
- Markdown heading rendered as `heading` block.
- Numbered Markdown lines rendered as a list block.
- Bot API / Hermes rich message limit is 32768 UTF-8 characters, not 1024 caption characters.

## Recommended early/late news migration

Old flow:

```text
local card PNG + sendPhoto + HTML caption containing 8 items
```

New flow:

```text
publicly reachable card image URL + sendRichMessage + markdown body containing full digest
```

Rich Markdown sketch:

```markdown
![](https://.../orien_daily_card.png)

#News 🌅 **Orien Daily 朝刊【M.D】**

1. [中文标题](https://source.example) — 中文概要
2. [中文标题](https://source.example) — 中文概要
...
8. [中文标题](https://source.example) — 中文概要

频道：@OrienDaily
```

## Hard pitfall: local image paths do not work

`sendRichMessage` Markdown image blocks need an accessible URL. A local path like `<HOME>/orien_daily_card.png` is not enough.

Do not claim the migration is complete until the header-card hosting path is solved. Options:

1. Upload the generated card to a public/static URL and reference that URL in `![](URL)`.
2. Investigate whether Rich Message media blocks can use Telegram `file_id` from a prior upload. Do not assume this works; test first.
3. If no stable media URL is available, keep `sendPhoto` for production and only use Rich Message for text-only/dev experiments.

## Preview discipline

When aBER asks for preview, send the exact production-shaped content to dev. Do not send explanatory/test prose into the dev channel. The dev-channel message itself should look like what would go to @OrienDaily.

Bad preview:

```text
This is a Rich Message test...
```

Good preview:

```text
![](header-card-url)

#News 🌅 **Orien Daily 朝刊【M.D】**

1. ...
```

Still mention implementation caveats only in the chat reply to aBER, not in the channel preview.
