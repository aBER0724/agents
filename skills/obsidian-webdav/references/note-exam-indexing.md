# WebDAV Verification Notes for Note.com Resource Indexes

## Scope
Session-specific guidance for syncing a Markdown index of public note.com findings into the Obsidian vault.

## What worked
- Store the index under `1-Project/MasterExam/募集要项/` when it is a project-facing exam resource list, even if the contents are links to external note.com posts.
- Use an ASCII filename for remote upload when possible: `TokyoScience-Nagoya-PastExam-Note-Index.md`.
- Verify upload with both:
  1. `PROPFIND` / directory listing to confirm the file appears.
  2. `GET` to confirm content integrity.
- Do not rely on `client.check()` alone for Alist/OpenList-backed WebDAV; it can be misleading.

## Notes on content curation
- Keep the index limited to public pages and search hits.
- If a post is a paid/self-published answer pack, record the entry point and coverage, but do not try to bypass the paywall.
- Exclude clearly out-of-scope schools before syncing the file.
