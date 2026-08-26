# Trakt viewing-history integration for LifeOS

Use when aBER wants LifeOS to capture movie/TV viewing history without relying on manual Showly export.

## Working method verified in session

1. Treat Showly manual export as a fallback only. aBER said manual export is not sustainable because it requires remembering to update it.
2. Public Trakt profile pages may open in a browser but render little/no useful history in static HTML when not logged in.
3. Direct Trakt API calls without a `trakt-api-key` return `403 Forbidden` for public user history endpoints.
4. Showly is open source (`trakt/showly`) and uses Trakt public user endpoints with an application client id. The public Android APK/source can reveal a public Client ID and OAuth callback such as `showly2://trakt`.
5. With a public application Client ID, read public user endpoints without user passwords, cookies, access tokens, refresh tokens, or client secrets:
   - `GET https://api.trakt.tv/users/<username>/stats`
   - `GET https://api.trakt.tv/users/<username>/watched/movies`
   - `GET https://api.trakt.tv/users/<username>/watched/shows`
   - `GET https://api.trakt.tv/users/<username>/history?limit=100&page=N`
   - `GET https://api.trakt.tv/users/<username>/ratings/all`
6. Required headers:
   - `trakt-api-version: 2`
   - `trakt-api-key: <public app client id>`
   - `User-Agent: LifeOS-Trakt-Public-Sync/0.1` or similar

## Safety / privacy boundary

- Do not ask aBER for Trakt password, cookies, access tokens, refresh tokens, or client secret for this workflow.
- Do not store a client secret.
- A public Client ID is not a user secret, but avoid printing it repeatedly in user-facing messages.
- Only use public user endpoints unless aBER explicitly authorizes a private OAuth flow.
- If public endpoints stop working, fall back to Showly backup/export import rather than scraping private pages.

## LifeOS write locations used

- Raw/summarized data: `USER/DATA/trakt/`
- Rhythm/current context: `USER/TELOS/CURRENT_STATE/RHYTHMS.md`
- Creative/leisure context: `USER/TELOS/CURRENT_STATE/CREATIVE.md`
- Source registry: `USER/FEED.md`

## Example result shape

Store a compact `latest.json` containing:

- generated time and source
- username
- stats from `/users/<username>/stats`
- derived counts: watched movies, watched shows, fetched history, ratings, estimated hours
- top shows by plays
- recent movies
- latest history items

Schedule a low-frequency local cron if needed; daily is enough for viewing history.