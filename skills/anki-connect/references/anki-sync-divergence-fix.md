# Fixing FULL_SYNC Divergence in anki-cli

## What causes it

Manually modifying the SQLite `collection.anki2` (especially `col` table fields `scm`, `ls`, `mod`, `dty`, or setting `usn=-1` on notes/cards) causes the Anki sync protocol to detect a schema-level divergence. anki-cli's `sync` command then returns:

```
Error: FULL_SYNC required — local and remote have diverged.
Resolve manually (choose upload or download) before retrying.
```

This happens because:
- `scm` (schema modification time) is a monotonic clock that Anki uses to detect schema changes
- When local `scm` doesn't match the server's last-known `scm`, Anki considers the collections to have diverged
- anki-cli has no `--upload` or `--force` flag — it just raises an error for this case

## The fix: force full upload via native Python API

anki-cli wraps the official `anki` Python package. You can call `full_upload_or_download(upload=True)` directly:

```python
import sys
sys.path.insert(0, '<HOME>/.local/share/uv/tools/anki-cli/lib/python3.13/site-packages')

from anki.collection import Collection
from anki.sync import SyncAuth
from anki_cli.config import load as load_config
from anki_cli.paths import collection_path
from anki_cli._pylib import run_off_main

cfg = load_config()
col = Collection(str(collection_path()))
auth = SyncAuth(
    hkey=cfg.hostkey,
    endpoint=cfg.endpoint or None,
    io_timeout_secs=60,
)

try:
    col.close_for_full_sync()
    run_off_main(col.full_upload_or_download, auth=auth, server_usn=None, upload=True)
    print("Full upload complete")
except Exception as e:
    print(f"Error: {e}")
finally:
    try:
        col.close()
    except:
        pass
```

After this, `anki sync` should return to normal (`no_changes` or `normal_sync`).

## Why NOT to fix by reverting scm

You might think "just revert scm to the old value". Don't — the sync protocol uses scm as a monotonic checkpoint. Reverting it means the next incremental sync will miss changes or corrupt the collection.

## Prevention

The root cause was trying to force-sync by manually editing the database. The correct approach for any note update is:

1. Use `anki update-note <id>` (proper change tracking)
2. Then `anki sync` (picks up changes automatically)
3. If sync says "no_changes", that's normal — it refers to incoming changes, not outgoing

Only use the full_upload fix as an escape hatch after the divergence has already happened.
