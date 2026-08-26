# Daily Digest Format (aBER confirmed 2026-05-10)

## Format: Single Message, Newlearner-Style

aBER referenced @NewlearnerChannel's style. The daily digest is **one message** containing all stories, not three separate parts.

### Single Message Format

```html
#News

🌃 Orien Daily 晩刊【5.10】

1️⃣ <a href="https://...">ChatGPT 5.5 Pro 深度体验</a> — 数学家发现推理力显著提升，但仍会自信地给出有缺陷的证明

2️⃣ <a href="https://...">Bun Rust 重写达到 99.8% 测试兼容</a> — JS 运行时性能竞赛进入新阶段

...

频道：@OrienDaily
```

### Hard Rules

1. **One single message** for all stories — do NOT split into multiple messages
2. Starts with `#News` tag + `🌃 Orien Daily 晩刊【M.D】` (date format: month.day)
3. Each story = one line: number emoji + **clickable title** (using `<a href>`) + `—` + one-line summary
4. **Fixed 8 stories per edition** — not 5-8, exactly 8
5. **NO "精选N条", "往下看", "往下翻"** — aBER explicitly removed these
6. Title is the clickable link, not a separate 🔗 URL — `<a href="URL">Chinese title</a>`
7. Ends with `频道：@OrienDaily`
8. **Natural writing style** — not bullet-pointy or structured-outline-y. aBER said: "全都是结构化的文章并没有像自然语言一样有上下的承接"

### Telegram-Specific Format Rules (aBER confirmed 2026-05-10)

- **Tags go at END of message, not before the title** — aBER explicitly requested this for news, CS, Security, and 日本語 posts
- **Use `<tg-spoiler>text</tg-spoiler>` for hidden answers** — this is Telegram's native spoiler tag (tap to reveal). Do NOT use `||text||` (Markdown-style, doesn't work in HTML parse_mode)
- **No ASCII art/character diagrams** — they break in Telegram's formatting
- **Images only when helpful** — architecture/flow/structure diagrams only, pure concept posts don't need images