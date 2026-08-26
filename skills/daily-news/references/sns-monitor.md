# SNS Monitor — Detailed Operations Reference

Monitor social media accounts for new posts and deliver them (photos, videos, albums) to a Telegram channel. Incremental — only sends posts not previously seen.

**Cron job**: `c74c27b4f2bf` (name: `sns-monitor`, 3× per day: JST 08:00, 12:00, 20:00 / UTC 23:00, 03:00, 11:00)
**Cron deliver**: `telegram:5143065116` (aBER DM — script sends content directly to channel, LLM only reports status)
**Channel**: @OrienDaily (`-1003939091309`)
**Script**: `<HOME>/konatsu-monitor/monitor.py` (synced to `<HERMES_SCRIPTS>/monitor.py`)
**Config**: `<HOME>/konatsu-monitor/config.yaml`
**State file**: `<HOME>/konatsu-monitor/sent_ids.json`
**Image hash file**: `<HOME>/konatsu-monitor/image_hashes.json`

## Monitored Accounts

### 加藤小夏
- Twitter: @cncnpi (primary)
- Instagram: @cnp.572 (disabled — automation warning risk)
- Hashtag: #加藤小夏 (threshold filtering, direct send)

### 黄礼志 (YEJI, ITZY)
- Twitter: @yjbubble (primary)
- Fan accounts: @yejigallery (X fan photographer account)
- Hashtag: #YEJI (threshold filtering, direct send)
- Instagram: not configured (disabled globally due to automation risk)

### 剣道 (hashtag-only, news filter)
- Twitter: null (no primary account)
- Hashtags: #剣道
- `hashtag_keywords`: 大会/試合/優勝/準優勝/日本代表/全日本/段位/審査/昇段/王座/選手権/インターハイ/国体/ニュース/結果/入賞/金メダル/銀メダル/銅メダル/世界選手権/世界大会/明治神宮/天皇杯/皇后杯/模合/合宿/覇者 (28 keywords)
- `hashtag_min_likes: 5`, `hashtag_min_retweets: 10`
- Only news-related posts pass the keyword filter — personal practice/感慨 posts are skipped

### MLB日本選手 (hashtag-only, news filter)
- Twitter: null (no primary account)
- Hashtags: #大谷翔平, #山本由伸, #ダルビッシュ有, #村上宗隆, #イチロー
- `hashtag_keywords`: 大谷/Ohtani/Shohei/山本由伸/Yamamoto/ダルビッシュ/Darvish/村上/Murakami/イチロー/Ichiro/千賀/Senga/鈴木誠也/Seiya/吉田正尚/Yoshida/近藤/Kondo/ホームラン/HR/勝利/完投/ノーヒット/サイヨング/MVP/オールスター/ポストシーズン/ワールドシリーズ/ディビジョンシリーズ/ワイルドカード/トレード/登板/先発/リリーフ/安打/盗塁/投手/3割/打者
- `hashtag_min_likes: 100`, `hashtag_min_retweets: 30` (high threshold for MLB)
- Can use multiple hashtags (list) in config

### サカナクション (hashtag + official account)
- Twitter: @sakanaction (primary — official band account, also monitors timeline)
- Hashtag: #サカナクション
- `hashtag_keywords`: サカナクション/sakanaction/山口一郎/新曲/アルバム/ツアー/ライブ/フェス/MV/配信/シングル
- `hashtag_min_likes: 30`, `hashtag_min_retweets: 10`
- Music news filter — skips low-engagement fan posts, surfaces releases/tour/live content
- Added 2026-06-05

## Architecture

```
                        ┌──────────────┐
                        │  config.yaml  │
                        └──────┬───────┘
                               ↓
┌──────────────────────────────────────────────────┐
│                    monitor.py                     │
│                                                   │
│  Twitter/X:  gallery-dl (download + caption)      │
│  Instagram:   gallery-dl --range 1-3 (discover)  │
│               cobalt API (media download, no      │
│               cookies needed for download)         │
│               gallery-dl --dump-json (caption)    │
│  Hashtag:    gallery-dl + threshold filter        │
│              + keyword filter (config)             │
│              → DIRECT SEND with media (since 05-16)│
│  Fan:        gallery-dl → direct send              │
│                                                   │
│  ALL sources: send_single/send_album to channel   │
│  Non-zh/en/ja text: auto-translate to Chinese     │
│  ALL images: perceptual hash dedup across posts    │
│  ALL captions: _escape_caption (HTML escape)       │
│                               ↓                   │
              sent_ids.json (dedup state)           │
              image_hashes.json (perceptual hash)     │
                               ↓                   │
           Telegram Bot API (channel delivery)       │
```

