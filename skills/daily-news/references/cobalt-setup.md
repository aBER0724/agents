# Cobalt Self-Hosted Setup

## Current Status (2026-06-05)
**⚠️ Cobalt is NOT running.** Docker daemon is not started, no container is deployed.
- `curl http://localhost:9666/` → connection refused (HTTP 000)
- `docker ps` → "Cannot connect to the Docker daemon at unix:///var/run/docker.sock"
- `cobalt-app/` directory exists at `<HERMES_HOME>/cobalt-app/` but only contains source code, no running instance

## Architecture Decision: Docker (not bare-metal)
The cobalt-app repo includes `docs/examples/docker-compose.example.yml` with `ghcr.io/imputnet/cobalt:11`.
Docker IS installed (`Docker version 26.1.5`) but the daemon is not running.

### Deployment Steps (when ready)
1. Start Docker daemon: `sudo systemctl start docker`
2. Create docker-compose.yml based on `cobalt-app/docs/examples/docker-compose.example.yml`
3. Key config: port **9000** (cobalt:11 default), NOT 9666
4. Set `COBALT_URL` env var to `http://localhost:9000` for monitor.py

### Port Mismatch (Important!)
- monitor.py defaults to `http://localhost:9666` (`COBALT_URL = os.environ.get("COBALT_URL", "http://localhost:9666")`)
- cobalt:11 Docker image listens on port **9000** by default
- Must set env var `COBALT_URL=http://localhost:9000` OR change the docker port mapping to 9666:9000

## API Compatibility (cobalt:11)
monitor.py's `cobalt_get_media()` API format IS compatible with cobalt:11:
- `POST /` with `{"url": "..."}` → correct
- `Accept: application/json` + `Content-Type: application/json` → correct
- Response statuses `picker`, `redirect`, `tunnel`, `error` → correct

### cobalt:11 New Features (vs older versions)
- Auth support: `Authorization: Api-Key <key>` or `Authorization: Bearer <jwt>`
- Rate limiting via `RateLimit-*` headers
- `POST /session` for JWT token issuance (Turnstile challenge)
- Self-hosted with no auth config = no authentication needed (our use case)

## Docker Compose Template
```yaml
services:
    cobalt:
        image: ghcr.io/imputnet/cobalt:11
        init: true
        read_only: true
        restart: unless-stopped
        container_name: cobalt
        ports:
            - 9000:9000/tcp
        environment:
            API_URL: "http://localhost:9000/"
```
Add `watchtower` service for auto-updates if desired (see example in repo).

## Cron Integration (unchanged)
The SNS monitor checks cobalt health before running:
```
First: curl http://localhost:{COBALT_URL_PORT}/ to verify cobalt is up
If down: log warning, skip Instagram monitoring (non-fatal)
If up: proceed normally
```

## Troubleshooting
- **Connection refused**: Docker daemon not running → `sudo systemctl start docker`
- **Port mismatch**: monitor.py expects 9666, cobalt:11 serves on 9000 → set `COBALT_URL` env var
- **Node version (bare-metal path)**: cobalt needs Node 22+ — but prefer Docker over bare-metal
- **API format errors**: cobalt:11 API is backward-compatible with monitor.py's implementation

## Key Limitations
- cobalt cannot change video codec from VP9 to H264 — it is only a download proxy
- `error.api.link.unsupported` for profile URLs — only individual post URLs work
- `error.api.fetch.empty` for some Instagram Reel URLs — fall back to `gallery-dl --cookies`
- Public cobalt API (api.cobalt.tools) requires JWT auth since v7 — self-host or use community instances