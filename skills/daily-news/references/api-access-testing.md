# Telegram Bot API Access Testing

Session: 2025-05-09 / 2026-05-09
Context: aBER shared invite link `https://t.me/+TVjhzRQVdu4yYzU1` for a private channel and asked Orien to manage it. Channel was later made public as `@orien_daily`.

## What was tried and failed

```python
# None of these work for private invite links:
chat = await bot.get_chat("https://t.me/+TVjhzRQVdu4yYzU1")
# → BadRequest: Chat not found

# Also fails:
getChat?chat_id=@TVjhzRQVdu4yYzU1    # 400
getChat?chat_id=TVjhzRQVdu4yYzU1       # 400
getChat?chat_id=https://t.me/+TVjhz... # 400
```

All return `400 Bad Request: chat not found`.

## What works

- `getChat?chat_id=-1003857544986` — numeric chat_id where bot is already admin ✅
- `getChat("@orien_daily")` — public username resolves to channel ID ✅
- Returns full channel info: title, type, permissions, invite_link, photo, etc.

## Channel ID discovery workflow (2026-05-09 session)

When bot is added as admin but you don't know the channel ID:

1. `getChat` cannot resolve private invite links — confirmed with `https://t.me/+TVjhzRQVdu4yYzU1`
2. `send_message action=list` only shows channels the gateway has already processed
3. Gateway consumes all `getUpdates` (long-polling) — can't steal updates via direct API call (causes `409 Conflict`)
4. `channel_directory.json` won't update for broadcast channels (no `ChannelPostHandler`)
5. `gateway.log` shows inbound messages but `forward_origin` is not preserved
6. **Forwarded messages lose `forward_origin`** — confirmed, gateway strips it
7. **Making channel temporarily public works** — `getChat("@orien_daily")` resolves to `-1003939091309`

## Fastest path to get a channel ID

1. **Best**: Ask aBER to temporarily make the channel public, then `getChat("@username")` resolves it immediately. Switch back to private after.
2. **Alternative**: Ask aBER to forward a message to `@RawDataBot` or `@getidsbot` for the numeric ID.
3. **Alternative**: Ask aBER to check the channel URL in Telegram Web.

## Checking bot permissions in a channel

```python
import os, json, urllib.request
from dotenv import load_dotenv
load_dotenv('<HERMES_HOME>/.env')
token = os.getenv('TELEGRAM_BOT_TOKEN')

# Check bot's admin status
url = f"https://api.telegram.org/bot{token}/getChatMember"
data = json.dumps({"chat_id": -1003939091309, "user_id": 8643717502}).encode()
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
result = json.loads(resp.read().decode())
# Look for status: "administrator" and individual permission flags
```

## Gateway polling conflict

Calling `getUpdates` while the gateway is running causes:
```
WARNING: Telegram polling conflict (1/3), will retry in 10s.
Error: Conflict: terminated by other getUpdates request
```
The gateway auto-recovers in ~10 seconds. Avoid calling `getUpdates` directly.

## Checking channel directory

```bash
# Current channels known to the gateway
cat <HERMES_HOME>/channel_directory.json

# Force a directory rebuild happens automatically when gateway processes messages
# For broadcast channels, this will NOT update until ChannelPostHandler is added
```

## Bot API credentials (for this instance)

- Bot token loaded from `<HERMES_HOME>/.env` via dotenv (`TELEGRAM_BOT_TOKEN`)
- Bot username: `@aber_orien_bot` (ID: 8643717502)
- Bot name: Orien
- Bot settings: `can_join_groups=True`, `can_read_all_group_messages=False`

## Active channels

| Channel | Chat ID | Type | Role |
|---------|--------|------|------|
| Cowork Space | `-1003857544986` | Supergroup (forum) | HOME_CHANNEL |
| Orien Daily | `-1003939091309` | Channel (`@orien_daily`) | Admin (full permissions) |