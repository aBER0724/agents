---
name: cloudpaste-webdav
description: Use for CloudPaste WebDAV uploads; discover scope, verify.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cloudpaste, webdav, file-upload, http, storage]
---

# CloudPaste WebDAV

Use this class-level skill for file uploads and basic file management through a CloudPaste deployment that exposes a WebDAV endpoint. The protocol endpoint is the source of truth for file operations.

## Core rule: use WebDAV directly

For upload, listing, download, deletion, and verification, use a WebDAV client or raw HTTP from the terminal (`http.client`, `urllib`, `curl`, or a small script). **Do not open the CloudPaste browser UI just to perform a WebDAV operation.** The web UI is only for explicitly requested UI work or when protocol diagnostics cannot answer a question.

## Credential handling

- Obtain credentials from the user's secure configuration or the current request; never hard-code them into this skill.
- Never print passwords, API keys, Authorization headers, or full credential-bearing URLs in logs or replies.
- Prefer the authorization scheme supported by the deployment. If a username/password pair is actually an API-key login, preserve that distinction internally and redact it externally.

## Credential handling

- Obtain credentials from the user's secure configuration or the current request; never hard-code them into this skill.
- Never print passwords, API keys, Authorization headers, or full credential-bearing URLs in logs or replies.
- Prefer the authorization scheme supported by the deployment. If a username/password pair is actually an API-key login, preserve that distinction internally and redact it externally.

## iPhone Shortcuts upload compatibility

When a user uploads a small test file or health export from iOS Shortcuts, verify the request shape before blaming file size:

- Use the exact HTTPS WebDAV path. A scoped CloudPaste deployment commonly uses `/dav/<scope>/...`; a typo such as `/ldav/...` is a different endpoint and can return `405 Method Not Allowed`. Check the hostname character-for-character as well.
- Use `PUT` with the request body matching the Shortcut variable: choose **Text** for a Text action (`Content-Type: text/plain`) and **File** for a file input (`Content-Type: application/zip`, `application/json`, etc.). Do not base64-encode the payload itself.
- Build the header as `Authorization: Basic <base64(username:password)>`. Do not include literal brackets, asterisks, quotes, or the redaction marker in the value. The base64 input is the complete `username:password` string.
- Do not manually add `Content-Length`; let Shortcuts calculate it. Test with a tiny text file before sending a large export.
- Interpret the server response: `201`/`204` for a successful PUT, `401` for authentication, `405` for a wrong method/path, and `404` for a missing scoped directory. Confirm successful writes with a server-side GET/hash and parent PROPFIND.

The reproducible Shortcut request shape and diagnostic response matrix are in `references/ios-shortcuts-webdav.md`.

### Apple Health → LifeOS daily export pattern

When an iPhone Shortcut can select only “today” or “yesterday,” do not run it at 06:00 if the export is meant to include the previous night's sleep. Run it after the watch has synced, preferably around 12:00 JST, and upload two dated JSON files:

- `apple-health-day-YYYY-MM-DD.json`: select the previous calendar day for steps, active energy, exercise, heart rate, HRV, blood oxygen, and distance.
- `apple-health-sleep-YYYY-MM-DD.json`: select the current day after waking; the server associates this morning sleep file with the previous sleep day.

Keep the date in each filename so daily uploads do not overwrite the historical raw export. The LifeOS adapter should list the scoped directory, GET each matching file, verify JSON, map Health Auto Export lowercase names, merge the two files idempotently, and use the file date override rather than the upload timestamp for the health day. See `references/apple-health-lifeos-ingest.md` for the mapping and verification contract.

