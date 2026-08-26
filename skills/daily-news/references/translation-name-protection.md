# SNS Monitor — Name Protection for Translation

## Overview
`monitor.py` includes `_protect_names()` and `_restore_names()` functions that prevent Google Translate from mangling idol names and brand names when auto-translating post captions (e.g. YEJI → 野鸡, ITZY → ITZY保持但可能被拆乱).

## `_PROTECTED_NAMES` dict (in monitor.py)
```python
_PROTECTED_NAMES = {
    "YEJI": "YEJI", "RYUJIN": "RYUJIN", "LIA": "LIA",
    "YUNA": "YUNA", "CHAERYEONG": "CHAERYEONG", "ITZY": "ITZY",
    "MIDZY": "MIDZY", "加藤小夏": "加藤小夏", "小夏": "小夏",
    "Konatsu": "Konatsu", "Spotify": "Spotify",
}
```

To add new names, add entries to this dict in both:
- `<HOME>/konatsu-monitor/monitor.py`
- `<HERMES_SCRIPTS>/monitor.py` (must stay in sync)

## Flow
1. `_format_post_text()` strips hashtags from body, then calls `_needs_translation(body)`
2. If translation needed, calls `_protect_names(body)` → replaces names with `__NAME_0__` etc.
3. `_translate_to_chinese(protected_text)` → Google Translate
4. `_restore_names(translated, placeholders)` → restores original names
5. Reassembles: body (truncated) + `\n\n` + translation + ` ` + hashtags

## Why not just post-process?
Google Translate translates names contextually — YEJI in Korean context becomes 野鸡 (wild chicken), which is wrong and embarrassing. Pre-protection with unique placeholders ensures names survive translation intact.