Key design: Instagram media downloads go through **cobalt** (self-hosted, no account cookies for download), so your Instagram account is never at risk of automation warnings.

## Hashtag Keyword Filter (2026-05-21)

Accounts with `hashtag_keywords` in config only send posts whose text or author matches at least one keyword. Accounts without `hashtag_keywords` (加藤小夏, 黄礼志) send all engagement-threshold-passing posts.

The filter checks `f"{post_text} {author}"` against the keyword list. If `hashtag_keywords` is configured and no keyword matches, the post is skipped with status `no_keyword_match` in `sent_ids.json`.

This is essential for news-focused accounts (剣道, MLB日本選手) where the hashtag feed contains mostly personal posts but only tournament/news content is desired.

## gallery-dl Hashtag Search Tuning

- **`--range 1-20`**: Reduced from `1-50` to prevent timeouts on popular hashtags. Hot tags like `#Ohtani` can have thousands of posts; searching 50 causes 5+ minute timeouts.
- **Multiple hashtags as list**: `hashtag` field can be a string or list. For MLB, use `hashtag: [大谷翔平, 山本由伸, ダルビッシュ有, 村上宗隆, イチロー]` for specific person tags instead of generic `#MLB日本人` which times out.
- **Hot tag workaround**: Prefer specific Japanese-name hashtags (`#大谷翔平`) over generic English ones (`#Ohtani`) — same content, faster search, fewer low-quality results.

## Image Deduplication (perceptual hash — 2026-05-18)

Different posts (especially fan accounts and hashtag searches) may share the same or near-identical images of the same idol. To avoid flooding the channel with duplicates, all 4 source monitors deduplicate images before sending.

**How it works**:
1. `monitor_account()` loads `image_hashes.json` at start (shared across all sources for one account run)
2. Before sending each post's prepared images, `_dedup_prepared()` computes each image's perceptual hash via `imagehash.average_hash()` (8×8, Hamming distance)
3. If Hamming distance ≤ 10 to any previously sent image → considered duplicate → removed from send list
4. If ALL images in a post are duplicates → entire post skipped, marked `status: deduped` in `sent_ids.json`
5. After successful send, `_record_image_hashes()` records new image hashes for future dedup
6. Hash file is capped at 500 entries (oldest pruned)

**Dependencies**: `pip3 install --break-system-packages imagehash` (also installs Pillow, numpy, scipy, PyWavelets)

**Implementation functions**:
- `_compute_phash(filepath)` → perceptual hash string (or `md5_` prefix fallback for non-image files)
- `_is_duplicate_image(filepath, known_hashes, threshold=10)` → bool
- `_dedup_prepared(prepared, known_hashes, log_fn, threshold=10)` → (filtered_list, dupe_names)
- `_record_image_hashes(prepared, hashes_dict)` → updated hashes_dict
- `IMAGE_HASH_FILE = SCRIPT_DIR / "image_hashes.json"`

**Pitfall**: Threshold of 10 means ~15% pixel difference tolerance. Too low (e.g., 5) misses crops/edits of the same photo. Too high (e.g., 20) may merge photos of the same person in similar poses. 10 is a good balance for idol SNS photos where fans post cropped/filtered versions.

## Twitter/X Hashtag Monitoring (direct send — since 2026-05-16)

**Previously** (two-stage, BROKEN): monitor.py wrote candidate JSON → LLM agent evaluated → LLM sent text-only message to channel. Result: hashtag posts had no images because LLM can't upload local files.

**Now** (single-stage, FIXED): monitor.py does everything — threshold filtering, keyword filtering, media download, direct send via `send_single`/`send_album` to channel with caption. LLM agent only receives a status summary via DM.