1. Resolve the local file and read it as bytes. Record only non-sensitive facts such as local path, byte count, and (when useful) SHA-256.
2. Probe the WebDAV endpoint with `PROPFIND` before writing. Do not assume `/dav/` is the permitted root.
3. If the endpoint root returns `403`/"path permission denied", determine the credential's scoped basic path using the service's authenticated API introspection endpoint when available, or use the scope explicitly supplied by the user/service. For CloudPaste API-key sessions, the scope may be exposed as `basic_path`, and the WebDAV path is commonly `/dav/<scope-without-leading-slash>/`.
4. Before a batch, perform a write preflight on the first requested target file and verify it immediately. `PROPFIND` returning `207` and `OPTIONS` advertising `PUT` do **not** prove that the backing mount is writable. If `PUT` or a subsequent `GET` returns `403` with a mount-permission message such as `API密钥用户无权限访问挂载点: Hermes`, stop the batch. Do not retry every file, open the browser UI, or claim that the upload worked. Diagnose the mount ACL/status separately and report the blocker.
5. Use the exact scoped URL as the base. If the user supplies `https://.../dav/hermes`, treat that as the WebDAV root and append only the relative destination path; do not prepend `/dav/hermes` a second time. A trailing slash is optional but normalize it internally. Do not recursively walk or require listing of `/dav/` itself: scoped credentials may intentionally return `403` there even while `/dav/hermes/` is healthy.
6. Run `PROPFIND` with `Depth: 1` on that scoped directory. Inspect the response for the actual directory and existing filenames before choosing a destination.
7. Upload with `PUT` to a path inside the authorized scope. URL-encode each path segment; never put raw spaces or unescaped CJK/special characters into an `http.client` request target.
8. Verify a successful upload with both:
   - a `GET` round trip and byte/hash comparison; and
   - a second `PROPFIND` of the parent directory confirming the filename.
9. Report the final remote path and verification result, without exposing credentials.

### Explicitly confirmed HTTP Basic credentials

If the user explicitly confirms that the username and password are identical and that the deployment uses HTTP Basic authentication, honor that confirmation. Keep `CLOUDPASTE_WEBDAV_AUTH_SCHEME=Basic` in the secret-only configuration and send `Authorization: Basic base64(username:password)`. Do not replace it with `ApiKey` merely because the web frontend calls the credential an API key or exposes an API-key login button. If the credential was renewed, run the bounded health → scoped `PROPFIND` → single-file `PUT` → `GET` hash/size → parent listing check again before touching a batch.

### Mandatory preflight before every WebDAV use

Before **each WebDAV use**, not merely once per session, run a read-only preflight against the authorized scoped root immediately before the operation or batch:

1. `OPTIONS <scoped-root>/` must return HTTP 200.
2. `PROPFIND <scoped-root>/` with `Depth: 0` or `Depth: 1` must return HTTP 200/207.
3. Only after both checks pass may the workflow perform PUT, GET, MKCOL, DELETE, MOVE, or another WebDAV operation.
4. If either check fails, stop immediately, retain local data/backups, and report the status. Do not attempt writes, deletion, retries against another path, or a browser-UI workaround.

The preflight is a connection/scope gate, not proof that the backing mount accepts writes. For a batch, still run a bounded single-file write preflight and verify it before sending the rest. A preflight that passes followed by a 5xx/`1102` PUT is an upstream storage failure; stop the batch and retain local data.

### Large-file and backup rule

When a large file or backup is uploaded, **never send it as one large PUT**. Use explicit split-file mode:

1. Create a deterministic archive or source snapshot.
2. Split it into independently named `part-*` files using a deployment-tested chunk size; do not assume 4 MiB, 16 MiB, or 50 MiB is universally safe.
3. Run the mandatory connection preflight immediately before the batch and immediately before every retry batch.
4. Upload each part separately with URL-encoded path segments.
5. Verify every part with streamed GET and exact byte count/SHA-256, then upload and verify a manifest containing the archive hash, ordered part list, sizes, hashes, and reassembly command.
6. Delete local source snapshots, archive, and parts only after every part and the manifest pass verification.

For the aBER LifeOS backlog, a passing `OPTIONS`/`PROPFIND` proves only scoped connectivity, not write-path health. If a part PUT returns an upstream 5xx such as `503 / error code: 1102`, stop the batch, do not tight-loop retries, retain all local source data, and record the redacted failure. After all parts and the manifest are verified, local cleanup must walk snapshot trees bottom-up, make read-only files/directories writable where ownership permits, and report any remaining cleanup errors rather than silently treating the run as complete.

