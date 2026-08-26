# Daily Song DJ — Detailed Operations Reference

Cron job `0c2fc4ff14c6` (daily-song-dj) that posts one song per day to @OrienDaily Telegram channel.

## Architecture

**Two-step LLM workflow:**
1. `python3 <HERMES_SCRIPTS>/daily_song_dj.py --prod --raw` → outputs JSON (song data + `_instruction` for LLM). ONLY JSON on stdout, no log lines.
2. LLM writes 1-2 sentence DJ intro in Chinese — MUST be unique and specific to the song, NOT a template phrase
3. `python3 <HERMES_SCRIPTS>/daily_song_dj.py --prod --intro "LLM intro text"` → sends single photo message

**Channel flags:**
- No flag or `--send` → dev channel `-1003993864069`
- `--prod` → production channel `-1003939091309`
- **NEVER test on production channel.** Always test on dev first.

**Cron config (current production pattern):**
- Schedule: `0 23 * * *` (JST 08:00 daily)
- Model/provider: keep as a valid pair from the live cron job (currently `gpt-5.4` / `newapi-zf`; do not rely on old `glm-5` / `custom` notes)
- Enabled toolsets: `["terminal"]` (the LLM needs terminal/Python to call Telegram Bot API and update history)
- Deliver: usually the dev/status target; the real channel post is sent by Bot API inside the LLM prompt
- Script: `daily_song_dj_raw_prod.sh`, a real wrapper under `<HERMES_SCRIPTS>/` that runs `daily_song_dj.py --prod --raw`
- Prompt must be non-empty and must tell the LLM to: parse `{{SCRIPT_OUTPUT}}`, write a song-specific Chinese intro, send `sendPhoto` to `chat_id=-1003939091309`, then append the sent track to `<HOME>/daily-song-history.json`

**Do not leave this cron as `script + empty prompt + no_agent=false`.** That state only outputs raw JSON and may show `last_status=ok` while nothing is posted to the channel.

## Format — LOCKED (do not change without explicit aBER request)

**ONE message only.** sendPhoto with HTML caption. NO second text message. aBER explicitly locked this format and said "不要让我再改了".

```
🎵 <b>Song Title</b> — Artist
专辑：Album · Duration

[LLM-written DJ intro, 1-2 sentences, casual radio-DJ style in Chinese]

🔗 <a href="spotify_track_url">Spotify</a> · #推歌 #风格Tag
```

### Format rules (non-negotiable):
- **SINGLE `sendPhoto` message** with HTML caption containing clickable `<a href>` Spotify link
- DJ intro written by LLM, NOT from template phrases. "今天的推歌来自xxx" style template intros are **BANNED**
- Intro style: natural, like a radio DJ chatting. Can mention artist style, song character, album context
- Tags from style pool (e.g. `#推歌 #后摇`)
- No like/comment/follower counts
- If photo send fails → fallback to text-only `sendMessage` (same format, still ONE message)
- **NO second message under any circumstance**

## Spotify OAuth

- Auth: PKCE flow, tokens at `<HOME>/spotify_tokens.json`
- Client ID: `431d0bb3729440598d5827b1f34f16c0`
- Redirect URI: `http://127.0.0.1:43827` (registered in Spotify Dev Dashboard)
- Token refresh: automatic, uses `client_id` only (no client_secret needed for PKCE)
- If refresh fails → script exits silently (SILENT), no error post

## Search Method: Spotify Web API (since 2026-05-10)

**Spotify Search** (OAuth Bearer token, auto-refresh):
```python
headers = {"Authorization": f"Bearer {access_token}"}
GET https://api.spotify.com/v1/search?q={query}&type=track&limit=20
```
Returns: `tracks.items[].id, name, artists[0].name, album.name, album.images[0].url, duration_ms`

- Track ID → direct Spotify link: `https://open.spotify.com/track/{id}`
- Cover art from `album.images[0].url` (640px)
- Token auto-refresh via PKCE refresh_token (client_id only, no client_secret)
- Token file: `<HOME>/spotify_tokens.json`
- **Spotify market=JP** added to search API calls for Japan-relevant results

**Deezer is NO LONGER USED** for search. Replaced entirely by Spotify API.

## Style Rotation Pool

Day-of-year rotates through (11 styles): post-rock, ambient, jazz, lo-fi, classical, indie-rock, electronic, j-pop, folk, shoegaze, city-pop.

Each style entry has both a generic `query` and an `artist_query` (Spotify search terms for preferred artists). The script searches `artist_query` first, then mixes in a few results from the generic `query` for variety. Deduplication ensures no duplicate tracks.