Flow:
1. `gallery-dl TwitterHashtagExtractor` with `--range 1-20` fetches latest 20 hashtag posts
2. Filters out: own tweets, blocklisted accounts, low engagement (< `hashtag_min_likes` AND < `hashtag_min_retweets`)
3. Keyword filter: if `hashtag_keywords` configured, skip posts where no keyword matches text or author
4. Surviving posts: download media locally → build caption (with translation if needed) → `send_single`/`send_album` directly to channel
5. Record in `sent_ids.json` with `count`, `author`, `likes`, `retweets` fields
6. LLM cron agent only sees script output log, reports status to aBER DM

## Auto-translation (2026-05-16, updated 2026-05-21)

All 4 source types (twitter, instagram, hashtag, fan) use `_format_post_text()`:

1. `_needs_translation(text)` — uses `langdetect.detect_langs()` to detect language (more stable than `detect()` on short texts)
2. If language is NOT in `(zh-cn, zh-tw, zh, en, ja)` → call `_translate_to_chinese(text)`
3. Before translating, `_protect_names(text)` replaces known names with `__NAME_N__` placeholders to prevent Google Translate mangling (e.g. YEJI → 野鸡). Name list is in `_PROTECTED_NAMES` dict at top of monitor.py. After translation, `_restore_names(text, placeholders)` restores original names.
4. Translation via `deep-translator` (Google Translator, source=auto, target=zh-CN)
5. Hashtags are separated from body text before translation (hashtags don't get translated)
6. If translation succeeds and differs from original → append blank line + translation below original text
7. If translation fails or returns same text → silently skip (no error in caption)

Dependencies: `pip3 install --break-system-packages deep-translator langdetect imagehash`

**Translation format (aBER confirmed 2026-05-16)**: Original text (hashtags stripped to end) + blank line (`\n\n`) + Chinese translation. No emoji, no symbol prefix.

### Caption format with translation (non-zh/en/ja):
```
📸 @lililina01
ITZY의 YEJI가 스포티파이 솔로 스트리밍 1위 차지! 58.7M...

ITZY 的 YEJI 在 Spotify 独奏流媒体排名第一！以 5870 万流媒体量压倒性第一
原文 #黄礼志
```

### Caption format without translation (zh/en/ja):
```
📸 @nisiosazane ×4
昨日はNewBalanceの広告に起用された事が発表されましたけど...
原文 #加藤小夏
```

### Hashtag caption format (final, 2026-05-22):
- Header: `📸 @{author}` only — NO `#{tag}` in header (aBER rejected triple tag repetition)
- Multi-image: `📸 @{author} ×N`
- Body: `_format_post_text(post_text)` — original text (+ Chinese translation for non-zh/en/ja)
- Footer: `<a href="{url}">原文</a> #{name}` — single tag reference at bottom

- Original text and Chinese translation are separated by a blank line (`\n\n`), no emoji or symbol prefix
- Translation only appears for non-zh/en/ja languages
- Hashtags are separated from body before translation, then appended at end un-translated

## HTML Escape for Captions (2026-05-22)

Telegram Bot API uses `parse_mode: HTML` for captions. Tweet text often contains HTML-like strings (`<tunnel>`, `<3>`, etc.) that cause `can't parse entities: Unsupported start tag "tunnel"` errors.

**Solution**: `_escape_caption(text)` function called at entry point of `_send_posts()`:
1. Extract intentional `<a href="...">text</a>` links and protect with `\x00LINK0\x00` placeholders
2. `html.escape()` all remaining text (converts `<` → `&lt;`, `>` → `&gt;`, `&` → `&amp;`)
3. Restore protected links from placeholders

This ensures raw text like `<tunnel>` or `<3` doesn't break Telegram's HTML parser, while intentional `<a>` links for source URLs work correctly.

## Fan Account Monitoring

Each account can have `fan_accounts` — secondary X accounts (fan photographers, update accounts). The monitor downloads recent posts, extracts caption, sends to channel with main account's hashtag. Deduplicates via `sent_ids.json`.

## SNS Monitor cron prompt (updated 2026-05-16)

The cron prompt now instructs the LLM to:
1. Check ✅/❌ lines in script output for send status
2. Briefly report status (1-2 sentences) ONLY to aBER DM
3. NEVER send script logs, filtering process, internal state, or debug info to the channel
4. NOT re-send content that the script already sent to the channel

Cron deliver is `telegram:5143065116` (aBER DM), not the channel — script sends to channel directly via Bot API.

## Testing a Single Account (monkey-patch pattern)

When aBER says "发个测试到dev", they mean **run the actual monitor and deliver real content** to @orien_dev — NOT send a placeholder text message. The monitor must produce real posts from the target account/hashtag.

**Problem**: `monitor.py` has no `--account` or `--channel` CLI flags. It reads all accounts from `config.yaml` and sends to the configured `channel_id`.

**Solution**: Write a one-shot wrapper script that monkey-patches `monitor.load_config` to return a modified config with only the target account enabled and `channel_id` set to dev. Example:

```python
#!/usr/bin/env python3
"""One-shot: run SNS monitor for TARGET only, send to dev channel."""
import sys, os
_user_site = os.path.expanduser("~/.local/lib/python3.13/site-packages")
if _user_site not in sys.path and os.path.isdir(_user_site):
    sys.path.insert(0, _user_site)

import yaml
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
config_path = SCRIPT_DIR / "config.yaml"
with open(config_path) as f:
    config = yaml.safe_load(f)

# Only enable target account
TARGET = "サカナクション"  # <-- change this
for acc in config["accounts"]:
    acc["enabled"] = (acc["name"] == TARGET)

# Override channel to dev
config["channel_id"] = "-1003993864069"
config["channel_name"] = "@orien_dev"

# Monkey-patch load_config
import monitor
monitor.load_config = lambda: config

print(f"Running SNS monitor for {TARGET} → @orien_dev ...")
monitor.main()
print("Done.")
```

**Steps**:
1. Write the wrapper script to the konatsu-monitor directory
2. Run it with `python3` (timeout 300s for gallery-dl downloads)
3. Check @orien_dev for the delivered content
4. Delete the wrapper script after testing

**Pitfalls**:
- gallery-dl may take 1-2 minutes per hashtag search. Set timeout ≥ 300s.
- Cobalt API warning is normal (only needed for Instagram, not Twitter).
- The script records to `sent_ids.json` — posts sent to dev channel will be marked as "already sent" and won't be re-sent in the next production run. This is usually fine since the same posts would be sent to production anyway.
- If you need to re-test the same posts, manually remove their IDs from `sent_ids.json`.

## Critical Configuration Pitfalls

### gallery-dl: use `-D` not `-d`
Always use `-D` in gallery-dl invocations. `-d` creates nested subdirectories that break file-based dedup and cause mass re-sending.

### gallery-dl: `--download-archive` is SQLite
Creates a **SQLite database** (not plain text). Do NOT create a text file as archive — it will be ignored.

### gallery-dl: `--range` timeout
`--range 1-20` (reduced from 1-50). Popular hashtags like `#Ohtani` can timeout even with 1-20 if the tag has thousands of posts. Use specific player name tags instead of generic tags.

### Instagram: never full-scan in cron
`gallery-dl https://www.instagram.com/USERNAME/` downloads the **entire profile** (200+ posts, 3-5 min). In cron, always use `--range 1-3`.

### sent_ids.json must be flat
Flat dict of `{post_id_str: metadata_dict}`. Never nest under a `"sent"` key — dedup logic will fail silently and cause a flood.

**Recovery from flood**:
1. `cronjob pause c74c27b4f2bf` — stop the cron
2. `kill` any running monitor process
3. Flatten `sent_ids.json`
4. Pre-seed missing on-disk IDs
5. Verify `0 new` for all sources
6. `cronjob resume c74c27b4f2bf`

### Cron scripts must be real files
Cron runner resolves symlinks and blocks scripts outside `<HERMES_SCRIPTS>/`. Always `cp`, never `ln -s`.

### Hermes venv missing user packages
Cron jobs run under `<HERMES_INSTALL>/.venv/bin/python3`, which does NOT include `gallery_dl` or `deep-translator` or `langdetect` or `imagehash`. Add at top of any cron-called Python script:
```python
import sys, os
_user_site = os.path.expanduser("~/.local/lib/python3.13/site-packages")
if _user_site not in sys.path and os.path.isdir(_user_site):
    sys.path.insert(0, _user_site)
```

### Video transcoding
- Instagram CDN serves VP9-encoded video. cobalt is a download proxy — it returns CDN URLs as-is, no transcoding.
- `transcode_if_needed()` preserves original aspect ratio — never pad to 16:9. Portrait videos stay portrait.
- Returns `(filepath, width, height)` — callers must unpack all three values for `sendVideo`.
- VP9 → H.264+aac transcoding happens locally via ffmpeg.

### Multi-media posts
- MUST use `send_album()` (`sendMediaGroup` API) for multi-photo posts. NOT individual `sendPhoto` calls.
- Sending 4 photos individually creates 4 messages instead of 1 album — bad UX.
- `sendMediaGroup` supports mixed photo+video (tested with 7 photos + 1 video).
- 10 items max per album. Only first item can have caption with `parse_mode: "HTML"`.

### Caption content
- Must come from actual post data (`description` field from `gallery-dl --dump-json`), not hardcoded account names.
- Always use `fetch_caption_instagram()` or `fetch_caption_twitter()` for real post text.
- SNS monitor column name: **聚光灯快报** (not "前线截获" — too aggressive)

### ⚠️ NEVER delete channel messages without aBER's explicit approval
Bulk-deleting a range of message IDs will delete everything in that range — including posts from other cron jobs. This happened on 2026-05-11: deleting 22 individually-sent photos also wiped CS/Security/日本語 knowledge point posts in the same message ID range.

### ⚠️ NEVER send test/debug messages to production channel
Always use @orien_dev (`-1003993864069`) for testing. On 2026-05-16, a translation preview was accidentally sent to @OrienDaily instead of @orien_dev — had to delete and resend to dev channel.

### ⚠️ YAML null vs Python None (2026-05-21)
`twitter: null` in config.yaml reads as Python `None`, not `""`. Code using `account.get("twitter", "")` gets `None` (because the key exists, so default `""` doesn't kick in), causing `NoneType.lower()` crashes. Fix: use `account.get("twitter") or ""`. This specifically affects hashtag-only accounts like 剣道 that have no Twitter handle.

### ⚠️ Path vs str in send_album (2026-05-21)
`send_album()` internally calls `filepath.suffix` (a `Path` method). Prepared media tuples must contain **Path objects**, not plain `str`. Passing `str` causes `AttributeError: 'str' object has no attribute 'suffix'`.

### ⚠️ Hashtag caption tag duplication (2026-05-22)
Hashtag posts had `#{tag}` appearing up to 3 times: 1) header `📸 @{author} #{tag}`, 2) in original tweet text, 3) bottom `原文 → #{name}`. Fix: remove `#{tag}` from header, keep only at bottom. Header is now just `📸 @{author}` (+ `×N` for multi-image).

