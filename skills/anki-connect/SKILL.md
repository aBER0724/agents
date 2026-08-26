---
name: anki-connect
description: Query, update, sync, and report aBER's Anki data via anki-cli only. AnkiConnect content is legacy and must not be used unless aBER explicitly asks for that fallback.
version: 1.0.0
author: Orien
tags: [anki, anki-connect, review-stats, study-tracking]
---

# Anki Connect (Remote)

## Endpoint

- **URL**: `https://ankiconnect.aberrrrrrr.space`
- **API Key**: `<LEGACY_WEBDAV_PASSWORD>`

## Connection Requirements

1. Server is remote (not localhost:8765) — always use the HTTPS URL above
2. Requires `Content-Type: application/json` and `Origin: https://ankiconnect.aberrrrrrr.space` headers
3. API key goes in the **top-level JSON body** alongside `action` and `version`, NOT inside `params`

### Correct request format:

```python
import urllib.request, json

ANKI_URL = "https://ankiconnect.aberrrrrrr.space"
API_KEY = "<LEGACY_WEBDAV_PASSWORD>"

def anki(action, **params):
    payload = json.dumps({
        "action": action,
        "version": 6,
        "key": API_KEY,        # ← top-level, NOT inside params
        "params": params
    }).encode()
    req = urllib.request.Request(ANKI_URL, data=payload)
    req.add_header("Content-Type", "application/json")
    req.add_header("Origin", "https://ankiconnect.aberrrrrrr.space")
    req.add_header("User-Agent", "Mozilla/5.0")
    resp = urllib.request.urlopen(req, timeout=10)
    return json.loads(resp.read().decode())
```

### Wrong (will get "valid api key must be provided" error):
```python
# ❌ key inside params
payload = {"action": action, "version": 6, "params": {"key": "<LEGACY_WEBDAV_PASSWORD>", ...}}
```

## Common Actions

### ⚠️ IMPORTANT: Always sync first!
```python
# Before reading any review stats, ALWAYS sync first
# AnkiConnect reads from the desktop Anki — phone (AnkiDroid) progress isn't live
anki("sync")

# Then check today's count
anki("getNumCardsReviewedToday")
```
If you skip sync and get 0, that doesn't mean "no reviews today" — it likely means the phone hasn't synced yet.

### Check connection
```python
anki("version")  # → {'result': 6, 'error': None}
```

### Get review stats by day
```python
anki("getNumCardsReviewedByDay")
# → {'result': [['2026-05-03', 72], ['2026-04-30', 5], ...], 'error': None}
```

### Get decks
```python
anki("deckNames")
```

### Get today's review count
```python
anki("getNumCardsReviewedToday")
```

### User preference: avoid local-desktop dependency

aBER does not want Anki tracking to depend on a local desktop Anki app staying open, because his laptop cannot be guaranteed to stay on. For daily reports, prefer this behavior:

1. Try AnkiConnect only as an opportunistic full-stat source.
2. If AnkiConnect is unavailable, use AnkiWeb browser scraping for deck due counts.
3. Clearly label missing review-history fields as unavailable instead of fabricating them.
## Bypassing Desktop Anki (AnkiWeb)

When Anki desktop is not running (common during early-morning cron jobs), AnkiConnect returns HTTP 530 or connection errors. Use a two-tier fallback, and do not pretend AnkiWeb gives more data than it does.

### What AnkiWeb can provide in practice

**Browser login to AnkiWeb works for deck due counts only.** After logging in at `https://ankiweb.net/account/login`, `/decks` exposes deck names plus per-deck new/review due counts. This is enough for “current backlog” in the morning report.

**AnkiWeb does not expose `revlog` through the normal web UI.** The web page cannot provide yesterday's review count, exact review history, time spent, or streak. Those still require either desktop Anki/AnkiConnect, or a working implementation of the native Anki sync protocol that downloads the collection database.

**Sync protocol status:** direct attempts to `sync.ankiweb.net` were previously tested and rejected with 400; do not claim revlog is available unless you have actually reproduced a working native sync download and opened the `.anki2` SQLite database.

Recommended reporting behavior:
- AnkiConnect available → show full stats: reviewed today/yesterday, streak, deck counts.
- AnkiConnect unavailable but AnkiWeb login works → show deck due counts and explicitly say review history is unavailable.
- Both unavailable → show Anki unavailable; do not fabricate streak or review count.

### aBER production rule: anki-cli only

For aBER's automated daily reporting, check-in logic, and any Anki import/sync operation, Anki data must come only from `xbghc/anki-cli` + the local synced SQLite collection:
- Use `<HOME>/.local/bin/anki sync` through `<HERMES_HOME>/scripts/anki_cli_stats.py` for stats.
- Use `<HOME>/.local/bin/anki add-note` for imports when possible; create missing decks in the local anki-cli collection before adding notes.
- Query `<HOME>/.local/share/anki-cli/collection.anki2` read-only for reporting.
- Do not use AnkiConnect, desktop Anki, or AnkiWeb browser scraping as production data sources unless aBER explicitly asks for that fallback.
- If `anki sync` fails but the local collection exists, read the local snapshot and surface `sync_error`; do not turn sync errors into “0 cards”.

