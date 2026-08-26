# sent_ids.json Format Fix & gallery-dl Directory Bugs

## Incident 1: Nested `sent` dict (2026-05-09, ~17:01 JST)

The SNS monitor posted **200+ old Twitter posts** and **178 old Instagram posts** to @orien_daily in a mass flood.

### Root Cause

`sent_ids.json` had a **nested structure** with two layers:

```json
{
  "1988595635483001105": {"source": "pre-seed", "sent_at": "pre-seed"},
  "sent": {
    "1996219018210890030": {"source": "twitter", "sent_at": "pre-seeded-all"},
    ...507 more IDs nested here...
  }
}
```

The monitor script deduplicates via `set(state.keys())` — it only checks **top-level** keys. The 507 IDs inside `"sent"` were invisible to dedup, so every one was treated as a new post.

### Fix

Flattened the nested dict into a single top-level dictionary:

```python
import json
with open('sent_ids.json') as f:
    data = json.load(f)
sent_sub = data.pop('sent', {})
for k, v in sent_sub.items():
    if k not in data:
        data[k] = v
with open('sent_ids.json', 'w') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
```

Also pre-seeded all 178 Instagram post IDs that were on disk but missing from sent_ids.json.

The script's `load_state()` now includes an auto-flatten guard that detects and merges any nested `"sent"` sub-dict on load.

## Incident 2: gallery-dl nested directories (2026-05-09, ~23:10 JST)

After fixing Incident 1 and resuming the cron, the monitor re-sent **32 Twitter posts** and **Instagram posts** that had already been sent in Incident 1.

### Root Cause

When gallery-dl runs with the `-d` flag (destination directory), it creates **nested subdirectories** inside the target dir:
- `-d downloads/加藤小夏/twitter/` → files land in `downloads/加藤小夏/twitter/twitter/cncnpi/`
- `-d downloads/加藤小夏/instagram/` → files land in `downloads/加藤小夏/instagram/instagram/cnp.572/`

The monitor's `get_post_ids()` uses `rglob("*")` to scan the download directory recursively. On a fresh run:
1. `before_ids` = file IDs on disk (`rglob` finds only the flat-directory files) ∪ state keys
2. gallery-dl downloads ALL posts into the **nested subdirectory** (not the flat directory)
3. `after_posts` = `rglob` now finds files in BOTH the flat directory AND the nested subdirectory
4. The IDs of files only in the nested subdirectory are not in `before_file_ids` (they weren't on disk before this run)
5. Even though `state.keys()` covers these IDs, the `rglob` discovers MORE files per ID than before → the post appears as "new" because `after_posts[post_id]` has different file paths than what was seen before

Actually, the deeper issue was that the **previous incident's fix** had already added these IDs to `state.keys()`, so `before_ids` should have caught them. But because gallery-dl re-downloaded the entire history into a new nested path, the files already existed in `state` but were genuinely new on disk, and the script's logic of `after_posts.keys() - before_ids` should have caught them since `before_ids` includes `state.keys()`. The real problem was a **race condition**: two monitor instances ran simultaneously (cron overlap), with the second instance starting before the first had finished updating `sent_ids.json` with the newly-sent IDs.

### Fix

1. **Changed gallery-dl flag from `-d` to `-D`**: The `-D` flag downloads files directly into the target directory without creating subdirectory trees. This prevents gallery-dl from creating `twitter/cncnpi/` or `instagram/cnp.572/` nested paths.
2. **Deleted nested directories**: Removed `downloads/加藤小夏/twitter/twitter/`, `downloads/加藤小夏/instagram/__cnp_/`, and `downloads/加藤小夏/instagram/instagram/`.
3. **Normalized `pre-seed` entries**: Found 92 entries with `sent_at: "pre-seed"` (old format) and normalized them to `"pre-seeded-all"` (Twitter) or `"pre-seeded-instagram"` (Instagram) for consistency.

### Prevention

- **Always use `-D` (exact directory), never `-d` (destination with subdirs)** when running gallery-dl for the SNS monitor
- **`-d` creates nested paths** like `twitter/{username}/` inside the target dir
- **`-D` puts files directly** in the target dir with no subdirectory structure
- If nesting is detected after a run, delete the nested dirs and re-verify `sent_ids.json` coverage

## Incident 3: `pre-seed` format inconsistency (2026-05-10)

### Root Cause

After incidents 1 and 2, `sent_ids.json` had three different `sent_at` formats for pre-seeded entries:
- `"pre-seeded-all"` (Twitter entries from first fix)
- `"pre-seeded-instagram"` (Instagram entries from first fix)
- `"pre-seed"` (92 entries from an older seeding run, before format was standardized)

### Fix

Normalized all `"pre-seed"` entries:
```python
for k, v in state.items():
    if v.get('sent_at') == 'pre-seed':
        if v.get('source') == 'instagram':
            v['sent_at'] = 'pre-seeded-instagram'
        else:
            v['sent_at'] = 'pre-seeded-all'
```

## Incident 4: Cron symlinks blocked by security policy (2026-05-10)

The news cron (`orien-daily-news`) reported: `Blocked: script path resolves outside the scripts directory (<HERMES_SCRIPTS>): 'orien_daily_fetch.py'`

### Root Cause

Hermes cron resolves script paths inside `<HERMES_SCRIPTS>/`. When scripts were set up as **symlinks** pointing to files in `<HOME>/` or `$HERMES_HOME/scripts/`, the security policy uses `readlink -f` to resolve the symlink target and blocks paths outside `<HERMES_SCRIPTS>/`.

This was a regression from an earlier fix (Incident 1 era) where scripts were originally placed in `$HERMES_HOME/scripts/`, then symlinked to `<HERMES_SCRIPTS>/` to satisfy the cron path requirement. The symlink appeared to work with `ls` and `cat`, but the cron security check blocked them.

### Fix

Replaced all symlinks in `<HERMES_SCRIPTS>/` with **actual copies** of the files:

```bash
# For each script:
rm <HERMES_SCRIPTS>/orien_daily_fetch.py
cp <HOME>/orien_daily_fetch.py <HERMES_SCRIPTS>/orien_daily_fetch.py
```

All four cron scripts were affected:
- `orien_daily_fetch.py` → copies from `<HOME>/`
- `dida365_create_daily.py` → copies from `<HERMES_HOME>/scripts/`
- `dida365_write_morning_stats.py` → copies from `<HERMES_HOME>/scripts/`
- `dida365_check_daka.py` → copies from `<HERMES_HOME>/scripts/`

### Prevention

- **Never use symlinks in `<HERMES_SCRIPTS>/`** — always `cp` the actual file
- When updating a script, you must update **both** the source location and `<HERMES_SCRIPTS>/` copy — they are now independent files

## General Rules

1. **`sent_ids.json` MUST be flat** — every key is a numeric post ID string, every value is a metadata dict. No nesting whatsoever.
2. **`sent_at` values for pre-seeded entries** should be one of: `"pre-seeded-all"` (Twitter) or `"pre-seeded-instagram"` (Instagram). Never `"pre-seed"` or `"pre-seeded"`.
3. **Use `gallery-dl -D`** (exact directory), not `-d` (destination with subdirs), to avoid nested directory creation.
4. **After any gallery-dl run**, check for unexpected nested subdirectories inside the download path. Delete them and re-verify coverage.
5. **Emergency stop**: `cronjob pause c74c27b4f2bf` → kill running monitor → flatten sent_ids → verify 0 new → `cronjob resume`
6. **Telegram Bot API has no bulk delete**. Flooded messages must scroll away naturally or be deleted one by one via `deleteMessage`.