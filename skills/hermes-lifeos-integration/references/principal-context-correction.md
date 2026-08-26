# Principal Context Correction Reference

Use this reference when the principal corrects LifeOS identity, academic status, admissions plans, or dated goals after an earlier draft was written.

## Canonical update set

Update the coordinated source set, not only the file that happened to contain the old sentence:

- `USER/ABOUTME.md` — concise current context;
- `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md` — principal identity and current focus;
- `USER/DIGITAL_ASSISTANT/DA_IDENTITY.md` — DA name and relationship;
- `USER/CONFIG/LIFEOS_CONFIG.toml` — `[principal]` and `[da]` names;
- `USER/PROJECTS.md` — project/routing aliases and status;
- `USER/TELOS/TELOS.md` — canonical goals, state, problems, and strategies;
- active Pulse display configuration if it duplicates the DA name.

Derived summaries such as `USER/TELOS/PRINCIPAL_TELOS.md` must be regenerated with the repository generator, never hand-edited.

## Identity rule

Keep the two roles explicit:

```text
principal = the human being served
DA = the assistant's name
```

Do not infer either from a product name, Telegram display name, old placeholder, or project label. After writing, assert both mappings across the source/config/runtime files.

## Time-sensitive status rule

For admissions, exams, language scores, or other deadlines, record:

- the exact programme or exam;
- the actual current status (for example: result pending, did not advance, exam pending);
- a hard score/date threshold when confirmed;
- the next cycle separately;
- unresolved schools/programmes/supervisors as unresolved, not current targets.

A pessimistic prediction must remain labeled as an assessment until the result is known.

## Safe mutation and verification

1. Create a timestamped backup of every file to be edited and write SHA-256 hashes.
2. Patch canonical USER source files.
3. Remove stale exploratory targets from active routing/goal text when the principal explicitly withdraws them; retain only clearly historical notes if useful.
4. Regenerate derived TELOS output.
5. Search active USER and relevant runtime files for old names, targets, and duplicate display names.
6. Read back the changed files and assert identity, status, threshold, and generated-output checks before reporting completion.

Never fill health, financial, relationship, credential, or other sensitive personal fields from generic templates or unrelated memory during an identity/context correction.