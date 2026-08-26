# Scoped CloudPaste batch-upload reproduction

This reference records a validated CloudPaste WebDAV workflow for the deployment used by the default Hermes profile. It contains no credentials.

## Scope discovery

- User-facing endpoint: `/dav/`
- `PROPFIND /dav/` returned `403` with a path-permission response.
- Authenticated API-key introspection exposed the non-sensitive scope `basic_path: /hermes/`.
- The authorized WebDAV directory was therefore `/dav/hermes/`.
- `PROPFIND /dav/hermes/` returned `207 Multi-Status`.

The `403` at the protocol root meant path scoping, not that WebDAV was unavailable. Do not open the CloudPaste browser UI for this operation.

## Validated categorized layout

```text
/dav/hermes/
├── design-system/
│   ├── preview.html
│   ├── DESIGN.md
│   ├── tokens.yaml
│   └── web/
│       ├── index.html
│       ├── status/index.html
│       ├── design-system/index.html
│       └── fonts/...
├── application-docs/
│   ├── interview/tus_interview_script_uav_fanet.md
│   └── admissions/
│       ├── tus_2026_master_general.pdf
│       ├── forms/志望理由書_2027_修士一般.docx
│       ├── forms/履歴書_2027_修士一般.docx
│       └── 東京理科大学-創域理工学研究科情報計算科学専攻-2026.md
└── study-and-archives/
    ├── anki/MasterExam.apkg
    ├── trendradar/TrendRadar-financial-config.tar.gz
    └── insurance/insurance_wx_summarized_reports.zip
```

For batch uploads, create only the required directory tree with `MKCOL`, then upload each file with `PUT`. URL-encode every remote path segment, including CJK filenames.

## Verification outcome

The validated batch contained 19 files:

- All 19 `PUT` operations returned `201 Created`.
- All 19 expected files appeared in scoped `PROPFIND` directory listings.
- All local and listed remote file sizes matched.
- 15 non-HTML files passed exact `GET` byte/hash round-trip comparison.
- Four HTML `GET` responses had an additional Cloudflare Insights script appended by the HTTPS response layer. A unified diff showed the injected script was the only difference; the WebDAV-listed content length remained equal to the local original. Treat this as response-layer injection and report it explicitly rather than claiming every HTML hash is identical.

## Durable selection rule

Do not upload an entire working directory such as `<HERMES_HOME>`. Select durable user-facing artifacts and exclude caches, browser snapshots, downloads, logs, cron output, runtime state, databases, profiles, credentials, secret/config files, and regenerable intermediates. Group files by purpose before upload so the remote store remains navigable.
