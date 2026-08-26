# AnkiWeb Browser Scraper

## Overview

When AnkiConnect (desktop Anki) is unavailable, use Playwright + Chromium to scrape deck data from AnkiWeb's web UI. This is the only reliable fallback — the sync API rejects non-desktop-client requests.

## Working Script

`<HERMES_HOME>/scripts/ankiweb_scraper.js`

Run:
```bash
cd <HERMES_HOME>/scripts && NODE_PATH=<HERMES_INSTALL>/node_modules node ankiweb_scraper.js
```

## What It Gets

- Per-deck new cards due and review cards due
- Total new/review due across all decks
- **Does NOT get**: review history (yesterday's count), time spent, streak — those require desktop Anki + AnkiConnect

## Technical Details

- Chromium binary: `<HOME>/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome`
- Playwright module: `NODE_PATH=<HERMES_INSTALL>/node_modules require('playwright')`
- Login fields: `input[type="text"]` (email), `input[type="password"]` (password)
- AnkiWeb is SvelteKit SPA — page content rendered client-side, must wait for `networkidle`
- Credentials stored in fact_store

## AnkiWeb Sync Protocol — DOES NOT WORK

Tested 2026-05-10: All HTTP variants return `400 Bad Request`:
- JSON POST, form-encoded POST, with/without zstd compression
- With various User-Agent strings (Anki/24.06.3, etc.)
- With version number in payload (`{"v": 10}`)
- Both `sync.ankiweb.net` and `sync2.ankiweb.net` endpoints
- Browser fetch from AnkiWeb page context: CORS blocked

The sync protocol requires the exact Anki desktop client handshake (likely protobuf + zstd). Browser-based scraping is the only working approach.

## AnkiWeb Page Structure

After login, `/decks/` shows:
- Deck name, then new count, review count, "Actions" on consecutive lines
- Parse by finding: text line → next two lines are integers → followed by "Actions"
- Svelte SPA renders client-side; must wait for JS before scraping