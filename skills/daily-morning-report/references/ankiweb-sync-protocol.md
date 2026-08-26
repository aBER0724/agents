# AnkiWeb Sync Protocol — Reverse-Engineered Reference

## Overview
AnkiWeb has NO public statistics API. Statistics are computed locally from the SQLite database.
The only way to get review history without Anki Desktop is via the sync protocol.

## Authentication
```
POST https://sync.ankiweb.net/sync/hostKey
Content-Type: application/json
Body: {"u": "email@example.com", "p": "password"}
Response: {"key": "<session_key>", "val": <ttl_seconds>}
```
Subsequent requests use `?k=<session_key>&s=1` in URL params.

## Collection Sync Endpoints
```
GET  /sync/meta            — Get server metadata/mod time
POST /sync/upload          — Upload full collection database
GET  /sync/download         — Download full collection database (zstd-compressed SQLite)
POST /sync/start            — Begin incremental sync
POST /sync/applyChanges     — Apply remote changes locally
POST /sync/applyGraves      — Handle deletions
POST /sync/chunks           — Request data chunks
POST /sync/chunk            — Get single chunk
POST /sync/finish           — Complete sync session
POST /sync/abort            — Abort sync session
```

## Media Sync Endpoints
```
POST /msync/begin
POST /msync/uploadChanges
POST /msync/downloadChanges
POST /msync/media
POST /msync/finish
```

## Download Full Collection (for statistics)
```python
import urllib.request, json, ssl, zstandard,sqlite3, tempfile, os

# Step 1: Auth
auth_data = json.dumps({"u": "yanboyuan0724@gmail.com", "p": "@berO724"}).encode()
req = urllib.request.Request(
    "https://sync.ankiweb.net/sync/hostKey",
    data=auth_data,
    headers={"Content-Type": "application/json"}
)
resp = urllib.request.urlopen(req)
key_data = json.loads(resp.read())
session_key = key_data["key"]

# Step 2: Download DB
download_url = f"https://sync.ankiweb.net/sync/download?s=1&k={session_key}"
db_req = urllib.request.Request(download_url)
db_resp = urllib.request.urlopen(db_req)
compressed = db_resp.read()

# Step 3: Decompress (zstd)
dctx = zstandard.ZstdDecompressor()
decompressed = dctx.decompress(compressed)

# Step 4: Save and query SQLite
db_path = tempfile.mktemp(suffix=".anki2")
with open(db_path, "wb") as f:
    f.write(decompressed)

conn = sqlite3.connect(db_path)

# Review history for yesterday
cursor = conn.execute("""
    SELECT date(id/1000, 'unixepoch', '+9 hours') as day,
           COUNT(*) as reviews,
           SUM(time) as total_time_ms
    FROM revlog
    WHERE id/1000 > (strftime('%s','now','-2 days') * 1000)
    GROUP BY day
    ORDER BY day DESC
    LIMIT 7
""")
for row in cursor:
    print(f"{row[0]}: {row[1]} reviews, {row[2]//1000}s")

conn.close()
os.unlink(db_path)
```

## Key revlog Table Schema
```sql
CREATE TABLE revlog (
    id      INTEGER PRIMARY KEY,  -- epoch ms timestamp
    cid     INTEGER NOT NULL,     -- card id
    ease    INTEGER NOT NULL,     -- answer button (1-4)
    ivl     INTEGER NOT NULL,     -- interval (negative=learning)
    factor  INTEGER NOT NULL,     -- ease factor (2500=250%)
    time    INTEGER NOT NULL,     -- time taken (ms)
    type    INTEGER NOT NULL      -- 0=new,1=learning,2=review,3=relearning
);
```

## Simpler Alternative: AnkiWeb Scraping (Playwright)
For just deck due numbers (not review history), use Playwright to login and scrape:
- Chromium path: `<HOME>/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome`
- Run with: `NODE_PATH=<HERMES_INSTALL>/node_modules`
- Login page: `https://ankiweb.net/account/login`
- Email input: `input[type="text"]`, password: `input[type="password"]`
- After login, parse `/decks` page for deck names + new/review counts
- **Limitation**: Only shows current due numbers, NOT review history/statistics

## Caveats
- Sync protocol uses zstd compression (Python: `pip install zstandard`)
- Must download ENTIRE database — no partial/statistics-only endpoint
- AnkiWeb web interface has NO statistics page
- Programmatic auth may violate ToS
- Protocol changes between Anki versions
- AnkiDroid has no remote API at all