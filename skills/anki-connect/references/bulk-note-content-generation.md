# Bulk Note Content Generation via delegate_task

When you need to generate LLM content for hundreds of Anki notes (examples, translations, summaries), direct `execute_code` won't work because there's no LLM API key in the sandbox environment. Instead, use `delegate_task` — subagents ARE LLMs and can generate content as part of their reasoning.

## Pattern

1. **Export** notes from SQLite to per-deck JSON files (one file per deck)
2. **Delegate** one subagent per deck (up to 3 concurrent) to generate content
3. **Merge** all generated content back via `anki update-note` (NOT direct SQLite mutation)

## Step 1: Export

```python
import sqlite3, json
from pathlib import Path

db = '<HOME>/.local/share/anki-cli/collection.anki2'
con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)

# For each deck:
notes = con.execute("""
    SELECT n.id, n.flds FROM notes n 
    JOIN cards c ON c.nid = n.id WHERE c.did = ?
""", (deck_id,)).fetchall()

deck_notes = []
for nid, flds in notes:
    parts = flds.split('\x1f')
    deck_notes.append({'id': nid, 'front': parts[0], 'back': parts[1]})

with open(f'/tmp/masterexam_{name}.json', 'w') as f:
    json.dump(deck_notes, f, ensure_ascii=False)
```

## Step 2: Delegate

```python
delegate_task(tasks=[
    {
        "goal": "Generate examples for N notes. Read /tmp/deck_X.json, generate one example per note, write to /tmp/examples_X.json",
        "context": "Input: /tmp/deck_X.json [{id, front, back}]\nOutput: /tmp/examples_X.json [{id, new_back}]\n\nFormat: append \\n\\n例：[example] to back\n\nUse python3 terminal commands to read/write files.",
        "role": "leaf",
        "toolsets": ["terminal", "file"]
    },
    # ... one per deck, up to 3 concurrent
])
```

Subagent instructions should:
- Tell it to READ the input JSON via `python3 -c "import json; ..."`
- Tell it to WRITE the output JSON in ONE file (not split)
- Specify the exact output format: `[{"id": note_id, "new_back": "original + example"}]`
- Remind it it CANNOT use execute_code (leaf role)

## Step 3: Merge

```python
import json, subprocess

all_examples = {}
for path in example_files:
    with open(path) as f:
        for item in json.load(f):
            all_examples[item['id']] = item['new_back']

for note_id, new_back in all_examples.items():
    payload = json.dumps({"fields": {"Back": new_back}}, ensure_ascii=False)
    subprocess.run(['anki', 'update-note', str(note_id)], input=payload, ...)
```

## Performance notes

- ~85-98 notes per deck took 170-340s per subagent
- `anki update-note` takes ~0.35s per note (537 notes ≈ 187s)
- Total wall time for 537 notes across 6 decks: ~15 minutes (parallel delegates + sequential updates)
- Subagents use mimo-v2.5-pro model by default

## Step 4: Sync verification

After merging, run `anki sync`. It may report `"no_changes"` — this is normal (refers to incoming changes, not outgoing). Verify changes persisted with:

```python
result = subprocess.run(['anki', 'note', str(sample_id)], capture_output=True, text=True, env=env, timeout=15)
data = json.loads(result.stdout)
assert '例：' in data['fields']['Back']  # or whatever you appended
```

If sync reports FULL_SYNC divergence (from touching SQLite directly), see `references/anki-sync-divergence-fix.md` for the escape hatch.

## Pitfalls

- Do NOT use direct SQLite UPDATE + sync — changes get overwritten AND can cause FULL_SYNC divergence (see `references/anki-sync-divergence-fix.md`)
- Do NOT manually set `usn=-1` or modify `scm`/`ls`/`mod` in the `col` table — this causes FULL_SYNC divergence
- Subagent timeouts: if a deck has 90+ notes, the subagent might time out at 600s. Split large decks or increase timeout.
- JSON files in /tmp are ephemeral — clean up after merge
- `anki update-note` takes ~0.35s per note. 537 notes ≈ 187s. Run in execute_code with sufficient timeout.
- "no_changes" from sync does NOT mean updates failed — it means no incoming changes from AnkiWeb
