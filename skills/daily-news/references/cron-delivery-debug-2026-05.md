# Cron Delivery Bug Chain — 2026-05-13

Six bugs discovered and fixed in one session when Security knowledge point failed to reach @OrienDaily channel.

## Bug #1: `deliver: origin` for cron jobs
- **Symptom**: Cron output says "send_message returned ok" but message never appears in channel
- **Root cause**: Cron jobs have no persistent chat context. `deliver: origin` has nowhere to deliver — the message either goes to the triggering DM (if any) or disappears
- **Fix**: Set `deliver` to explicit channel ID: `telegram:-1003939091309` for @OrienDaily, `telegram:-1003993864069` for @orien_dev
- **Affected jobs**: CS知识点, Security知识点, 日本語知识点 (all three knowledge crons)

## Bug #2: "Cronjob Response:" header in channel messages
- **Symptom**: Messages delivered to channel have `"Cronjob Response: Security知識點\n(job_id: ...)\n-------------"` prefix wrapping the actual content
- **Root cause**: Hermes cron delivery wraps content with job name/ID footer by default (`wrap_response: true`)
- **Fix**: Add `cron.wrap_response: false` to `<HERMES_CONFIG>`
- **⚠️ Config path pitfall**: Cron scheduler reads config via `load_config()` → `get_config_path()`, which returns `<HERMES_CONFIG>` — **NOT** `$HERMES_HOME/config.yaml` or `<HERMES_HOME>/config.yaml`. Editing the wrong file means the setting appears saved but never takes effect.

## Bug #3: Traditional Chinese in channel content
- **Symptom**: Knowledge points published with 繁体 characters (神諭, 體, 鏈, 點)
- **Root cause**: Model defaults to mixing Traditional/Simplified; no explicit language constraint in cron prompts
- **Fix**: Add to all knowledge cron prompts: "⚠️ 语言要求：只使用简体中文、日语、英语，禁止使用其他语言（尤其是繁体中文）"
- **User preference**: aBER stated only 简体中文/日语/英语 are allowed on the channel, never 繁体中文

## Bug #4: Cron script field doesn't support CLI arguments
- **Symptom**: "Script not found: <HERMES_SCRIPTS>/orien_daily_fetch.py --raw" — the `--raw` flag treated as part of the filename
- **Root cause**: Cron's `_run_job_script()` resolves the entire `script` field value as a file path; CLI args are not supported
- **Fix**: Remove `--raw` from cron script field (it's the default behavior). For scripts that need args (like `daily_song_dj.py --prod --raw`), create a `.sh` wrapper script
- **Affected jobs**: orien-daily-morning, orien-daily-evening (removed `--raw`), daily-song-dj (created `daily_song_dj_raw_prod.sh` wrapper)

## Bug #5: Telegram spoiler format in Markdown mode
- **Symptom**: `<tg-spoiler>答案</tg-spoiler>` rendered as plain text in channel messages instead of being a spoiler overlay
- **Root cause**: Hermes send_message and cron delivery use Markdown parse_mode by default. `<tg-spoiler>` is HTML syntax. Markdown mode uses `||text||` for spoilers.
- **Fix**: All knowledge cron prompts changed from `<tg-spoiler>答案</tg-spoiler>` to `||答案||`

## Bug #6: Bot token search wasted time
- **Symptom**: Spent 10+ minutes grepping various config files, environment variables, Python source code looking for Telegram bot token
- **Root cause**: Token wasn't in obvious locations; ended up reading gateway source code to find it's loaded from env var `TELEGRAM_BOT_TOKEN`
- **Location**: `<HERMES_HOME>/.env` → `TELEGRAM_BOT_TOKEN="***"`
- **Read method**: `from dotenv import load_dotenv; load_dotenv('<HERMES_HOME>/.env'); os.getenv('TELEGRAM_BOT_TOKEN')` or simple string split on the .env file

## Bug #7: run_monitor.sh missing from scripts directory
- **Symptom**: SNS monitor silently producing empty hashtag candidates for days
- **Root cause**: `run_monitor.sh` only existed in `<HOME>/konatsu-monitor/`, not in `<HERMES_SCRIPTS>/` where cron resolves script paths
- **Fix**: `cp <HOME>/konatsu-monitor/run_monitor.sh <HERMES_SCRIPTS>/run_monitor.sh`
- **Lesson**: ALL cron scripts must be in `<HERMES_SCRIPTS>/`, not just the project directory

## Bug #8: Accidentally ran monitor.py against production channel
- **Symptom**: Ran `monitor.py` directly to test, which has `channel_id = "-1003939091309"` (production) in its config
- **Root cause**: Did not change config to test channel before running
- **Fix**: Command was interrupted, no content sent. But the correct process is: always change channel_id to dev channel (`-1003993864069`) before testing, then change back

## Summary of config changes made
| What | Before | After |
|------|--------|-------|
| CS/Security/日本語 cron `deliver` | `origin` | `telegram:-1003939091309` |
| `cron.wrap_response` in `<HERMES_CONFIG>` | (absent/true) | `false` |
| orien-daily-morning cron `script` | `orien_daily_fetch.py --raw` | `orien_daily_fetch.py` |
| orien-daily-evening cron `script` | `orien_daily_fetch.py --raw` | `orien_daily_fetch.py` |
| daily-song-dj cron `script` | (none) | `daily_song_dj_raw_prod.sh` |
| Knowledge cron prompts language rule | (none) | 简体中文/日语/英语 only, 禁止繁体 |
| Knowledge cron prompts spoiler format | `<tg-spoiler>` | `\|\|text\|\|` |
| `<HERMES_SCRIPTS>/run_monitor.sh` | (missing) | copied from konatsu-monitor/ |