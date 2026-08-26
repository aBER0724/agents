# CloudPaste WebDAV — auth/retry/indexing reference

## Validated scope and auth pattern

CloudPaste may expose a public health endpoint while restricting WebDAV to a key-specific scope. A root `PROPFIND /dav/` can return `403` even when the scoped path is valid. Resolve the effective `basic_path` with the authenticated API introspection endpoint when available, then map `/hermes/` to `/dav/hermes/`.

A login form that asks for username/password does not prove that WebDAV uses HTTP Basic auth. In the validated deployment, the API-key session accepted:

```text
Authorization: ApiKey <key>
```

Earlier tests also observed a successful scoped WebDAV session with Basic auth, so the scheme must be treated as deployment-specific and tested rather than assumed. Keep the scheme in a secret-only env/config file and never print it with the credential.

## Bounded diagnostic matrix

Use this order:

1. `GET /api/health` without credentials: confirms service availability only.
2. Authenticated API-key introspection: confirms credential acceptance and returns non-secret scope/permissions.
3. `PROPFIND /dav/<scope>/` with `Depth: 1`: confirms scoped WebDAV reachability.
4. A single small `PUT` preflight, followed by `GET` hash/size verification and parent `PROPFIND`.
5. Only after preflight succeeds, perform the categorized batch.

Retry policy:

- Network timeout, 502/503/504, or provider-side transient 5xx: bounded retries with delays, then re-check health and scope.
- Repeated `401`: treat as authentication/scheme/credential rejection; do not loop indefinitely and do not upload files.
- Root `403` with path-permission text: probe the scoped path; do not change tools or open the browser.
- Scoped `403` saying the API-key user cannot access a mount: stop the batch and diagnose ACL/mount state separately.
- `PUT 500` naming an upstream operation such as Telegram `sendDocument`: file is not verified; stop after the one preflight and report the upstream blocker.

## Backup/index handoff pattern

For scheduled cleanup jobs, generate a local reusable index before remote I/O. The index should record non-secret local path, size, SHA-256, and modification time for durable user-facing artifacts while excluding credentials, tokens, cookies, runtime state, databases, logs, caches, and generated intermediates. Keep the local index even when the remote upload fails, so the next run can retry without rebuilding or losing the inventory.

Only clean regenerable caches after the remote manifest has been uploaded and verified by GET/hash. A failed or unauthenticated remote preflight must leave local durable files untouched. If a cleanup run fails, append a redacted error record to local history.

## Reporting

When the user asks for links, report only redacted endpoint URLs, purpose, and status. Do not include usernames, passwords, API keys, authorization headers, or credential-bearing URLs. Keep the answer concise.

## Known successful reproduction

A prior WebDAV-only retry used the scoped path `/dav/hermes/`, obtained `207 Multi-Status`, uploaded a small Markdown file with `201 Created`, then downloaded it with `200 OK`; byte count and SHA-256 matched. This confirms the protocol workflow; later `401` results indicate current auth/service state, not a reason to use the browser UI.