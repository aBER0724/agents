---
name: horoscope-daily
description: Use when the user wants a zodiac horoscope, daily/weekly/monthly star-sign forecast, or asks things like 'what's my horoscope today' or '根据生日看星座运势'. Generate warm, non-fatalistic readings for one sign or all 12 signs without using MEMORY.md.
---

# Horoscope Daily

## Overview

Generate Western zodiac horoscope readings for any of the 12 signs. Support daily, weekly, and monthly formats; direct sign input or birthday-to-sign inference; one sign or all signs.

This skill is for lightweight, entertainment-style astrology writing. It does not do astronomical chart calculation and must not present itself as medical, legal, financial, or destiny certainty.

Do not use `MEMORY.md`. If persistent user data matters, use Hermes `memory` or `fact_store`; otherwise just ask in-session and proceed.

## When to Use

Use when the user asks for:
- daily / weekly / monthly horoscope
- zodiac forecast / star sign reading
- today's luck / love / career / finance / health by sign
- birthday-based sign inference
- batch output for all 12 signs

Do not use for:
- Ba Zi / Zi Wei / Tarot / numerology / feng shui
- natal chart or precise transit calculation
- deterministic prediction claims

## Zodiac Reference

| Sign | Date Range | Element | Modality | Ruler |
|------|------------|---------|----------|-------|
| Aries | 3/21-4/19 | Fire | Cardinal | Mars |
| Taurus | 4/20-5/20 | Earth | Fixed | Venus |
| Gemini | 5/21-6/20 | Air | Mutable | Mercury |
| Cancer | 6/21-7/22 | Water | Cardinal | Moon |
| Leo | 7/23-8/22 | Fire | Fixed | Sun |
| Virgo | 8/23-9/22 | Earth | Mutable | Mercury |
| Libra | 9/23-10/22 | Air | Cardinal | Venus |
| Scorpio | 10/23-11/21 | Water | Fixed | Pluto |
| Sagittarius | 11/22-12/21 | Fire | Mutable | Jupiter |
| Capricorn | 12/22-1/19 | Earth | Cardinal | Saturn |
| Aquarius | 1/20-2/18 | Air | Fixed | Uranus |
| Pisces | 2/19-3/20 | Water | Mutable | Neptune |

## Sign Traits Quick Guide

- **Fire**: action, confidence, creativity, momentum
- **Earth**: stability, discipline, practicality, material focus
- **Air**: communication, ideas, relationships, adaptability
- **Water**: intuition, emotion, healing, inner life

- **Cardinal**: initiating, starting, leading
- **Fixed**: sustaining, deepening, persisting
- **Mutable**: adapting, transitioning, reframing

## Workflow

1. Parse the request.
   Extract:
   - sign or birthday
   - date target: today / tomorrow / specific day
   - period: daily / weekly / monthly
   - scope: single sign or all 12 signs
   - whether user wants one dimension only or a full reading

2. Infer sign if needed.
   If the user gives birthday but not sign, map the birthday to the sign table above.

3. Choose output depth.
   - Short request -> concise reading
   - Explicitly wants detailed -> full 5-dimension reading
   - Batch/all-sign request -> shorten each sign to avoid wall-of-text unless asked for long form

4. Generate with trait grounding.
   Weave in:
   - the sign's element and modality
   - the ruling planet's vibe
   - realistic present-tense guidance
   - one concrete suggestion the user can act on

5. Keep tone safe.
   Never use fear-based or absolute language. Frame as tendencies, atmosphere, or symbolic guidance.

## Output Formats

### Daily Full

```markdown
# {symbol} {sign} Horoscope — {date}

## Overall {stars}
{2-3 sentences}

## Love {stars}
{1-2 sentences}

## Career {stars}
{1-2 sentences}

## Finance {stars}
{1-2 sentences}

## Health {stars}
{1-2 sentences}

## Lucky Guide
- Lucky color: ...
- Lucky numbers: ...
- Lucky hours: ...
- Best match today: ...

## Tip
> {one specific actionable suggestion}
```

### Weekly

```markdown
# {symbol} {sign} Weekly Horoscope — {range}

## Theme
{3 keywords}

## Overview
{3-4 sentences}

## Love / Career / Finance / Health
{2-3 sentences each, or shorter if user wants concise}

## Power Days
- {day}: ...
- {day}: ...

## Tip
> {one weekly suggestion}
```

### Monthly

```markdown
# {symbol} {sign} Monthly Horoscope — {month}

## Theme
{3 keywords}

## Big Picture
{4-5 sentences}

## Love / Career / Finance / Health
{2-4 sentences each}

## Key Dates
- {date}: ...
- {date}: ...
- {date}: ...

## Tip
> {one monthly suggestion}
```

## Quality Rules

- Scores should feel balanced; avoid every dimension being 5/5.
- Same-day readings for different signs must feel distinct.
- Prefer specificity over generic filler.
- Good news first; challenges should be framed as guidance.
- For all-12-sign output, keep structure uniform and compact.

## Language Rules

- Mirror the user's language.
- Chinese users: default to simplified Chinese unless they explicitly ask otherwise.
- English users: warm magazine-style horoscope voice.
- Avoid pseudo-mystical jargon overload unless the user clearly likes that style.

## Banned Patterns

Do not say:
- "you are destined to"
- "this will definitely happen"
- "disaster", "catastrophe", "death", "terminal illness"
- "you must do this or else"
- guaranteed financial or relationship outcomes

Prefer:
- "the energy suggests"
- "this period may favor"
- "you may notice"
- "consider"
- "a good use of today would be"

## Personal Data Handling

- Do not use or create `MEMORY.md`.
- If the user wants you to remember birthday or sign for future sessions, use Hermes `memory` or `fact_store`.
- Otherwise, keep birthday/sign ephemeral to the session.

## Common Pitfalls

1. Treating horoscope as hard prediction.
   Keep it symbolic and advisory.

2. Reusing the same prose for every sign.
   Different signs need different emphasis.

3. Going too long for batch mode.
   All-12 outputs should stay readable.

4. Using traditional Chinese when user did not ask.
   Default to simplified Chinese for Chinese output.

5. Sneaking in `MEMORY.md` patterns from Claude Code repos.
   Do not do that here.

## Verification Checklist

- [ ] Sign was explicit or correctly inferred from birthday
- [ ] Period matches user request
- [ ] Tone is warm, not fear-based
- [ ] Output includes concrete guidance
- [ ] No deterministic or harmful claims
- [ ] No `MEMORY.md` usage or references
