# Orien Daily Message Format Examples

## What works (aBER approved)

### Deep-dive single item (for hottest story)

```
#AI #GPT #数学

🧠 菲尔兹奖得主实测 ChatGPT 5.5 Pro：数学推理到底行不行？

<a href="https://gowers.wordpress.com/2026/05/08/a-recent-experience-with-chatgpt-5-5-pro/">原文链接</a>

Timothy Gowers — 菲尔兹奖得主、剑桥数学家 — 用 GPT-5.5 Pro 做了一轮系统性的数学推理测试。HN 471🔺329💬。

⚙️ 测试内容
• 让 GPT-5.5 Pro 解答需要多步严格推理的数学问题
• 对比 4o 和旧版本的表现

📊 结论
• 严格逻辑链仍然不可靠
• 启发思路有真实价值
• 比 4o 明显进步

💬 社区讨论焦点
> 关键不是它能不能证明定理，而是它能不能帮数学家更快地找到值得尝试的方向

📡 Orien Daily · HN/TC/Ars/Yahoo/NHK
```

### Shorter item (for regular stories)

```
🤖💻 AI × 编程

<a href="https://moq.dev/blog/webrtc-is-the-problem/">OpenAI's WebRTC problem</a>

OpenAI 实时语音 API 依赖 WebRTC，在服务端产生架构瓶颈。文章提出用 Media over QUIC 替代。🔺398 💬110

📡 Orien Daily · HN/TC/Ars/Yahoo/NHK
```

### Item with cover image (sendPhoto)

When a news article has an og:image or prominent photo, send it via `sendPhoto` instead of `sendMessage`. Use the photo as the media and put the text summary in the `caption` field (supports HTML parse_mode, max 1024 chars).

```bash
curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendPhoto" \
  -F "chat_id=-1003939091309" \
  -F "photo=@/tmp/article_photo.jpg" \
  -F "caption=🤖 Nvidia has already committed \$40B to equity AI deals this year

Nvidia 的 AI 投资版图：今年股权投资已达 400 亿美元，覆盖从芯片到应用的全链条。

<a href=\"https://...\">原文链接</a>

📡 Orien Daily · TechCrunch" \
  -F "parse_mode=HTML"
```

Image sourcing priority:
1. Article og:image (best quality, directly related)
2. Wikimedia Commons (for public figures — always credit source)
3. Skip image if none available — plain text is fine

Note: resize images to max 1280px width for Telegram. Use Pillow (`python3 -m pip install Pillow --break-system-packages`) and save as JPEG quality 85.

### Non-AI/编程/日本 item (其他 tag)

aBER explicitly wants significant events from ALL domains surfaced, not just the three priority topics. Use appropriate section headers:

```
🌍 地缘

<a href="https://...">Pentagon UFO file trove includes sightings near Japan</a>

五角大楼 UFO 档案公开，其中包含日本周边的目击记录。Japan Times 独家。

📡 Orien Daily · JapanTimes
```

Other emoji headers for non-core topics:
- 🌍 地缘 (geopolitics)
- 💰 金融 (finance/markets)
- 🔬 科学 (science, outside AI)
- 🏥 健康 (health emergencies)

## What does NOT work (aBER rejected)

### ❌ All items in one long message
```
📰 **Orien Daily** — 5/10 00:15

🤖 **AI**
• Title 1 🔺462
• Title 2 🔺214
...
(50 lines of text in one message)
```
Problem: Too long, hard to read on mobile, no depth per item.

### ❌ Bare URLs on separate lines
```
• ChatGPT 5.5 Pro 深度体验
  🔗 https://gowers.wordpress.com/2026/05/08/...
  🔗 https://www.anthropic.com/research/...
```
Problem: Ugly, wastes space, link text not clickable in a readable way.

### ❌ Title-only without summary
```
🤖 AI
• A recent experience with ChatGPT 5.5 Pro 🔺471
• Teaching Claude Why 🔺214
```
Problem: User has to click every link to understand what it's about. Need context.