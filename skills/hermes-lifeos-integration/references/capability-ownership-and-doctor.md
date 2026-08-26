# LifeOS optional capability ownership and Doctor interpretation

## Ownership matrix

| Capability | Primary owner/substrate | Hermes replacement boundary |
|---|---|---|
| Local gateway, tools, MCP, memory, approvals, messaging, Cron | Hermes | Keep Hermes as the only execution harness; do not add a second gateway or scheduler implicitly. |
| TELOS, ISA, Algorithm, USER-tree structure | LifeOS | Safe to use as the personal-context layer. |
| Arbol Actions/Pipelines/Flows | Cloudflare Workers | Hermes Cron + local scripts replace simple low-frequency local jobs; not always-on Workers, queues, webhooks, edge execution, or globally distributed services. |
| Arbol outside-in security scan | Cloud/remote observer | Complementary to Hermes local tool/file safety; not a substitute. |
| Atlas Cloudflare/GitHub asset graph | LifeOS local graph fed by provider APIs | Hermes has no native equivalent; optional, not Core. |
| LifeOS Work System | GitHub Issues via `gh` | Hermes GitHub tools handle individual operations, but do not replace automatic work capture, sweeps, commitments, TASKLIST regeneration, and Pulse Work rendering without separate integration. |

## `gh`

LifeOS uses `gh` for the Work System: private GitHub repo system-of-record access, work capture, work/commitment sweeps, TASKLIST regeneration, Pulse Work data, and issue claim/update flows. The binary being installed only proves the local executable exists. `gh auth status` separately verifies login. Some shipped PR checks use `GITHUB_TOKEN` directly, which is a separate credential path.

## Cloudflare credential distinction

LifeOS's Cloudflare capability means Wrangler/API access for Arbol scheduled cloud flows, Worker deploys, and Atlas Cloudflare collection (zones, DNS, Workers, routes, KV, R2, D1, bindings). It expects `CLOUDFLARE_API_TOKEN` and can run `bunx wrangler whoami` for network verification.

Use least privilege for Arbol-Deploy: grant only the resource classes the actual deployment uses (typically Workers Scripts Read/Edit, plus KV/R2/D1/Pages Read/Edit when those services are part of the deployment). `Workers Routes` is a Zone permission, not an Account/Developer Platform permission; it may not appear until Zone Resources are in scope. If the UI does not expose it, do not compensate by adding unrelated DNS Write or Zero Trust Edit. Add Zone/Workers Routes permissions only when the deployment actually creates or changes zone routes.

Use account-owned token verification correctly: `GET /user/tokens/verify` may return 401 for an otherwise usable account token. Prefer `wrangler whoami` or an account-scoped endpoint such as `GET /accounts/<account_id>`, then exercise the exact workload endpoints. Keep separate mode-600 files for Atlas read-only and Arbol deployment credentials; do not place either in Hermes's main config or conflate them with `CLOUDFLARE_TUNNEL_TOKEN`. If a live token is sent in chat, treat it as exposed and recommend rotation after verification.

Wrangler path compatibility: do not assume `bunx` exists when Bun is installed. Select `wrangler`, then `bunx`, then `bun x wrangler`. Use a `LIFEOS_ENV_FILE` override to give Atlas/Doctor a scoped secret file without editing Hermes config or env.

`CLOUDFLARE_TUNNEL_TOKEN` is a different credential type: it authorizes a Cloudflare Tunnel used to publish or connect local services. It does not substitute for `CLOUDFLARE_API_TOKEN` in Wrangler/API collectors.

## Safe verification order

1. Identify the requested workload: Work System, Arbol cloud execution, Atlas inventory, or none.
2. Check the executable/PATH.
3. Check only credential-key presence, file permissions, and intended source; never print values.
4. Run a redacted auth/status probe if requested and safe.
5. Distinguish tool-present, authenticated, API-token-present, wrong-token-type, and unavailable.
6. Do not configure optional credentials or integrations solely to make Doctor green.

Never mine historical session transcripts or token-shaped strings for credentials. Use only an active, explicitly intended secret source.
