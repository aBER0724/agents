# AnkiWeb native sync protocol findings

Session finding from inspecting `ankitects/anki` source: AnkiWeb collection data, including `revlog`, is accessible through the native sync protocol, not through the normal web UI.

## Correct protocol shape

Source paths in upstream Anki repo:

- `rslib/src/sync/login.rs`: `HostKeyRequest` serializes login as JSON fields `u` and `p`, then calls `host_key()`.
- `rslib/src/sync/http_client/mod.rs`: every sync request posts to `base/sync/<method>` and includes an `anki-sync` header.
- `rslib/src/sync/request/header_and_stream.rs`: sync bodies are zstd-compressed; sync header fields are `v`, `k`, `c`, `s`.
- `rslib/src/sync/http_client/io_monitor.rs`: request content type is `application/octet-stream`; response body is zstd-decoded and requires `anki-original-size` header.
- `rslib/src/sync/collection/download.rs`: `/sync/download` returns the full collection file, which can be saved and opened as SQLite.

Header shape:

```json
{"v":11,"k":"<hkey>","c":"<client-version>","s":"<session-key>"}
```

Login body before zstd:

```json
{"u":"<username>","p":"<password>"}
```

Empty request body before zstd for endpoints like `/sync/download`:

```json
{}
```

## Practical implication

The earlier direct HTTP attempts failed because they treated AnkiWeb sync as ordinary JSON/form HTTP. That is wrong. Newer Anki sync v11 uses direct POST with zstd-compressed JSON/binary bodies plus the `anki-sync` header.

A minimal read-only probe should:

1. `POST https://sync.ankiweb.net/sync/hostKey` with zstd-compressed `{"u":...,"p":...}` and `anki-sync` header using empty key.
2. Parse returned JSON `{"key":"..."}` as `hkey`.
3. `POST https://sync.ankiweb.net/sync/download` with zstd-compressed `{}` and `anki-sync` header using that `hkey`.
4. zstd-decode the response using `anki-original-size` for validation if present.
5. Save response bytes to a temporary `.anki2`/SQLite file.
6. Open SQLite read-only and query `revlog`, `cards`, and `col`.
7. Never call upload/normal-sync endpoints from automation unless explicitly intended.

## Boundary

- Normal AnkiWeb web pages still cannot expose `revlog`.
- Browser scraping remains useful only for due counts.
- Native sync download can expose `revlog`, but it is not a stable public third-party API. Treat as a brittle implementation detail and keep it isolated in a probe script.
- Do not store AnkiWeb password, session, or `hkey` in the skill. Load credentials from the configured secure store/environment at runtime.
