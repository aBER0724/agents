# Telegram Channel Operations — Detailed Reference

Telegram channel and group management for the Orien bot (`@aber_orien_bot`): adding the bot, verifying access, sending messages/media, rate limiting, and configuration.

## Bot Identity

- Bot username: `@aber_orien_bot`
- Bot ID: `8643717502`
- Bot name: Orien
- Token loaded from `<HERMES_HOME>/.env` via dotenv

## Current Channels

| Channel | Chat ID | Type | Notes |
|---------|--------|------|-------|
| Cowork Space | `-1003857544986` | Supergroup (forum) | HOME_CHANNEL |
| Orien Daily | `-1003939091309` | Channel (public) | `@orien_daily`, full admin, daily posts |

## Adding Bot to a New Private Channel

**Critical: the bot CANNOT self-join via invite link.** Telegram Bot API's `getChat` does NOT resolve invite links (`https://t.me/+hash`).

### Required steps (manual, by aBER)
1. aBER opens the private channel in Telegram
2. Channel settings → Administrators → Add Admin
3. Search `@aber_orien_bot`, select it
4. Grant: post messages, edit messages, delete messages, pin messages
5. Confirm and tell Orien the channel is ready

### Discovering Channel ID (after aBER adds bot)

**Method 2 (RELIABLE): Ask aBER directly.** In Telegram desktop, forward a message from the channel to `@RawDataBot` or `@getidsbot` — these bots see the `forward_origin` and report the channel ID.

**Method 4 (WORKS for public channels): Use `getChat` with `@username`.** If the channel has a public username, `getChat("@username")` resolves immediately. Once you have the numeric ID, aBER can switch the channel back to private — the bot retains access via the numeric ID.

⚠️ **Method 1 DOES NOT WORK**: Forwarding a channel message to the bot DM — Hermes gateway strips `forward_origin`. ⚠️ **Method 3 DOES NOT WORK for broadcast channels**: Sending a message IN the channel — Hermes only registers `MessageHandler`, not `ChannelPostHandler`.

## ⚠️ CRITICAL: Cron Job Delivery Configuration

### Rule 1: Never `cronjob run` on production channel jobs
Never use `cronjob run` on jobs that deliver to production channels (like @OrienDaily). There is no "dry run" mode — running sends real content. Always test on dev channel (`@orien_dev`, ID `-1003993864069`).

