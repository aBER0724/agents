# OrienDaily Rich Message + CloudFlare-ImgBed notes

Session-derived details for OrienDaily Rich Message previews.

## CloudFlare-ImgBed upload API

Use the user's CloudFlare-ImgBed deployment when a Telegram Rich Message needs a local image, because Rich Markdown media blocks require HTTP/HTTPS URLs and cannot consume local file paths.

Base URL:

```text
https://imgbed.aberrrrrrr.space
```

Do not store or print the auth code. Use `[REDACTED]` in docs and load the real value from a local secret/env file.

Ordinary upload endpoint:

```text
POST /upload
Content-Type: multipart/form-data
Authentication: authCode query parameter OR Authorization Bearer token with upload permission
```

Recommended query parameters for OrienDaily header cards:

```text
authCode=[REDACTED]
uploadChannel=telegram
returnFormat=full
uploadFolder=orien-daily
```

FormData:

```text
file=@<HOME>/orien_daily_card.png
```

Successful response shape:

```json
[
  {
    "src": "/file/abc123_image.jpg",
    "publicUrl": "https://img.example.com/abc123_image.jpg"
  }
]
```

Selection rule:

```python
image_url = result[0].get("publicUrl") or result[0]["src"]
if not image_url.startswith("http"):
    image_url = "https://imgbed.aberrrrrrr.space" + image_url
```

Then use it as the first Rich Message block:

```markdown
![](IMAGE_URL)
```

## Verified helper scripts

Two helper scripts were created during the Rich Message workflow:

```bash
<HERMES_SCRIPTS>/telegram_send_rich.py
<HERMES_SCRIPTS>/imgbed_upload.py
```

Use them instead of asking the model to hand-write HTTP requests inside a cron prompt:

```bash
IMAGE_URL=$(python3 <HERMES_SCRIPTS>/imgbed_upload.py <HOME>/orien_daily_card.png --folder orien-daily)
python3 <HERMES_SCRIPTS>/telegram_send_rich.py --dev-only --chat-id -1003993864069 /tmp/orien_daily_rich.md
```

`telegram_send_rich.py` reads active `TELEGRAM_BOT_TOKEN` from `<HERMES_HOME>/.env` and can refuse production targets via `--dev-only`.

`imgbed_upload.py` reads `IMGBED_AUTH_CODE` from `<HERMES_HOME>/.env`; do not print this value in final replies. The user's current upload auth code worked as `authCode` after replacing an earlier wrong value; keep it in `<HERMES_HOME>/.env`, not in skill text.

For Cloudflare 1010 bot-blocking on ImgBed uploads, the durable fix is: use the helper script or send a browser-like `User-Agent`. Do not record the failure as “ImgBed does not work”; the API works with the right auth code and UA.

## Header card generation must be deterministic

Do not let the model freely create or overwrite `<HOME>/orien_daily_card.png`; that caused a header card that did not match the prior Orien Daily design. Generate cards through the fixed script before uploading:

```bash
python3 <HERMES_SCRIPTS>/orien_daily_card.py <HOME>/orien_daily_card.png 早 "AI • 编程 • 日本"
python3 <HERMES_SCRIPTS>/imgbed_upload.py <HOME>/orien_daily_card.png --folder orien-daily
```

Use actual selected-news keywords in the third argument, joined with ` • `. For previews, a neutral fallback such as `AI • 编程 • 日本` is acceptable only when testing the card renderer itself.

## Current preferred Rich Message news style

For OrienDaily Rich news previews, user settled on whole-line Rich superscript formatting, not Unicode superscript characters and not headings:

```markdown
#News 🌅 早报 M.D

<sup>1. [短中文标题](URL) — 关键词摘要</sup>

<sup>2. [短中文标题](URL) — 关键词摘要</sup>
```

Rules:

- Use normal numeric labels `1.` ... `8.`, not emoji labels `1️⃣`.
- Wrap the whole news line in `<sup>...</sup>`.
- Keep at least one blank line between the 8th item and `频道：@OrienDaily`; they must not stick together.
- Avoid `#` heading blocks for each item; they create unwanted block spacing/large text.
- Keep short rewritten Chinese titles and keyword-style summaries.
- If abbreviations like MCP/API/LLM/GPU cause awkward line breaks, replace summary words with Chinese equivalents such as 协议、接口、模型、算力.
