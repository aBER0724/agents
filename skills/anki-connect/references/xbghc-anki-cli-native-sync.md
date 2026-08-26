# xbghc/anki-cli native sync probe

Use this when testing whether AnkiWeb can provide review-history (`revlog`) without relying on desktop AnkiConnect.

## What was learned

`xbghc/anki-cli` installs cleanly with `uv tool install --force git+https://github.com/xbghc/anki-cli` and exposes two executables:

- `<HOME>/.local/bin/anki`
- `<HOME>/.local/bin/anki-mcp`

The CLI commands include:

- `anki login` — logs into AnkiWeb and stores sync credentials locally.
- `anki sync` — synchronizes/downloads the local collection.
- `anki decks`, `anki cards`, `anki notes` — query the local collection after sync.

The package pulls the official `anki` Python package, so this is closer to the native sync path than hand-written HTTP requests.

## Paths and side effects

Do not treat this as a harmless read-only command. These operations write local state:

- `anki login` writes `~/.config/anki-cli/config.json` with username + hostkey.
- `anki sync` writes/downloads a local Anki collection under the anki-cli data directory.

Because it touches account sync state and a local collection, get explicit authorization before running login/sync in a live session.

## Verification sequence

```bash
uv tool install --force git+https://github.com/xbghc/anki-cli
<HOME>/.local/bin/anki --help
<HOME>/.local/bin/anki login --help
<HOME>/.local/bin/anki sync --help
```

After explicit authorization and credentials are available:

```bash
set +x
export ANKIWEB_USERNAME='...'
export ANKIWEB_PASSWORD='...'
<HOME>/.local/bin/anki login
<HOME>/.local/bin/anki sync
<HOME>/.local/bin/anki decks
<HOME>/.local/bin/anki cards 'rated:1' --limit 3
```

Then locate the downloaded `collection.anki2` and query SQLite `revlog` for JST-day review counts.

## Pitfalls

- `uv tool install` isolates the package. `python3 -c 'import anki_cli'` with system Python may fail even though the CLI works. Use the installed executable or inspect the uv tool environment instead of concluding the install failed.
- Before `anki sync`, collection queries fail with `no local collection found; run anki sync first to pull from AnkiWeb`. That is expected.
- `anki sync` includes bidirectional sync behavior. The implementation refuses automatic upload when remote is empty, which is good, but the command is still not just a stateless download probe.
