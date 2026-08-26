# LifeOS/Hermes portability notes

## Verified credential-source correction

LifeOS Doctor's default cloudflare probe reads `CLOUDFLARE_API_TOKEN` from the process environment or `<configRoot>/.env`. In this Hermes deployment, Cloudflare credentials are intentionally stored outside the generic Hermes env:

- `<HERMES_HOME>/.lifeos/atlas.env` — read-only Atlas source
- `<HERMES_HOME>/.lifeos/arbol.env` — Arbol source
- both are mode `0600`

A default Doctor run can therefore report `cloudflare: broken` even though the credential is present and valid. Use an explicit `LIFEOS_ENV_FILE` and verify with both an offline Doctor probe and a real scoped account/resource probe. Never print values, tokens, or Authorization headers.

## Verified Hermes USER-tree contract

The active runtime uses:

```text
<HERMES_HOME>/LIFEOS/USER
  -> <HERMES_HOME>/lifeos-user/USER
```

This symlink is intentional. `USER/TELOS` is the canonical TELOS source; do not create a duplicate `<HERMES_HOME>/LIFEOS/TELOS` just to satisfy old Claude-oriented defaults. The portability risk is in consumers: a daemon can start while secondary Pulse/Atlas modules silently resolve `~/.claude/LIFEOS`. Audit executable modules—not documentation or security fixtures—and parameterize them with `LIFEOS_DIR`, `CLAUDE_CONFIG_DIR`/`HERMES_CONFIG_DIR`, and `LIFEOS_ENV_FILE`.

## Verified checks

With `HOME=<HOME>`, `HERMES_CONFIG_DIR=<HERMES_HOME>`, `LIFEOS_DIR=<HERMES_HOME>/LIFEOS`, and `LIFEOS_ENV_FILE=<HERMES_HOME>/.lifeos/atlas.env`:

- `bun --check` passed for the edited Atlas/Pulse modules.
- `Doctor.ts --json --network` reported Cloudflare `live` and `wrangler whoami OK`.
- the USER index regenerated at the Hermes LifeOS path and found 88 files, including 30 under TELOS.

The remaining `~/.claude` strings are in documentation, macOS templates, security-test fixtures, optional/legacy tools, or modules not yet ported; do not bulk-replace them without classifying execution relevance.