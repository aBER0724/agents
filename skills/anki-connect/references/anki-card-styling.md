# Anki Card Content Styling via CSS Classes + HTML in Fields

## The pattern

When you need visually distinct sections in card content (example boxes, highlighted tips, code blocks with background), use CSS classes in the notetype + HTML divs in note fields.

### Step 1: Add CSS to notetype

The `config` column in `notetypes` is protobuf-encoded binary. NEVER edit it via raw SQLite. Use the Python API:

```python
import sys
sys.path.insert(0, '<HOME>/.local/share/uv/tools/anki-cli/lib/python3.13/site-packages')

from anki.collection import Collection
from anki_cli.paths import collection_path

col = Collection(str(collection_path()))
nt = col.models.get(model_id)

# Append new CSS class
nt['css'] += """
.example {
  margin-top: 14px;
  padding: 12px 14px;
  background: #f0f7ff;
  border-left: 3px solid #2f6feb;
  border-radius: 0 8px 8px 0;
  font-size: 17px;
  line-height: 1.7;
  color: #1a365d;
}
.example code {
  background: #dbeafe;
}
"""

col.models.save(nt)
col.close()
```

### Step 2: Wrap content in HTML divs

Use `anki update-note` to wrap specific sections of the Back field:

```python
import json, subprocess

# For each note, wrap the example section
main_part, example_part = back_text.split('\n\n例：', 1)
new_back = f'{main_part}\n\n<div class="example">例：{example_part}</div>'

payload = json.dumps({"fields": {"Back": new_back}}, ensure_ascii=False)
subprocess.run(
    ['anki', 'update-note', str(note_id)],
    input=payload, capture_output=True, text=True,
    env={"PATH": "<HOME>/.local/bin:$PATH", "HOME": "<HOME>"},
    timeout=10
)
```

### Step 3: Sync + full upload if needed

```bash
anki sync
```

If FULL_SYNC divergence occurs, use the Python API escape hatch (see `anki-sync-divergence-fix.md`).

## Design notes for aBER's cards

aBER's "aBER Enhanced Exam QA" notetype uses:
- `.exam-card` — main card container, white bg, 1px border, 14px radius
- `.exam-head` — question section with bottom border
- `.front` — 22px bold question text
- `.answer` / `.back` — 19px answer body
- `.meta` — bottom section with tags (`.kind`, `.school`, `.source-path`)
- CSS vars: `--blue: #2f6feb`, `--green: #16805a`, `--amber: #b7791f`, `--red: #c2413a`

Visual separation preference: aBER prefers option 3 — separate card section with background color distinction over inline styling or code blocks.

## Pitfalls

- **NEVER modify `notetypes.config` via raw SQLite** — protobuf corruption is fatal, breaks all subsequent anki-cli operations
- **Split on unique delimiter** — when wrapping content, ensure the split point is unambiguous (e.g. `\n\n例：` not just `例`)
- **Clean up test artifacts** — if you test with dummy content, make sure to revert before batch processing
- **Subagent-generated content may have artifacts** — verify a few samples before committing all updates
