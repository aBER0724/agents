# Large-file split upload: verified boundary

## Purpose

Use this reference for large CloudPaste/WebDAV backups where a single PUT is unreliable or the provider has an upstream storage path.

## Required sequence

1. Read credentials only from the secure env file; never print values or Authorization headers.
2. Run a read-only preflight immediately before each operation batch and each retry batch:
   - `OPTIONS` on the authorized scoped root: HTTP 200.
   - scoped `PROPFIND` on the same root: HTTP 200 or 207.
3. Confirm the target directory with scoped WebDAV requests.
4. Pack the source snapshot deterministically, split it into independently named `part-*` objects, and keep the source tree, archive, and parts locally.
5. Upload one part at a time. After each successful PUT, stream GET and compare exact size and SHA-256. Record part number, size, hash, and remote path.
6. Upload a manifest only after all parts verify. The manifest must contain archive size/hash, chunk size, ordered part metadata, and a reassembly command.
7. Before cleanup, independently verify the manifest with a fresh preflight + GET/hash, verify the parent directory with a fresh preflight + PROPFIND, and GET/hash every part again. Reassemble the local parts and compare the archive hash to the manifest.
8. Keep remote verification separate from local cleanup. Write a local verification marker only after the complete remote verification succeeds, then run a dedicated cleanup step. This prevents a local permission error from being confused with an upload failure.
9. Delete local source data only after every part and the manifest pass remote verification. If cleanup fails, retain the remaining local data and report cleanup separately.

## Diagnostic boundary

A passing OPTIONS/PROPFIND establishes network reachability and scoped authorization only. It does not establish that the backing mount or upstream provider can accept a write.

A redacted failure such as:

```text
OPTIONS 200; PROPFIND 207; PUT part-0000 -> 503, error code: 1102
```

means the connection gate passed but the provider-side write path failed. Stop the batch, avoid tight-loop retries, retain all local data, and record the failure. Do not claim that any part or the backup is complete.

The same endpoint can be intermittently readable. A scoped PROPFIND may alternate between 207 and 503; every read operation needs its own immediate preflight and exact GET/hash verification.

## Chunk-size rule

Chunk size is deployment-dependent. Use a size that has been tested against the current provider path; do not encode a universal recommendation. If a larger tested size fails before accepting the first part, retry only after a fresh preflight and select a smaller deployment-tested size, recording the rationale.

## Retry and idempotency

A retry can reuse an existing remote part only after exact GET/hash verification. Otherwise replace it and verify the replacement. Do not assume a successful PUT left a complete object after a timeout or upstream error.

## Verification and cleanup

A successful PUT alone is insufficient. Require streamed GET, exact byte count, SHA-256, parent-directory confirmation when available, and final manifest verification. Only then remove local archive, parts, and source snapshots. On any preflight, PUT, GET, listing, or hash failure, retain them.

Read-only descendants may make recursive cleanup fail even when files are owned by the current user. If ownership permits, add owner write/execute bits before removal. If ownership does not permit that, retain the local copy and report the permission boundary.
