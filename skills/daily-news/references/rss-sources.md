# Orien Daily RSS Data Sources — Validation Log

Tested 2025-05-09. All URLs returning HTTP 200 with valid XML/Atom.

## Active Sources (13)

| Source | URL | Format | Topic | Notes |
|--------|-----|--------|-------|-------|
| Hacker News | `https://hacker-news.firebaseio.com/v0/topstories.json` + item API | JSON | AI/编程/日本 | Score threshold ≥30; all items output, LLM curates |
| TechCrunch | `https://techcrunch.com/feed/` | RSS | AI/科技 | Good coverage of AI+startup |
| Ars Technica | `https://feeds.arstechnica.com/arstechnica/index` | RSS | 科技 | Deep analysis, Japan-related stories |
| The Verge (AI) | `https://www.theverge.com/rss/ai-artificial-intelligence/index.xml` | **Atom** | AI | `<entry>` format, not `<item>`; auto-tagged as AI |
| MIT Tech Review | `https://www.technologyreview.com/feed/` | RSS | AI/科技 | Good depth |
| Google AI Blog | `https://blog.google/technology/ai/rss/` | RSS | AI | Auto-tagged as AI; ⚠️ `/ai//rss/` is 404, must use `/technology/ai/rss/` |
| HuggingFace Blog | `https://huggingface.co/blog/feed.xml` | RSS | AI/ML | Auto-tagged as AI |
| Lobsters | `https://lobste.rs/rss` | RSS | 编程 | More curated than HN, sys/low-level focus; auto-tagged as 编程 |
| Dev.to | `https://dev.to/feed` | RSS | 编程 | Practical tutorials; auto-tagged as 编程 |
| InfoQ | `https://www.infoq.com/feed` | RSS | 编程/架构 | Architecture & engineering depth; auto-tagged as 编程 |
| Yahoo Japan | `https://news.yahoo.co.jp/rss/categories/{domestic,it,world,science}.xml` | RSS | 日本 | 4 categories, auto-tagged as 日本; source labels: YahooJP/YahooIT/YahooWorld/YahooSci |
| NHK | `https://www3.nhk.or.jp/rss/news/cat0.xml` | RSS | 日本 | Official Japanese news; auto-tagged as 日本 |
| Japan Times | `https://www.japantimes.co.jp/feed/` | RSS | 日本 | English Japanese newspaper; auto-tagged as 日本 |

## Failed / Removed Sources

| Source | Attempted URL | Status | Reason |
|--------|--------------|--------|--------|
| Japan Today | `https://www.japantoday.com/feed/` | 404 | No public RSS feed |
| Japan Today | `https://www.japantoday.com/rss.xml` | 404 | No public RSS feed |
| Nippon.com | `https://www.nippon.com/en/rss/` | 404 | No public RSS feed |
| Nippon.com | `https://www.nippon.com/en/rss/topnews.xml` | 404 | No public RSS feed |
| Google AI Blog (wrong) | `https://blog.google/ai//rss/` | 404 | Double-slash path doesn't exist |
| DeepMind Blog | — | N/A | No RSS feed available |

## Source Auto-Tagging

The `classify()` function takes a `source` parameter. Sources in `AI_SOURCES`, `PROG_SOURCES`, or `JAPAN_SOURCES` have ALL their items tagged automatically, regardless of keyword match. This ensures AI-specific feeds (The Verge AI, MITTR, etc.) don't miss items that lack obvious AI keywords in their titles.

```python
AI_SOURCES = {'TheVerge', 'MITTR', 'HuggingFace', 'GoogleAI'}
PROG_SOURCES = {'Lobsters', 'Dev.to', 'InfoQ'}
JAPAN_SOURCES = {'NHK', 'YahooJP', 'YahooIT', 'YahooWorld', 'YahooSci', 'JapanTimes'}
```

## Atom vs RSS

`fetch_rss()` now handles both formats:
- Atom feeds use `<entry>` + `<link href="..."/>` + `<content>` or `<summary>`
- RSS feeds use `<item>` + `<link>...</link>` + `<description>`

The function tries `<entry>` first, falls back to `<item>`. For links, tries `href` attribute first (Atom), then `<link>` element (RSS).