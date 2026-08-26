# iOS Shortcuts → CloudPaste WebDAV

Use this as a diagnostic recipe for small test uploads before sending large Apple Health exports.

## Known-good request shape

- URL: `https://<cloudpaste-host>/dav/<scope>/health/apple/test.txt`
- Method: `PUT`
- Body: the output of a Shortcuts Text action, not a form and not base64-encoded payload data
- Headers:
  - `Authorization: Basic <base64(username:password)>`
  - `Content-Type: text/plain`
- Do not manually add `Content-Length` in Shortcuts.

For a file variable, keep `PUT` but use body type `File` and a matching content type such as `application/zip` or `application/json`.

## Failure matrix

| Symptom | Likely cause |
|---|---|
| HTTP 405 | Wrong path or method. Check `/dav/` versus common typo `/ldav/`, and check the hostname character-for-character. |
| HTTP 401 | Basic header is wrong, or its value contains literal brackets/asterisks/quotes/redaction text instead of the actual base64 value. |
| HTTP 404 | Scope or parent directory is missing. Verify the scoped directory with `PROPFIND Depth: 1`. |
| Shortcut timeout with a tiny body | Inspect the URL and request-body type first; do not assume the export is too large. Test a server-side PUT/GET separately and compare paths. |

## Verification contract

A successful server-side preflight should use a tiny temporary file and confirm:

1. `PUT` returns `201`, `200`, or `204`.
2. `GET` returns `200` and the exact bytes/hash.
3. Parent `PROPFIND` lists the uploaded filename.
4. The temporary test file is deleted after verification.

Never include real credentials or an Authorization value in screenshots, chat, logs, or support files.
