# Discovering a Private Channel's Numeric ID

## Problem

When aBER adds the bot as admin to a private channel (invite link like `https://t.me/+TVjhzRQVdu4yYzU1`), the bot cannot discover the channel's numeric chat_id through the Bot API. `getChat` with the invite link returns `400 Bad Request: Chat not found`.

## What Doesn't Work

1. **`getChat` with invite link URL** — Bot API doesn't resolve invite links. Only numeric `chat_id`, `@username` (public), or known `chat_id` works.
2. **`getChat` with invite link hash** — Same result: `Chat not found`.
3. **Scanning nearby IDs** — Tried IDs adjacent to known supergroup `-1003857544986`; no matches. Channel IDs are not sequential with supergroup IDs.
4. **Checking `gateway.log` for a channel_post** — Hermes gateway only registers `MessageHandler` (lines 964–981 in `telegram.py`), NOT `ChannelPostHandler`. So when aBER sends a message in a broadcast channel, the update is received by long-polling but silently dropped — no log entry, no `channel_directory.json` update.
5. **Calling `getUpdates` directly** — Results in `409 Conflict: terminated by other getUpdates request` which disrupts the gateway's long-polling (auto-recovers in ~10s).
6. **Forwarding a message from the channel to the bot DM** — ⚠️ **DOES NOT WORK.** The Hermes gateway strips `forward_origin` from forwarded messages. When aBER forwards a channel message to the bot DM, the gateway processes it as a regular DM from aBER: `msg='<content>'` with no channel reference. The `forward_origin` field (which contains the channel chat ID) is NOT extracted or logged. Tested and confirmed during 2026-05-09 session.
7. **`send_message action=list`** — Only shows channels the gateway has already processed messages from. New channels won't appear until a message is received via a registered handler.

## What Works

1. **Method 1: Temporarily make the channel public, then `getChat(@username)`.** If aBER can switch the channel to public (even temporarily), use `getChat("@orien_daily")` — it resolves immediately. Once you have the numeric ID, aBER can switch back to private; the bot retains access via the ID. **This is the fastest method when feasible.** Confirmed working with Orien Daily channel (was private, made public, resolved as `-1003939091309`).

2. **Method 2: Have aBER check the channel ID via `@RawDataBot` or `@getidsbot`.** Forward a message from the private channel to `@RawDataBot` in a separate conversation. These bots receive the full `forward_origin` and will report the channel's numeric ID (`-100XXXXXXXXXX`). Then aBER tells Orien the ID.

3. **Method 3: Telegram Web URL.** aBER opens the channel in Telegram Web (z-axis); the URL contains the channel ID.

4. **Once you have the chat_id**, verify with Bot API `getChat` and register in Hermes config.

## Verified Channel IDs

| Channel | Chat ID | Type | How discovered |
|---------|--------|------|----------------|
| Cowork Space (forum) | `-1003857544986` | Supergroup | Gateway auto-detected |
| Orien Daily | `-1003939091309` | Channel (public @orien_daily) | Temporarily made public, `getChat("@orien_daily")` |

## Sending messages to channels not in gateway directory

When `channel_directory.json` doesn't list a channel (because `ChannelPostHandler` isn't registered), you can still send messages directly via the Bot API:

```python
import os, json, urllib.request
from dotenv import load_dotenv
load_dotenv('<HERMES_HOME>/.env')
token = os.getenv('TELEGRAM_BOT_TOKEN')

url = f"https://api.telegram.org/bot{token}/sendMessage"
data = json.dumps({"chat_id": -1003939091309, "text": "Hello"}).encode()
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
print(json.loads(resp.read().decode()))
```

## Key Code Locations

- Handler registration: `<HERMES_INSTALL>/gateway/platforms/telegram.py` lines 964–981 — only `MessageHandler` registrations, no `ChannelPostHandler`.
- Channel directory: `<HERMES_HOME>/channel_directory.json` — only updated when gateway processes a message from a new chat.
- Pairing store: `<HERMES_HOME>/platforms/pairing/telegram-approved.json` — root:root 600 permissions, not readable by hermes user.
- Gateway state: `<HERMES_HOME>/gateway_state.json`