### Native AnkiWeb sync via `xbghc/anki-cli` — verified working

`xbghc/anki-cli` has now been tested successfully in the cloud sandbox and can replace the desktop-Anki dependency for review-history reads.

Install/update:

```bash
uv tool install --force git+https://github.com/xbghc/anki-cli
export PATH="<HOME>/.local/bin:$PATH"
```

Login and sync:

```bash
export ANKIWEB_USERNAME="<email>"
export ANKIWEB_PASSWORD="<password>"
<HOME>/.local/bin/anki login
<HOME>/.local/bin/anki sync
```

Observed behavior:
- `anki login` stores hostkey in `<HOME>/.config/anki-cli/config.json` with mode `0600`.
- First sync performs `full_download` and writes `<HOME>/.local/share/anki-cli/collection.anki2`.
- The downloaded SQLite database contains `revlog`, so daily review count, yesterday count, 7-day count, and review time can be computed without desktop Anki/AnkiConnect.
- Direct SQLite queries against `revlog` work read-only. Direct queries against some Anki metadata tables such as `decks` may fail with `no such collation sequence: unicase`; use the CLI for deck lists or avoid those tables.
- `anki sync` is bidirectional incremental after first download. For read-only reporting, treat the downloaded DB as read-only and do not call note/card mutation commands.

JST `revlog` query pattern:

```python
from pathlib import Path
import sqlite3, datetime

path = Path('<HOME>/.local/share/anki-cli/collection.anki2')
con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
cur = con.cursor()
jst = datetime.timezone(datetime.timedelta(hours=9))
start = datetime.datetime.now(jst).replace(hour=0, minute=0, second=0, microsecond=0)

def ms(dt):
    return int(dt.timestamp() * 1000)

count, total_ms = cur.execute(
    'select count(*), coalesce(sum(time),0) from revlog where id>=? and id<?',
    (ms(start), ms(start + datetime.timedelta(days=1))),
).fetchone()
print(count, round(total_ms / 1000))
```

When using `anki-cli` in cron, do not make a failed `anki sync` equal “0 cards”. Bad network/AnkiWeb 502 should degrade to the last local `<HOME>/.local/share/anki-cli/collection.anki2` snapshot if that file exists; only hard-fail when the collection is missing. Otherwise the morning report turns a transient HTTP 502 into fake “0 cards / streak 0”.


See `references/ankiweb-browser-scraper.md` for browser scraper details and `references/ankiweb-native-sync-protocol.md` for native sync protocol details.

**Fallback: AnkiWeb Browser Scraper** (when desktop Anki is not running):

When AnkiConnect is unavailable (HTTP 530 / desktop not running), use Playwright + Chromium to log into AnkiWeb and scrape deck due numbers. This gets **current due counts** (new + review due), NOT review history (how many you studied yesterday).

**Working script**: `<HERMES_HOME>/scripts/ankiweb_scraper.js`

```bash
cd <HERMES_HOME>/scripts && NODE_PATH=<HERMES_INSTALL>/node_modules node ankiweb_scraper.js
```

Output (JSON):
```json
{
  "decks": [
    {"name": "3-N2", "new": 46, "review": 100},
    {"name": "おにぎり文法", "new": 0, "review": 100}
  ],
  "total_new_due": 392,
  "total_review_due": 1358,
  "date": "2026-05-09T23:46:06.005Z",
  "source": "ankiweb_decks_page"
}
```