### ⚠️ _needs_translation exclusion list (2026-05-21 fix)
Language exclusion list must include `ja` and `en` in addition to `zh-cn/zh-tw/zh`. Previous version only excluded Chinese variants, causing Japanese tweets to get unnecessary Chinese translation. The `detect_langs()` function is used for robustness, and text <4 chars is skipped entirely to avoid short-text misclassification (e.g., short Chinese text detected as Korean).

### ⚠️ Telegram caption Unicode pitfalls
Several emoji/symbols are invisible in Telegram photo captions:
- `🈳` (U+1F233) — invisible in caption
- `｜` (U+FF5C full-width vertical bar) — invisible in caption
- `»` — renders but looks awkward
- Final solution: just use `\n\n` (blank line) between original and translated text, no prefix symbol

### ⚠️ tg_send timeout (2026-05-22)
Telegram Bot API POST timeout reduced from 120s to 30s. A single slow API call could stall the entire monitor run for 2+ minutes. 30s is sufficient for normal sends; `max_retries=3` handles transient failures.

### ⚠️ HTML escape for captions (2026-05-22)
Tweet text can contain HTML-like fragments (`<tunnel>`, `<3>`, etc.) that cause Telegram `can't parse entities` errors. `_escape_caption()` extracts intentional `<a>` links, HTML-escapes the rest, then restores links. Called in `_send_posts()` entry point so all captions are automatically escaped.

