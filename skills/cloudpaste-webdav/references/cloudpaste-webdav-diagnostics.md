# CloudPaste WebDAV diagnostics

## Validated scope-discovery sequence

The supplied CloudPaste WebDAV endpoint may expose `/dav/` publicly but still restrict the authenticated key to a child path. A root `PROPFIND` can therefore return `403` with a path-permission message while WebDAV itself is healthy.

Use the service's authenticated API with the same credential, when available, to retrieve the key's effective scope. The CloudPaste API response exposes a `basic_path` field. Convert that scope to the WebDAV path by joining it under `/dav` and preserving the trailing slash. Example (redacted):

```text
API: /api/test/api-key
result: basic_path = /<scope>/
WebDAV: /dav/<scope>/
```

Then run:

```text
PROPFIND /dav/<scope>/  Depth: 1
```

A `207 Multi-Status` response confirms the scoped directory is reachable. A `403` at `/dav/` is not evidence that the browser UI is required.

## Upload and verification recipe

1. `PROPFIND` the scoped parent directory.
2. `PUT /dav/<scope>/<filename>` with the file bytes.
3. If `PUT` is 2xx, `GET` the same path and compare byte count/hash.
4. `PROPFIND` the parent again and confirm the filename appears.
5. Only then report success.

Use an authorization header appropriate to the service. Keep all credentials redacted from command output and reports.

## Important provider behavior

CloudPaste may use an upstream storage provider such as Telegram. A reachable WebDAV endpoint and a successful scoped `PROPFIND` do not guarantee that `PUT` can complete. If the response is 5xx and names an upstream operation such as `sendDocument`, the file was not verified and must be reported as an upstream storage failure. Do not switch to the browser UI as a workaround unless the user explicitly asks for UI interaction.

## Redacted reproduction facts from one test

- Local artifact: a Markdown design-system file.
- `/dav/`: `403` path permission denied.
- Scoped `/dav/<scope>/`: `207 Multi-Status`.
- `PUT` inside the scoped path: `500`, upstream Telegram `sendDocument` failure.
- No GET/hash or post-upload listing verification was claimed after that failure.