### Rule 2: Use `deliver: origin` for channel-posting cron jobs
Cron jobs that post content to a Telegram channel MUST use `deliver: origin` (sends to user's DM), NOT `deliver: telegram:-100XXXXX`. When `deliver` is set to a channel, ALL output — including error messages and timeout notices — gets posted directly to the channel as-is.

**Correct pattern**: Set `deliver: origin`, then instruct the LLM to use `send_message` to the target channel.

### Rule 3: Prevent session_search timeouts in LLM cron prompts
Add this explicit instruction to ALL LLM cron prompts:
```
## 重要
- 直接生成内容，不要调用 session_search 或任何记忆检索工具
- 不要搜索历史记录
- 超时限制严格，不要做多余操作
```

## Pitfalls

- **Invite links don't work with Bot API.** Private invite links are for human users, not bots.
- **Forwarded messages lose `forward_origin`.** Hermes gateway does NOT extract this field.
- **Channel posts silently dropped by gateway.** Hermes registers `MessageHandler` only, NOT `ChannelPostHandler`. To make bot respond in channels, add `ChannelPostHandler` to `<HERMES_INSTALL>/gateway/platforms/telegram.py`.
- **⚠️ NEVER delete production channel messages without aBER's approval.** Bulk-deleting a message ID range wipes everything in that range, including posts from other cron jobs.
- **Hermes venv missing user packages**: Cron-called Python scripts must add `sys.path.insert(0, os.path.expanduser("~/.local/lib/python3.13/site-packages"))` before importing third-party packages.
- **Don't call `getUpdates` when gateway is running.** Causes polling conflict (`409 Conflict`).
- **Chat IDs for channels/supergroups** are negative with `-100` prefix.
- **Bot token in `.env` is redacted by terminal tool.** Use Python `open()` from `execute_code` to read the real value.

## Sending Messages to Channels

```python
import json, urllib.request, os
from dotenv import load_dotenv
load_dotenv('<HERMES_HOME>/.env')
token = os.getenv('TELEGRAM_BOT_TOKEN').strip('"').strip("'")
url = f"https://api.telegram.org/bot{token}/sendMessage"
data = json.dumps({"chat_id": -1003939091309, "text": "Hello", "parse_mode": "HTML"}).encode()
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
print(json.loads(resp.read().decode()))
```

## Sending Photos to Channels

```python
# sendPhoto with HTML caption
import urllib.request, json
from io import BytesIO

token = os.getenv('TELEGRAM_BOT_TOKEN').strip('"').strip("'")
chat_id = "-1003939091309"

boundary = "----PythonBoundary7MA4YWxk"
body = BytesIO()

def add_field(name, value):
    body.write(f"--{boundary}\r\n".encode())
    body.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
    body.write(value.encode("utf-8") + b"\r\n")

def add_file(name, filename, data, content_type):
    body.write(f"--{boundary}\r\n".encode())
    body.write(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode())
    body.write(f"Content-Type: {content_type}\r\n\r\n".encode())
    body.write(data + b"\r\n")

add_field("chat_id", chat_id)
add_field("caption", "Caption text (≤1024 chars)")
add_field("parse_mode", "HTML")

with open("/path/to/image.png", "rb") as f:
    add_file("photo", "card.png", f.read(), "image/png")

body.write(f"--{boundary}--\r\n".encode())

url = f"https://api.telegram.org/bot{token}/sendPhoto"
req = urllib.request.Request(url, data=body.getvalue(),
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
print("OK" if result.get("ok") else f"ERROR: {result}")
```

**Common Bot API endpoints:**
```python
# Send message
POST /bot{token}/sendMessage  { chat_id, text, parse_mode=HTML, disable_web_page_preview=true }

# Send photo+caption
POST /bot{token}/sendPhoto    { chat_id, photo=<URL>, caption=<HTML>, parse_mode=HTML }

# Edit message
POST /bot{token}/editMessageText { chat_id, message_id, text, parse_mode=HTML }

# Delete message
GET  /bot{token}/deleteMessage?chat_id=...&message_id=...

# Get channel/group info
GET  /bot{token}/getChat?chat_id=...
```

Note: Bot API cannot **read** channel history messages (no `getChatHistory` method).

## Sending Media Albums (sendMediaGroup)

For sending multiple photos as a group/album (Telegram album view, max 10 items):

```python
import json, requests

def send_photo_album(token, chat_id, file_paths, caption=""):
    url = f"https://api.telegram.org/bot{token}/sendMediaGroup"
    media = []
    files = {}
    for i, fp in enumerate(file_paths[:10]):
        tag = f"photo_{i}"
        entry = {"type": "photo", "media": f"attach://{tag}"}
        if i == 0 and caption:
            entry["caption"] = caption
        media.append(entry)
        files[tag] = (f"img{i}{fp.suffix}", open(fp, "rb"), "image/jpeg")
    
    resp = requests.post(url,
        data={"chat_id": str(chat_id), "media": json.dumps(media)},
        files=files, timeout=120)
    for f in files.values():
        f[1].close()
    return resp.json()
```

- Max 10 items per album
- Only the first item can have a caption
- Include `parse_mode: "HTML"` on the caption entry for clickable `<a>` links
- Mixed photo+video albums are unreliable — send mixed media individually with 2-3s delays

## Rate Limiting

Telegram Bot API: ~30 messages/second to a group, lower for channels.

- **Add `time.sleep(2-3)` between individual sends** to avoid 429 errors
- **On 429 "Too Many Requests: retry after N"**, parse N and sleep that many seconds
- **Never bulk-send historical content** — only send new/incremental items. Pre-seed `sent_ids.json` with all existing content IDs

```python
import re, time, requests

def send_with_retry(token, method, data, files=None, max_retries=3):
    url = f"https://api.telegram.org/bot{token}/{method}"
    for attempt in range(max_retries):
        resp = requests.post(url, data=data, files=files, timeout=120)
        r = resp.json()
        if r.get("ok"):
            return r
        if "Too Many Requests" in r.get("description", ""):
            wait = 30
            match = re.findall(r'retry after (\d+)', r.get("description", ""))
            if match:
                wait = int(match[0])
            time.sleep(wait)
            continue
        return r
    return r
```

## Video Transcoding for Telegram

Instagram CDN serves VP9-encoded video. Telegram accepts VP9 files but **they won't play properly** — video gets stuck on first frame. Must transcode to H.264+AAC:

```bash
ffmpeg -i input_vp9.mp4 -c:v libx264 -preset fast -crf 23 -c:a aac -movflags +faststart output_h264.mp4
```

- yt-dlp downloads Instagram reels in H.264 natively (no transcoding needed)
- gallery-dl downloads in VP9 (always needs transcoding)
- Preserve original aspect ratio — never pad to 16:9
- `transcode_if_needed()` in monitor.py caps long side at 1920, scales proportionally

## Social Media Cookie Extraction

Store cookies at: `<HOME>/gallery-dl/cookies.txt` (Netscape format)

**Critical: Twitter/X cookies MUST use `.x.com` domain, NOT `.twitter.com`:**
```
.x.com	TRUE	/	TRUE	0	auth_token	abc123
.x.com	TRUE	/	TRUE	0	ct0	xyz789...
.x.com	TRUE	/	FALSE	0	twid	u%3D150...
```

Key Instagram cookies: `sessionid`, `ds_user_id`, `csrftoken`, `ig_did`, `mid`, `datr`
Key Twitter cookies: `auth_token`, `ct0`, `twid`

## Orien Daily Channel — Content Schedule

| Slot | JST Time | Cron (UTC) | Job ID | Content |
|------|----------|------------|--------|---------|
| Early news | 07:00 | `0 22 * * *` | `89448861115d` | 朝刊 (8 news items + header card) |
| Morning song | 08:00 | `0 23 * * *` | `0c2fc4ff14c6` | 1 song with DJ commentary |
| Evening news | 20:00 | `0 11 * * *` | `7c8f832fc939` | 晚刊 (8 news items + header card) |
| SNS monitor | every 6h | `every 360m` | `c74c27b4f2bf` | New posts from monitored accounts |
| CS knowledge | 12:00 | `0 3 * * *` | `6a436d968b3c` | CS knowledge point |
| Security knowledge | 14:00 | `0 5 * * *` | `623d0b760cfb` | Security knowledge point |
| Japanese language | 16:00 | `0 7 * * *` | `9da28bfde085` | Japanese language knowledge point |

All posts go to `-1003939091309` (@OrienDaily).