## config.yaml Structure

```yaml
accounts:
  - name: 加藤小夏
    twitter: cncnpi
    enabled: true
    hashtag: 加藤小夏
    hashtag_min_likes: 10
    hashtag_min_retweets: 5
    hashtag_blocklist:
      - DukeKitago56527
  - name: 黄礼志
    twitter: yjbubble
    enabled: true
    hashtag: YEJI
    hashtag_min_likes: 10
    hashtag_min_retweets: 5
    hashtag_blocklist: []
    fan_accounts:
      - yejigallery
  - name: 剣道
    twitter: null
    enabled: true
    hashtag: 剣道
    hashtag_min_likes: 5
    hashtag_min_retweets: 10
    hashtag_blocklist: []
    hashtag_keywords:
      - 大会
      - 試合
      - 優勝
      # ... (28 news keywords total)
  - name: MLB日本選手
    twitter: null
    enabled: true
    hashtag:
      - 大谷翔平
      - 山本由伸
      - ダルビッシュ有
      - 村上宗隆
      - イチロー
    hashtag_min_likes: 100
    hashtag_min_retweets: 30
    hashtag_blocklist: []
    hashtag_keywords:
      - 大谷
      - Ohtani
      - Shohei
      # ... (38 keywords total)
  - name: サカナクション
    twitter: sakanaction
    enabled: true
    hashtag: サカナクション
    hashtag_min_likes: 30
    hashtag_min_retweets: 10
    hashtag_blocklist: []
    hashtag_keywords:
      - サカナクション
      - sakanaction
      - 山口一郎
      - 新曲
      - アルバム
      - ツアー
      - ライブ
      - フェス
      - MV
      - 配信
      - シングル

channel_id: "-1003939091309"
channel_name: "@OrienDaily"
cookies_file: ../gallery-dl/cookies.txt
download_dir: ./downloads
ig_archive_file: ./ig_download_archive.db
log_file: ./monitor.log
state_file: ./sent_ids.json
tw_archive_file: ./tw_download_archive.db
```

