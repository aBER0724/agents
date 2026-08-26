# Codex Research Freshness and Turn-Identity Checklist

Use this checklist when a research task spans multiple Codex turns or the user asks whether the search reached the current year.

## Freshness

- Treat the user's real deliverable as primary. A request to verify 2026 coverage is usually a prerequisite to updating the research conclusion, not the final deliverable.
- Run explicit year-bounded searches. Put the target year in each query and, where supported, use publication-date filters.
- Record the exact query, endpoint, retrieval date, result title, canonical publication date, status (online-first/print/venue/preprint/web record), and DOI/URL.
- Distinguish `published`, `published-online`, `published-print`, `issued`, and `posted` from Crossref/OpenAlex/arXiv metadata. Never use `created`, `deposited`, `indexed`, page-update time, or DOI digits as publication year.
- A timeout or empty result is an endpoint limitation, not evidence that no current-year papers exist.

## Stale-turn defense

- Before a rerun, record old artifact hashes and old turn IDs.
- Require a new `turn/start` response, a matching `turn/started`, and a matching `turn/completed` for the same new turn ID.
- Never accept a delayed async result merely because it says `completed`: compare its turn ID and artifact paths against the active task.
- Save reruns under new artifact names until independently verified; do not let a stale process overwrite the current report.
- Verify artifact existence, nonzero bytes, first line, and hashes after the child returns. A report that contains a disclaimer saying it was not written is not itself proof that the Hermes-side copy failed.

## Narrow public-web approvals

For an MCP elicitation that requests a read-only public URL, inspect the full metadata. A one-off `{"action":"accept"}` is appropriate only when the tool is a read/fetch operation, the URL is `https://`, and the request is within the research scope. Decline shell, permissions, credential, unrelated-file, and session-persistent requests. Never use `acceptForSession` or approve from the generic tool name alone.

## Novelty-first handoff

When the user says a topic lacks innovation, do not stop after proving that the latest-year search ran. Feed the latest results back into topic design: demote the incumbent, identify what the new papers already cover, and propose candidates whose novelty is a distinct object, threat model, or falsifiable evaluation protocol rather than a longer list of FL/DP/IoT/drift keywords.