Key details:
- Chromium binary: `<HOME>/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome`
- Run with: `NODE_PATH=<HERMES_INSTALL>/node_modules` environment variable
- Playwright is available via `require('playwright')` with the above NODE_PATH
- Credentials stored in fact_store (tag: anki)
- Login uses `input[type="text"]` for email, `input[type="password"]` for password
- AnkiWeb is a SvelteKit SPA — pure HTTP (urllib/curl) returns 400 on sync endpoints
- This gets deck due counts only; for review history (yesterday's count), you MUST have desktop Anki running
- See `references/ankiweb-browser-scraper.md` for the working scraper script and sync protocol test results

**⚠️ AnkiWeb Sync Protocol (NOT WORKING)**:  
Direct HTTP requests to `https://sync.ankiweb.net/sync/hostKey` return `400 Bad Request` regardless of Content-Type, compression, or User-Agent. The sync protocol requires the exact Anki desktop client handshake (potentially protobuf + zstd). Tested 2026-05-10: all variants (JSON, form-encoded, with/without zstd compression, with version numbers, v2 endpoint) all return 400. Only browser-based access works.

### Native sync probe with `xbghc/anki-cli`

`xbghc/anki-cli` is a promising bridge between AnkiWeb and local `revlog`: it wraps the official `anki` Python package and can login/sync a local collection. Treat login/sync as account-affecting local state changes, not a harmless read. Get explicit user authorization before running them. See `references/xbghc-anki-cli-native-sync.md` for install commands, expected paths, and verification steps.

### Writing notes: `anki update-note`

Use `anki update-note <NOTE_ID>` to update fields on an existing note. Reads JSON from stdin:

```bash
echo '{"fields": {"Back": "new value"}}' | anki update-note 1780527893769
```

Merges into existing fields (omitted fields keep their values). `tags` fully replaces the tag list.

Batch update pattern (from execute_code, ~0.35s per note):

```python
import subprocess, json

for item in notes_to_update:
    payload = json.dumps({"fields": {"Back": item['new_back']}}, ensure_ascii=False)
    subprocess.run(
        ['anki', 'update-note', str(item['id'])],
        input=payload, capture_output=True, text=True,
        env={"PATH": "<HOME>/.local/bin:" + subprocess.os.environ.get("PATH", ""),
             "HOME": "<HOME>"},
        timeout=10
    )
```

### Available CLI commands

`anki --help` shows: `add-note`, `update-note`, `delete-note`, `answer-card`, `card`, `cards`, `decks`, `login`, `note`, `notes`, `notetypes`, `rename-deck`, `sync`.

For bulk updates, use the reusable script at `scripts/batch_update_notes.py`:
```bash
python3 scripts/batch_update_notes.py /tmp/updates.json --field Back
python3 scripts/batch_update_notes.py /tmp/updates.json --dry-run  # preview first
```

### SQLite schema notes

- `notetypes` table: columns are `id, name, mtime_secs, usn, config` — NO `flds` column.
- To get field names for a note type: `SELECT name, ord FROM fields WHERE ntid=<model_id> ORDER BY ord`
- Decks stored as `\x1f`-separated hierarchy in the `name` column (e.g. `MasterExam\x1f01_线性代数`)
- Note `flds` field is `\x1f`-separated (e.g. `Front\x1fBack\x1fSource\x1fKind`)

## Pitfalls

- **NEVER mutate SQLite directly then sync** — Direct `UPDATE notes SET ...` followed by `anki sync` causes the sync to OVERWRITE local changes with AnkiWeb's version. Always use `anki update-note` for field changes; it properly marks notes for sync (USN tracking). The sync is bidirectional incremental but relies on anki-cli's internal change tracking, not raw SQLite modifications.
- **NEVER touch `usn`, `scm`, or `mod` in the `col` table** — Manually setting `usn=-1` on notes or bumping `scm`/`ls`/`mod` on the `col` table causes FULL_SYNC divergence. anki-cli's `sync` command will refuse with: `"FULL_SYNC required — local and remote have diverged."` This cannot be recovered via CLI flags (no `--upload`/`--force` option exists). See `references/anki-sync-divergence-fix.md` for the exact Python API fix.
- **`anki sync` may report `"no_changes"` even after successful `update-note` calls** — This is normal. The sync response describes INCOMING changes from AnkiWeb, not outgoing. If `anki note <id>` confirms the changes persisted locally, the sync did push them. Don't re-apply updates or panic.
- **Timezone**: aBER is in Tokyo (JST, UTC+9). All date-based queries and "today/yesterday" judgments must use JST. The server runs in UTC — do NOT use UTC dates for relative time judgments. See `<HERMES_HOME>/mistakes.md` for a recorded error.
- **curl is not available** in the sandbox — use Python `urllib.request` instead
- **Connection refused on localhost:8765** — the local Anki is on aBER's machine, not accessible from the cloud sandbox. Always use the remote URL.
- **HTTP 530 errors from Cloudflare** — AnkiConnect is behind Cloudflare, which occasionally returns 530 (origin server unreachable). This happens when aBER's desktop Anki is closed. Scripts must catch this and gracefully degrade (output `anki_error=HTTP 530`), not crash the entire workflow.
- **AnkiWeb cannot replace AnkiConnect for automated queries** — AnkiWeb is a SvelteKit SPA requiring browser automation (Playwright) to log in; pure HTTP cannot authenticate. Keep desktop Anki running for cron jobs.
- **NEVER modify `notetypes.config` via raw SQLite** — The `config` column in `notetypes` is protobuf-encoded binary, NOT plain text. Inserting/removing CSS bytes corrupts the protobuf and makes anki-cli throw `ProtoError: failed to decode Protobuf message` on every subsequent operation. Safe way to modify notetype CSS/templates:
  ```python
  col = Collection(str(collection_path()))
  nt = col.models.get(model_id)
  nt['css'] += "\n.my-class { ... }"
  col.models.save(nt)
  col.close()
  ```
- **Card content styling pattern** — To add visually distinct sections to cards (example boxes, tips): (1) add CSS class to notetype via `col.models.save()`, (2) wrap content in `<div class="...">` in note fields via `update-note`, (3) sync. See `references/anki-card-styling.md`.
- **`anki sync` may report "no_changes"** even after successful `update-note` calls. This doesn't mean updates were lost — verify with `anki note <id>` that changes persisted. The sync mechanism's reporting may not reflect outgoing changes.
- API key must be top-level in JSON (see above)

## afk: important note about arch

I needed this for ABER since anki connect and their API is specific to them. The API key and URL are specific to aBER's setup. This skill is not general purpose.