When the user requires modification snapshots to be durable, include every local `<HERMES_HOME>/.lifeos-backups/pre-*` backup in the WebDAV backup set. Do not leave thousands of individual snapshots as permanent local storage: archive and split them for remote migration, retain local data on any preflight/upload/verification failure, and clean only after the remote manifest is verified. For the complete verify-then-cleanup sequence, including intermittent 207/503 reads and separating local permission errors from remote upload status, see `references/large-file-split-upload.md`.

## Minimal raw-HTTP pattern

Use `http.client.HTTPSConnection` when a dependency-free path is preferred. The essential headers are an authorization header, `Content-Type`, and `Content-Length`; add `Depth: 1` and `Content-Type: application/xml` for `PROPFIND`. Use a temporary script/file for complex content rather than embedding large Markdown in shell quoting.

For URL construction, quote each path segment independently with `urllib.parse.quote(segment, safe='')`, then join the encoded segments. This preserves path separators while escaping spaces and non-ASCII names.

## Failure handling

- `PROPFIND /dav/` returning `403` does **not** by itself mean WebDAV is unavailable; it can mean the account is restricted to a child scope. Probe the authorized scope before changing tools.
- A `PUT` response is not proof that the file is usable. Only call it successful after the GET/hash and directory-list checks pass.
- If `PUT` returns a 5xx response containing an upstream-provider error (for example, a Telegram `sendDocument` failure), treat the upload as failed and report the provider-side blocker. Do not claim that the file exists and do not silently switch to the browser UI.
- Do not blindly retry a provider-side failure in a tight loop. First distinguish path/permission/authentication errors from upstream storage/provider errors.
- If a file must be stored under a scoped directory, never retry it at `/dav/` merely because the root listing failed; that risks repeated permission failures.

## Scope separation

CloudPaste is the preferred general file store when the user requests it. Obsidian vault synchronization remains subject to the Obsidian-specific WebDAV and vault-architecture skills; do not pollute an Obsidian vault with arbitrary archives or unrelated artifacts.

## CloudPaste-specific scoped WebDAV pattern

CloudPaste deployments may expose an API-key login as a WebDAV credential. In that case, the frontend/API introspection can reveal a scoped `basic_path` such as `/hermes/`, while `PROPFIND /dav/` returns `403` with a path-permission message. Treat this as a scope discovery result, not as a reason to switch to the browser UI:

1. Probe the authenticated API-key/session introspection endpoint if available and read only the non-sensitive scope (`basic_path`).
2. Map `/hermes/` to `/dav/hermes/` and use the authorization scheme accepted by the deployment; never print the credential.
3. Run `PROPFIND /dav/hermes/` with `Depth: 1` before creating directories or uploading.
4. Create only the needed categorized directories under the scoped root, then upload files with URL-encoded path segments.

For a batch of unrelated local artifacts, do not upload `<HERMES_HOME>` wholesale. First classify durable user-facing outputs and exclude caches, downloads, logs, runtime state, databases, secrets, credentials, and generated intermediates. Preserve a clear remote layout (for example, separate design assets, application documents, and study/archive packages). A tested reproduction and redacted response notes are in `references/scoped-batch-upload.md`. For scoped batch writes, preflight the first `PUT` and stop on mount-permission `403`; see `references/scoped-batch-upload-preflight.md`.

### HTML response-injection verification caveat

CloudPaste/Cloudflare may append a Cloudflare Insights `<script>` to HTML returned by HTTPS `GET`, even when the WebDAV `PUT` succeeded with the original bytes and `PROPFIND` reports the original content length. For HTML files:

- still perform `GET` and inspect the diff when the byte hash differs;
- classify a sole appended Insights script as response-layer injection, not upload corruption;
- use the WebDAV `PROPFIND` file size plus the local file size to verify stored bytes, while reporting the caveat explicitly;
- for non-HTML files, require exact GET/hash equality.

Do not silently claim all files are byte-identical when HTML response injection is present.

## Reference

See `references/cloudpaste-webdav-diagnostics.md` for the validated scope-discovery sequence, response interpretation, and a redacted reproduction recipe. See `references/scoped-batch-upload.md` for the validated categorized batch-upload layout, verification results, and HTML response-injection handling. See `references/auth-retry-and-indexing.md` for the bounded auth retry matrix and backup-index handoff pattern.
