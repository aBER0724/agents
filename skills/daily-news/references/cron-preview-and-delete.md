# Orien Daily cron preview and deletion notes

## 1. Outer deliver is not the real post target

For `orien-daily-morning` and `orien-daily-evening`, changing cron `deliver` only changes where cron callback / status messages go.

The real news post may still be sent by Python inside the prompt via Telegram Bot API using a hard-coded production chat id such as:

```python
chat_id = "-1003939091309"
```

So a preview can still hit production even when cron `deliver` points at the dev channel.

## 2. Prompt wipe failure mode

A `cronjob update` that sends `prompt: ""` can silently wipe the actual Orien Daily editor prompt.

Symptoms:
- job still runs with `last_status = ok`
- output format is wrong
- no header card behavior
- no fixed 8-story editorial formatting
- no `sendPhoto` logic

Recovery:
- restore the prompt from a known-good backup (`<HERMES_HOME>/cron/jobs.json.bak-*` or an earlier session dump)
- verify `prompt_preview` is non-empty
- verify the restored prompt still mentions card generation and Telegram `sendPhoto`

## 3. Safe preview checklist

Before previewing early/late digest jobs:

1. verify outer `deliver`
2. verify prompt-internal `chat_id`
3. verify the prompt still contains `sendPhoto` and card-generation steps
4. only then run the cron job

If step 2 is skipped, production can still be polluted.

## 4. Exact deletion lookup for wrong posts

When the user explicitly authorizes deleting a wrong Orien Daily post, do not guess the Telegram `message_id`.

Use the public channel page:
- `https://t.me/s/OrienDaily`
- find the exact post text
- inspect the container with `data-post="OrienDaily/<message_id>"`

Example pattern:

```html
<div class="tgme_widget_message ..." data-post="OrienDaily/1639">
```

That gives the real Telegram `message_id = 1639`.

Then delete only that one:

```json
{"chat_id": -1003939091309, "message_id": 1639}
```

## 5. Concrete incident captured

A preview run published:
- `#News`
- `🌃 Orien Daily 晚刊【6.25】`
- at `04:34`

even though the user only wanted a preview.

The exact production post was found on the public page with:
- `data-post="OrienDaily/1639"`

Deletion succeeded with Telegram returning:

```json
{"ok": true, "result": true}
```

This is the correct pattern for future cleanup of a single mistaken digest post while preserving other same-day posts.