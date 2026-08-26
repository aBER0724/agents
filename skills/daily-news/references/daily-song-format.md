# Daily Song DJ — Format, Tags, and Verification

## Format Template

```
<b>🎵 Song Name — Artist Name</b>

2-4 paragraphs of DJ-style commentary in Chinese (can mix in English/Japanese terms):
- Creation backstory, sampling origins, recording anecdotes
- Why it stands out in its genre
- What mood/scene it fits
- Casual, opinionated tone — not encyclopedic

🎧 https://open.spotify.com/track/XXXXXXXXX
#Music #Lo-fi #HipHop #Jazz
```

## Tag Pool by Genre

Select 3-5 tags matching the actual style of the song:

| Genre Examples | Suggested Tags |
|---|---|
| Lo-fi / Chill | #Music #Lo-fi #HipHop #Jazz #Chill |
| Post-rock | #Music #PostRock #Ambient #Shoegaze |
| Electronic | #Music #Electronic #Synthwave #IDM |
| City Pop | #Music #CityPop #Japanese #Retro |
| Jazz | #Music #Jazz #Bebop #Swing |
| Classical | #Music #Classical #Piano #Contemporary |
| Indie | #Music #Indie #Alternative #Rock |
| Soul/R&B | #Music #Soul #R&B #Funk |
| Math Rock | #Music #MathRock #Progressive #Instrumental |
| Ambient | #Music #Ambient #Drone #Atmospheric |

## Style Rotation Rules

Never repeat the same genre on consecutive days. Rotate through the full pool:
电子 → 后摇 → Lo-fi → 爵士 → 古典 → 民谣 → 独立 → 日系City Pop → 合成器波 → 新灵魂 → R&B → 世界音乐 → 氛围 → 另类摇滚 → Math Rock

## Spotify Link Verification (CRITICAL)

**NEVER fabricate Spotify track IDs.** This caused a broken link that the user reported.

1. Use `spotify_search` tool to find the actual track
2. Get the `uri` field from search results (format: `spotify:track:XXXXXXXXX`)
3. Convert to URL: `https://open.spotify.com/track/XXXXXXXXX`
4. The following methods DO NOT WORK for verification:
   - Spotify oembed API (`/oembed?url=...`) — returns empty for most tracks
   - Spotify embed page (`/embed/track/...`) — JS-rendered, returns "Page not found"
   - Guessing track IDs — IDs are base62, you cannot derive them

## MusicBot-Go (Future)

aBER plans to self-host MusicBot-Go (https://github.com/liuran001/MusicBot-Go) for direct audio file delivery to the channel. This would replace Spotify links with playable Telegram voice bubbles. Key details:

- Docker deployable (image: `ghcr.io/liuran001/musicbot-go:latest`)
- Supports: 网易云, QQ音乐, B站, 酷狗, 汽水
- Not every platform needs cookies: 网易云 standard quality works without, 酷狗 uses QR login
- Not yet operational — Spotify links are the interim solution