# CloudPaste scoped WebDAV batch-upload preflight

## Validated lessons

The user-provided scoped endpoint may be written as `https://cloudpaste.aberrrrrrr.space/dav/hermes`. Normalize it to `/dav/hermes/` and append relative paths exactly once.

Before a batch, run `PROPFIND /dav/hermes/` with `Depth: 1`, then perform a single write preflight against the first target file. `207 Multi-Status` and `OPTIONS` listing `PUT` are only reachability/capability signals. They do not prove that the configured backing mount permits writes.

If the first `PUT` returns `403` with a message like `API密钥用户无权限访问挂载点: Hermes`, stop immediately. Do not repeat the same failed write for every file, do not open the web UI, and do not report a successful upload. Keep the local files untouched and report that the remote mount ACL/provider state must be repaired.

If the preflight succeeds, continue with the categorized batch. Verify each file by GET/hash and a final parent-directory PROPFIND. HTML GET responses may contain a Cloudflare Insights response-layer injection; compare the diff and use the PROPFIND content length for stored-byte verification.

## Categorized layout used for the durable artifact set

```text
/dav/hermes/
├── design-system/
│   ├── preview.html
│   ├── DESIGN.md
│   ├── tokens.yaml
│   └── web/...
├── application-docs/
│   ├── interview/...
│   └── admissions/...
└── study-and-archives/
    ├── anki/...
    ├── trendradar/...
    └── insurance/...
```

Do not fall back to a non-WebDAV upload API merely because WebDAV PUT is denied unless the user explicitly authorizes that alternate storage semantics. Such an API may create share records rather than files in the WebDAV-mounted tree, so it is not equivalent to a WebDAV upload.
