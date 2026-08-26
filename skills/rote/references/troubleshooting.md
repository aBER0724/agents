# Rote Backend Troubleshooting

## Health Check

Before writing memos (especially from cron), verify backend reachability:

```bash
curl -s -o /dev/null -w "%{http_code}" https://rote-backend.aberrrrrrr.space/v2/api/notes/public?limit=1
```

- `200` = healthy
- `530` = Cloudflare Tunnel down (origin unreachable)
- `404` = backend running but route wrong
- `502`/`504` = backend process crashed or overloaded

## Cloudflare Tunnel Error 1033

Symptom: browser shows "Error 1033 — Argo Tunnel error" or API returns `530`.

Meaning: the `cloudflared` daemon on the Rote backend server is not running or has lost its Cloudflare connection.

**The Rote backend is NOT hosted on the Hermes server.** It runs on a separate machine behind a Cloudflare Tunnel (`rote-backend.aberrrrrrr.space`).

Fix (on the hosting server):
1. Check process: `ps aux | grep cloudflared`
2. Restart: `systemctl restart cloudflared` (or however it was originally started)
3. Verify the Rote backend process itself is also running
4. Re-test: `curl -s -o /dev/null -w "%{http_code}" https://rote-backend.aberrrrrrr.space/v2/api/notes/public?limit=1`

If you don't have access to the hosting server, tell the user the backend is down and they need to restart `cloudflared` there.

## Cron Failure: Distinguish API vs Backend

When a Rote cron job fails with `non_retryable_client_error`:
- Check `request_dump` — if only 2 messages (developer + user), the LLM API itself failed (504/timeout), not the Rote backend
- If the LLM ran but tool calls failed, then check Rote backend health

Don't conflate "model API timeout" with "Rote backend down". They're separate failure modes.