Preferred artists are embedded in the `artist_query` field:
- post-rock: Mogwai, Explosions in the Sky, MONO, Caspian, This Will Destroy You
- ambient: Hiroshi Yoshimura, Brian Eno, Grouper, Harold Budd
- jazz: Nujabes, Robert Glasper
- lo-fi: Nujabes, Fishmans
- classical: Ólafur Arnalds, Nils Frahm, Ludovico Einaudi, Ryuichi Sakamoto
- indie-rock: Mid-Air Thief, Cero
- electronic: Aphex Twin, Tycho, Boards of Canada, Jon Hopkins, Kiasmos
- j-pop: Ichiko Aoba, Fishmans, Cero
- folk: Ichiko Aoba, Adrianne Lenker
- shoegaze: Grouper, Slowdive, Beach House
- city-pop: Tatsuro Yamashita, Mariya Takeuchi, Taeko Onuki, Ryuichi Sakamoto

## Compilation Filtering

`_is_compilation()` filters out Spotify results that are generic compilations/playlists rather than real artist tracks. Flags results where:
- Album name contains: "playlist", "hits", "essentials", "collection", "best of", "top 50", "chill mix", "mood", "vibe", "80's music", "80s music", "ジャパン・エイティーズ"
- Artist is "Various Artists" or "Spotify"

## DJ Intro Prompt (Chinese)

The `--raw` mode `_instruction` field now instructs the LLM in Chinese:
```
用中文为这首歌写1-2句DJ推荐语。要求：先听感再关联风格，只写推荐语，不加标题/标签/引号。
歌名：{title}
艺人：{artist}
专辑：{album}
风格标签：{style}
务必围绕这首歌本身的特点写，不要只泛泛谈风格。
```

Previous English prompt ("Write a 1-2 sentence DJ intro...") caused the LLM to write generic style descriptions disconnected from the actual track. The Chinese prompt forces specificity about the actual song.

## History & Dedup

- History file: `<HOME>/daily-song-history.json`
- Tracks identified by `spotify_id` and track name (lowercase)
- Keeps last 100 entries
- Never repeat a track already in history
- Also avoid repeating the same artist from the most recent 14 history entries when other candidates exist. The old algorithm over-weighted `artist_query` preferred artists, and Spotify search results are stable, so it could cycle around Ichiko Aoba / Nujabes / Mid-Air Thief-style repeats even while track IDs differed.
- Selection order should be: filter compilations → remove played tracks/names → separate recent-artist candidates → prefer non-recent preferred artists → non-recent others → only then fall back to recent artists / already-narrow pools.
- After an LLM/Bot-API send succeeds, the prompt or script must append the selected track to the history file. If history stops advancing, the cron may still report `ok` but future dedup is broken.

## Key Files

- Script: `<HERMES_SCRIPTS>/daily_song_dj.py` (canonical)
- Backup: `<HOME>/daily_song_dj.py` (sync copy)
- History: `<HOME>/daily-song-history.json`
- Spotify tokens: `<HOME>/spotify_tokens.json`
- Bot token: `<HERMES_HOME>/.env` → `TELEGRAM_BOT_TOKEN=`

## Spotify OAuth Authorization (completed 2026-05-10)

- Client ID: `431d0bb3729440598d5827b1f34f16c0`
- Client Secret: `74a2c1f49ae14a1c961d35c03f7e77f9`
- **Redirect URI: `http://127.0.0.1:43827`** (no path! Spotify dashboard has bare address)
- Auth method: PKCE (Authorization Code + S256 code_challenge)
- Token file: `<HOME>/spotify_tokens.json` (access_token + refresh_token)
- Refresh formula: client_id only (no client_secret), POST `accounts.spotify.com/api/token` with `grant_type=refresh_token`
- **Pitfall**: Spotify redirect_uri must match dashboard EXACTLY (including trailing slash). Adding `/spotify/callback` causes `redirect_uri: Not matching configuration`

## Pitfalls

- **`last_status=ok` does not mean a song was posted.** If the wrapper runs `--raw` and the cron prompt is empty, the script only emits JSON. Check `daily-song-history.json` advancing and the channel message itself.
- **Never send two messages.** Photo caption + separate text link was the old format. aBER explicitly locked single-message format.
- **Never use template DJ intros.** "今天的推歌来自xxx" style phrases are banned. LLM must write unique intros.
- **Compilation tracks ruin the experience.** Without `_is_compilation()`, Spotify search for "city pop japanese 80s" returns fake compilations like "Japanese City Pop - Japan 80's Music" by an artist literally named "Japanese City Pop". Always filter these out.
- **Search generic genre terms return poor results.** "post-rock instrumental" returns random Pashto folk music. The `artist_query` field ensures preferred artists are searched first.
- **Spotify market=JP** required in search API calls. Without it, results default to US market and may not surface Japan-popular tracks.
- `--raw` mode outputs ONLY JSON to stdout (no log lines mixed in). Cron LLM parses this to write intro.
- `--intro` parameter must be properly shell-escaped (quotes, special chars).
- Spotify token refresh uses PKCE (client_id only), NOT client_credentials flow.
- Cron scripts must be real files in `<HERMES_SCRIPTS>/`, NOT symlinks (security policy).
- Model+provider must both be set: `glm-5` / `custom`.
- **NEVER test on production channel.** Use `--prod` only for actual scheduled runs.