Note: `hashtag_min_likes` was lowered from 50→10 on 2026-05-13 (aBER confirmed), then per-account customization added. Main account timeline and fan account posts are NOT subject to this threshold.

## Auto-cleanup

Auto-deletes downloaded media files older than 5 days at each run via `cleanup_downloads(config, days=5)`. Empty directories are also removed. Telegram delivery is permanent — local files are only needed for initial send.

## Cobalt Setup

Cobalt is a self-hosted media download API that bypasses Instagram's login requirement. See **references/cobalt-setup.md** for full details.

- Source: `<HERMES_HOME>/cobalt-app/`
- Start script: `<HOME>/start-cobalt.sh`
- API: `http://localhost:9666/`
- Required env vars: `API_URL`, `API_PORT`, `CORS_WILDCARD`, `JWT_SECRET`

## Instagram Numeric ID → Shortcode Conversion

```python
IG_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"

def insta_id_to_shortcode(media_id):
    mid = int(media_id)
    shortcode = ""
    while mid > 0:
        mid, remainder = divmod(mid, 64)
        shortcode = IG_ALPHABET[remainder] + shortcode
    return shortcode
```

For Twitter/X: `https://x.com/{username}/status/{post_id}` — no conversion needed.

## What Doesn't Work

- **Instagram public API** (`i.instagram.com/api/v1/`): 429 rate-limited from this server IP
- **Instagram `__a=1`**: Also 429'd
- **Instagram GraphQL**: Requires session cookies that rotate
- **cobalt public instance** (`api.cobalt.tools`): Requires JWT auth since v7
- **cobalt `error.api.link.unsupported`**: Profile URLs don't work — only individual post URLs
- **cobalt `error.api.fetch.empty`**: Some Instagram Reel URLs — fall back to `gallery-dl --cookies`
- **Docker**: Not available on this server
- **Instagram Reels audio**: yt-dlp and gallery-dl only get video-only DASH streams. No tool can extract the separate audio asset.
- **gallery-dl full Instagram scan in cron**: Takes 3-5 min, will timeout
- **Creating text-file download archives**: gallery-dl ignores `.txt` archives entirely
- **Running cobalt without `API_URL`**: Process exits immediately
- **LLM agent sending hashtag posts to channel**: LLM can't upload local files via Telegram Bot API. Hashtag flow MUST use monitor.py's `send_single`/`send_album` directly.
- **Generic hot hashtags** (`#MLB日本人`, `#Ohtani`): gallery-dl times out on tags with massive volume. Use specific Japanese-name tags (`#大谷翔平`) instead.