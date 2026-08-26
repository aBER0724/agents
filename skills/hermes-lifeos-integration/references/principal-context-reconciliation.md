# Principal context reconciliation

Use this reference when a principal corrects LifeOS identity, current academic status, or exploratory targets.

## Source-of-truth checklist

Update the coordinated USER sources, not just the file that was noticed:

- `USER/ABOUTME.md` — concise current context.
- `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md` — canonical principal identity and status.
- `USER/DIGITAL_ASSISTANT/DA_IDENTITY.md` — DA name and relationship boundary.
- `USER/CONFIG/LIFEOS_CONFIG.toml` — `[principal]` and `[da]` canonical names.
- `USER/PROJECTS.md` — project names and routing aliases.
- `USER/TELOS/TELOS.md` — current state, goals, problems, strategies.
- Pulse duplicate display-name configuration, when present.

## Reconciliation rules

1. Confirm `principal != DA` when the user names both. Never use the product name as a substitute for either identity.
2. Keep current status separate from forecasts. Use explicit statuses such as `result pending`, `did not advance to interview`, and `examination pending`; label “probably will not pass” as an assessment.
3. Remove old exploratory professors/programmes from active targets when the user says they were not finalized. Do not silently preserve them in routing aliases as current goals.
4. Record a next application cycle separately from unresolved universities, programmes, or supervisors.
5. Leave health, finance, relationship, contact, and other sensitive domains untouched unless the user explicitly supplies them for storage.
6. Regenerate derived summaries from canonical source files after editing. Never hand-edit a generated summary.

## Verification contract

Before reporting completion, verify:

- principal name appears in `PRINCIPAL_IDENTITY.md` and config;
- DA name appears in `DA_IDENTITY.md`, config, and Pulse duplicate config;
- each current academic status appears once with the intended wording;
- stale exploratory target names are absent from active USER context;
- next-cycle wording is present;
- generated summary has a fresh generator timestamp and points to the canonical TELOS source;
- a pre-change backup with SHA-256 records the touched files.
