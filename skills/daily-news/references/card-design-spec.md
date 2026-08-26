# Orien Daily Header Card — Design Spec

## Layout (1200x630 canvas)

4-level visual hierarchy: brand > date > meta > keywords.
Margins 90px sides, keywords section at bottom with auto-wrap.

```
┌────────────────────────────────────────────────────────────┐
│ ISSUE #002                                    @OrienDaily  │  Meta: 24pt, accent/dim
│                                                            │
│                                                            │
│ Orien                                   MAY 2026           │  Brand: 140pt LXGW-Medium
│                                          ──────            │  Date: 240pt Inter-Black
│ DAILY  [朝刊]                              11              │  Day: 36pt + 32pt accent
│                                            MONDAY          │
│ FOCUS                                                      │  Label: 20pt dim
│ Switch涨价 • Musk诉Altman • AI伦理                        │  Keywords: 44pt, auto-wrap
│ 硬件认识 • 日本語N1                                         │  (2 lines max, truncate + …)
└────────────────────────────────────────────────────────────┘
```

**No divider line** — keywords section starts directly below date area.

**Margins**: L=90, R=90, T=70
**Border**: 1px, 20px inset

## Current Layout Coordinates (2026-05-11)

| Element            | Position              | Font               | Size | Color  |
|--------------------|-----------------------|--------------------|------|--------|
| `ISSUE #NNN`       | (L_MARGIN, 70)        | InterDisplay-Bold  | 24   | accent |
| `@OrienDaily`      | right-aligned, 70     | InterDisplay-Bold  | 24   | dim    |
| `Orien`            | (L_MARGIN-5, 130)     | LXGWWenKai-Medium | 140  | text   |
| `DAILY`            | (L_MARGIN, 315)       | InterDisplay-Black | 64  | accent |
| edition badge       | after DAILY, 315+18   | LXGWWenKai-Medium | 30   | text   |
| `MAY 2026`         | right-aligned, 140    | InterDisplay-Bold  | 36   | dim    |
| Day number          | right-aligned, 170    | InterDisplay-Black | 240 | text   |
| `MONDAY`            | right-aligned, 425    | Inter-Medium       | 32   | accent |
| `FOCUS`/`RECAP`    | (L_MARGIN, bottom-anchored) | Inter-Bold         | 20   | dim    |
| Keywords            | (L_MARGIN, bottom-anchored) | LXGWWenKai-Medium | 44   | text   |

**Bottom-anchored positioning**: FOCUS label and keyword block are anchored from the bottom (end_y=585). For 1-line keywords, the block sits lower (centered in the bottom area). For 2-line keywords, the block shifts up by one line_height (54px). This prevents 1-line keywords from floating too high.

## Keyword Auto-Wrap Logic

Keywords are split by ` • ` separator. The algorithm:
1. Try to fit next keyword on current line (within L_MARGIN to W-R_MARGIN)
2. If it doesn't fit, start a new line
3. Individual keywords too long for one line are character-truncated with `…`
4. Maximum 2 lines; overflow truncated with `…`
5. Line height: 54px (font 44 + 12px gap)

**Pitfall**: Before implementing auto-wrap, long keywords would overflow the card edge. Always use `kw_font.getlength()` to measure text width, not guess.

## Color Scheme: Catppuccin

### Latte (light - 朝刊)
- BG: #eff1f5 (base)
- TEXT: #4c4f69
- DIM: #6c6f85 (subtext0)
- ACCENT: #8839ef (mauve)
- SURFACE: #ccd0da (surface0)
- BORDER: #bcc0cc (surface1)

### Mocha (dark - 晚刊)
- BG: #1e1e2e (base)
- TEXT: #cdd6f4
- DIM: #a6adc8 (subtext0)
- ACCENT: #cba6f7 (mauve)
- SURFACE: #313244 (surface0)
- BORDER: #45475a (surface1)

## Font Stack

| Element          | Font               | Size | Weight  | Notes                                |
|------------------|--------------------|------|---------|--------------------------------------|
| Brand "Orien"    | LXGWWenKai-Medium  | 140  | Medium  | text color, NOT accent              |
| "DAILY"          | InterDisplay-Black | 64   | Black   | accent color                         |
| Edition badge    | LXGWWenKai-Medium  | 30   | Medium  | inside subtle-colored capsule       |
| Day number       | InterDisplay-Black | 240  | Black   | text color, right-aligned            |
| Month/year       | InterDisplay-Bold  | 36   | Bold    | dim color                            |
| Day name          | Inter-Medium       | 32   | Medium  | accent color                         |
| ISSUE tag        | InterDisplay-Bold  | 24   | Bold    | accent color                         |
| @OrienDaily      | InterDisplay-Bold  | 24   | Bold    | dim color                            |
| FOCUS/RECAP label | Inter-Bold         | 20   | Bold    | dim color                            |
| Keywords         | LXGWWenKai-Medium  | 44   | Medium  | text color, auto-wrap max 2 lines    |

**Pitfall**: LXGWWenKai-Bold.ttf is broken (9 bytes download). Use Medium as substitute for any "bold CJK" need.
**Pitfall**: Python `if name ==` is wrong — must be `if __name__ ==`.

## Font Paths

- Inter Display: `<HERMES_HOME>/fonts/inter/extras/ttf/InterDisplay-{Black,Bold,SemiBold}.ttf`
- Inter: `<HERMES_HOME>/fonts/inter/extras/ttf/Inter-{Regular,Medium,Light}.ttf`
- LXGW WenKai: `<HERMES_HOME>/fonts/lxgw/LXGWWenKai-{Regular,Medium,Light}.ttf`
- Fallback: `/usr/share/fonts/truetype/fonts-japanese-gothic.ttf`

## Issue Number

- Stored in `<HOME>/orien_daily_issue.txt` (plain integer)
- Displayed as `ISSUE #002` (zero-padded 3 digits)
- Incremented each publishing day by cron prompt

## CLI Usage

```bash
python3 <HERMES_SCRIPTS>/orien_daily_card.py [output_path] [edition] [keywords]
# edition: "早" (morning/Latte) or "晚" (evening/Mocha)
# keywords: space-separated, shown at bottom section
# Example:
python3 <HERMES_SCRIPTS>/orien_daily_card.py /tmp/card.png "早" "Switch涨价 · Musk诉Altman · AI伦理"
```

## File Sync

Both copies must be kept in sync:
- `<HERMES_SCRIPTS>/orien_daily_card.py` ← canonical
- `<HOME>/orien_daily_card.py` ← cron workdir copy (`cp` after edits)

## Design Iteration History

aBER iteratively requested larger text across multiple rounds. Key pattern: **small UI text that looks fine at full size becomes unreadable in Telegram's thumbnail preview**. Always optimize for thumbnail display, not full 1200px.

- v1-v7: Progressive size increases, margin tweaks — keywords kept overflowing card edge
- v8 (2026-05-11): Removed divider line per aBER request, moved keywords up. Keywords auto-wrap at 2 lines max with character truncation. Font 44pt (down from 52pt to fit 2 lines within card bounds).
- v9 (2026-05-11): Bottom-anchored keyword positioning (end_y=585). 1-line keywords center lower, 2-line keywords push up. No divider line. FOCUS label y = start_y - 26, keywords start_y calculated from block height.