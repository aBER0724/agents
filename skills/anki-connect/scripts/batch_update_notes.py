"""
Batch-update Anki notes via anki-cli update-note.
Reads a JSON file of [{"id": ..., "new_back": "..."}] and updates each note.

Usage:
    python3 scripts/batch_update_notes.py /tmp/updates.json [--field Back] [--dry-run]
"""
import json, subprocess, sys, time, os

def update_note(note_id: int, fields: dict) -> bool:
    payload = json.dumps({"fields": fields}, ensure_ascii=False)
    result = subprocess.run(
        ['anki', 'update-note', str(note_id)],
        input=payload, capture_output=True, text=True,
        env={"PATH": "<HOME>/.local/bin:" + os.environ.get("PATH", ""),
             "HOME": "<HOME>"},
        timeout=10
    )
    return result.returncode == 0

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", help="JSON file with [{id, new_back}] or [{id, field_name: value}]")
    parser.add_argument("--field", default="Back", help="Field name to update (default: Back)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    with open(args.input_file) as f:
        items = json.load(f)

    print(f"Loaded {len(items)} notes to update (field: {args.field})")
    if args.dry_run:
        print("DRY RUN — not writing")
        for item in items[:3]:
            print(f"  {item['id']}: {str(item.get('new_back', item))[:80]}...")
        return

    success, errors = 0, 0
    start = time.time()
    for i, item in enumerate(items):
        # Support both {"id", "new_back"} and {"id", "<field_name>"} formats
        if 'new_back' in item:
            fields = {args.field: item['new_back']}
        else:
            fields = {k: v for k, v in item.items() if k != 'id'}

        if update_note(item['id'], fields):
            success += 1
        else:
            errors += 1
            if errors <= 3:
                print(f"  Error on note {item['id']}")

        if (i + 1) % 100 == 0:
            print(f"  Progress: {i+1}/{len(items)} ({success} ok, {errors} err, {time.time()-start:.0f}s)")

    print(f"\nDone: {success}/{len(items)} in {time.time()-start:.0f}s, {errors} errors")

if __name__ == "__main__":
    main()
