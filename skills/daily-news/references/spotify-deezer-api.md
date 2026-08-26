# Spotify & Deezer API Notes

## Spotify Web API — Primary (OAuth user-level token)

### Auth completed (2026-05-10)
- Client ID: `431d0bb3729440598d5827b1f34f16c0`
- Client Secret: `74a2c1f49ae14a1c961d35c03f7e77f9`
- **Redirect URI: `http://127.0.0.1:43827`** (bare address, NO path suffix)
- Auth method: PKCE (Authorization Code + S256 code_challenge)
- Token file: `<HOME>/spotify_tokens.json` (access_token + refresh_token)
- Spotify user: aBER (ID: 31rze7lacz6tcxaw2rrfcbsiudfi)
- **Token refresh**: POST `accounts.spotify.com/api/token` with `grant_type=refresh_token` + `client_id` only — NO client_secret needed (PKCE flow)

### ⚠️ redirect_uri pitfall
Spotify dashboard must register the exact redirect URI. Including a path like `/spotify/callback` when the dashboard only has `http://127.0.0.1:43827` causes `redirect_uri: Not matching configuration`. Always check dashboard settings first.

### PKCE refresh (Python, no external deps)
```python
import urllib.request, urllib.parse, json

data = urllib.parse.urlencode({
    "client_id": "431d0bb3729440598d5827b1f34f16c0",
    "grant_type": "refresh_token",
    "refresh_token": tokens["refresh_token"],
}).encode()
req = urllib.request.Request("https://accounts.spotify.com/api/token", data=data)
resp = urllib.request.urlopen(req, timeout=15)
result = json.loads(resp.read().decode())
# result["access_token"] — new access token
# result.get("refresh_token", old_refresh_token) — may or may not change
```

### Search API
```python
headers = {"Authorization": f"Bearer {access_token}"}
url = f"https://api.spotify.com/v1/search?q={urllib.parse.quote(query)}&type=track&limit=20"
```
Returns: `tracks.items[].id, name, artists[0].name, album.name, album.images[0].url (640px), duration_ms`

### 403 on server IP
Direct API calls from server IP (23.81.118.56) to `api.spotify.com` ARE blocked when NOT using the user-level OAuth token. The user-level OAuth token bypasses this restriction — searches work fine with Bearer token from PKCE flow.

## Deezer API (DEPRECATED — no longer used)

Previously used for search + cover art. Replaced entirely by Spotify Web API.

- Still works without auth: `https://api.deezer.com/search?q=...&limit=10`
- Returns: title, artist.name, album.title, album.cover_xl (1000px), id, isrc
- **Do NOT use Deezer links in Telegram messages** (aBER confirmed: can't play directly)

## Telegram sendPhoto — Two-message pattern (current)

1. `sendPhoto` — cover image + plain text caption (caption has char limit 1024, HTML `<a href>` unreliable in captions)
2. `sendMessage` — HTML text with `<a href="...">Spotify</a>` clickable link + `disable_web_page_preview: true`

Caption (plain text in photo):
```
🎵 Title — Artist
专辑：Album

DJ intro text

🔗 Spotify · #推歌 #标签
```

Text message (HTML with clickable link):
```html
🎵 <b>Title</b> — Artist
专辑：Album · 8:10

DJ intro text

🔗 <a href="https://open.spotify.com/track/XXX">Spotify</a> · #推歌 #标签
```