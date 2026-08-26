# LifeOS context refresh, public uses ingestion, and derived sync

Use this when aBER says to continue LifeOS, supplies new profile facts, or points to a public source such as `/uses/` for gear/software.

## Source-first order

1. Read canonical USER files before asking: `BASICINFO.md`, `GEAR.md`, `ARCHITECTURE.md`, `TECHSTACKPREFERENCES.md`, `PRINCIPAL/PRINCIPAL_IDENTITY.md`, `PRINCIPAL/RESUME.md`, `TELOS/TELOS.md`, and relevant `TELOS/CURRENT_STATE/*` files.
2. For GitHub repositories, do not rely on unauthenticated `urllib`/`curl` or `command -v gh` alone. In this Hermes environment, the authenticated GitHub CLI is `<HERMES_HOME>/bin/gh` and is not on the default PATH. Set `GH=<HERMES_HOME>/bin/gh`, run `"$GH" auth status` with secrets redacted, then use `"$GH" repo view`/`"$GH" api` for private repositories. A public HTTP 404 before this check is inconclusive; verify authenticated access first.
3. For a supplied repository, inspect metadata, README, recursive tree, and relevant source files with read-only `gh api`; do not write, commit, push, or change repository settings unless explicitly requested.
2. Treat `TELOS/TELOS.md` as canonical for TELOS. Legacy split files (`MISSION.md`, `GOALS.md`, etc.) may remain as templates and must not override the unified file.
3. When aBER provides public URLs such as `https://blog.aberrrrrrr.space/uses/`, fetch the public page, extract visible gear/software text, then update `GEAR.md`, `TECHSTACKPREFERENCES.md`, `ARCHITECTURE.md`, and `TELOS/CURRENT_STATE/INFRASTRUCTURE.md` as appropriate. Do not infer private specs beyond what the page or user states.

## Write contract

- Back up every file that will change into `<HERMES_HOME>/.lifeos-backups/<stamp>/` and write `SHA256SUMS`.
- Write confirmed profile facts to the specific canonical file instead of only to summaries:
  - education/internships/contact: `PRINCIPAL/RESUME.md`, `PRINCIPAL/PRINCIPAL_IDENTITY.md`, and sometimes `BASICINFO.md`.
  - gear/software/devices: `GEAR.md`, `TECHSTACKPREFERENCES.md`, `ARCHITECTURE.md`, and current infrastructure state.
  - TELOS-level priorities: `TELOS/TELOS.md`.
- Keep unknown sensitive details explicit (`not provided`) rather than filling templates.

## Derived sync verification

Run derived tools with the actual Hermes/LifeOS USER path, not a default Claude path:

```bash
export HOME=<HOME>
export LIFEOS_DIR=<HERMES_HOME>/LIFEOS
export LIFEOS_USER_DIR=<HERMES_HOME>/lifeos-user/USER
export LIFEOS_CONFIG_PATH=<HERMES_HOME>/lifeos-user/USER/CONFIG/LIFEOS_CONFIG.toml
export LIFEOS_CONFIG_DIR=<HERMES_HOME>/lifeos-user/USER/CONFIG
export PROJECTS_DIR=<HERMES_HOME>
node <HERMES_HOME>/lifeos-install/repo/LifeOS/install/LIFEOS/TOOLS/UpdateLifeosState.ts --json
npx --yes tsx <HERMES_HOME>/lifeos-install/repo/LifeOS/install/LIFEOS/TOOLS/GenerateTelosSummary.ts
```

`UpdateLifeosState.ts` only recognizes `status: have`, `status: partial`, and `status: missing`. Encode qualifiers such as confirmed/self-reported/broadly clear in prose after a recognized status, e.g. `status: have — no debt reported, by self-report.` Avoid labels like `Homelab status: status: partial`; use `Homelab: status: partial`.

## Verification before reporting

- State generator exits successfully with zero warnings when status normalization is the goal.
- Summary generator exits successfully and `PRINCIPAL_TELOS.md` includes the newly added high-level facts when relevant.
- Re-read or grep changed files for each new fact (e.g. device names, school/GPA, internships, email) and report only what was actually written.
