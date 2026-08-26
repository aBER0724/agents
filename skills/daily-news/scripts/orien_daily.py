#!/usr/bin/env python3
"""
Orien Daily - Multi-source news fetcher
Fetches from 13 sources, filters for AI/Programming/Japan topics.
Outputs JSON (--raw) for cron agent processing.

Sources:
  AI:      HN, TechCrunch, Ars Technica, The Verge (AI), MIT Tech Review, Google AI Blog, HuggingFace Blog
  编程:    HN, Lobsters, Dev.to, InfoQ
  日本:    Yahoo Japan (4 categories), NHK, Japan Times

Usage:
  python3 orien_daily_fetch.py --raw     # JSON to stdout (cron mode)
"""
import json
import urllib.request
import re
import os
import sys
from datetime import datetime, timezone, timedelta
from html import unescape as html_unescape

JST = timezone(timedelta(hours=9))

AI_KW = ['ai', 'llm', 'gpt', 'claude', 'gemini', 'openai', 'anthropic', 'deepseek',
         'machine learning', 'neural', 'transformer', 'chatgpt', 'agi', 'copilot',
         'diffusion', 'reasoning', 'chatbot', 'model', 'nlp', 'artificial intelligence',
         'generative', 'stable diffusion', 'midjourney', 'whisper', 'ollama',
         'hugging face', 'langchain', 'rag', 'mcp', 'sora', 'perplexity',
         'deepmind', 'mistral', 'llama', 'phi-', 'grok', 'sora']
PROG_KW = ['python', 'rust', 'linux', 'kernel', 'programming', 'developer', 'open source',
           'github', 'git', 'docker', 'kubernetes', 'web', 'server', 'database', 'compiler',
           'language', 'framework', 'library', 'api', 'debug', 'security', 'vulnerability',
           'devops', 'infrastructure', 'golang', 'swift', 'typescript', 'javascript',
           'memory', 'cpu', 'gpu', 'network', 'cloud', 'aws', 'serverless', 'ci/cd',
           'testing', 'container', 'runtime', 'wasm', 'sre', 'lpe', 'rce', 'postgres',
           'redis', 'macos', 'windows', 'apple', 'microsoft', 'google', 'meta']
JAPAN_KW = ['japan', 'japanese', 'tokyo', 'osaka', 'yen', 'nippon',
            'sony', 'nintendo', 'toyota', 'softbank', 'line', 'rakuten', 'fujitsu']

# Sources that are pre-filtered to specific topics — auto-tag all items from these
AI_SOURCES = {'TheVerge', 'MITTR', 'HuggingFace', 'GoogleAI'}
PROG_SOURCES = {'Lobsters', 'Dev.to', 'InfoQ'}
JAPAN_SOURCES = {'NHK', 'YahooJP', 'YahooIT', 'YahooWorld', 'YahooSci', 'JapanTimes'}


def fetch_url(url, timeout=15):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    })
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        return resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return ""


def classify(title, desc='', source=''):
    t = (title + ' ' + desc).lower()
    tags = []
    if any(k in t for k in AI_KW) or source in AI_SOURCES:
        tags.append('AI')
    if any(k in t for k in PROG_KW) or source in PROG_SOURCES:
        tags.append('编程')
    if any(k in t for k in JAPAN_KW) or source in JAPAN_SOURCES:
        tags.append('日本')
    return tags


def fetch_hn(limit=50):
    stories = []
    try:
        data = fetch_url("https://hacker-news.firebaseio.com/v0/topstories.json")
        ids = json.loads(data)[:limit]
        for sid in ids[:30]:
            try:
                item_data = fetch_url(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json", timeout=5)
                if not item_data:
                    continue
                item = json.loads(item_data)
                if not item or item.get('type') != 'story' or not item.get('url'):
                    continue
                title = item.get('title', '')
                tags = classify(title, source='HN')
                score = item.get('score', 0)
                if tags and (score >= 50 or '日本' in tags):
                    stories.append({
                        'tags': tags, 'score': score,
                        'title': title, 'url': item.get('url', ''),
                        'comments': item.get('descendants', 0),
                        'source': 'HN',
                        'desc': ''
                    })
            except Exception:
                continue
    except Exception as e:
        print(f"HN fetch error: {e}", file=sys.stderr)
    return stories


def fetch_rss(url, source_name, limit=20):
    stories = []
    try:
        data = fetch_url(url)
        if not data:
            return stories
        # Try Atom entries first, then RSS items
        items = re.findall(r'<entry>(.*?)</entry>', data, re.DOTALL)
        if not items:
            items = re.findall(r'<item>(.*?)</item>', data, re.DOTALL)
        for item in items[:limit]:
            title_m = re.search(r'<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', item, re.DOTALL)
            link_m = re.search(r'<link[^>]*href="([^"]*)"', item) or re.search(r'<link>(.*?)</link>', item, re.DOTALL)
            desc_m = (re.search(r'<content[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</content>', item, re.DOTALL) or
                      re.search(r'<summary[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</summary>', item, re.DOTALL) or
                      re.search(r'<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>', item, re.DOTALL))

            if not title_m or not link_m:
                continue
            title = html_unescape(title_m.group(1).strip())
            link = link_m.group(1).strip()
            if not link:
                continue
            desc = html_unescape(desc_m.group(1).strip()) if desc_m else ''
            desc = re.sub(r'<[^>]+>', '', desc)[:300]

            tags = classify(title, desc, source=source_name)
            if tags:
                stories.append({
                    'tags': tags, 'score': 0, 'title': title,
                    'url': link, 'comments': 0, 'source': source_name,
                    'comment_url': '', 'desc': desc
                })
    except Exception as e:
        print(f"{source_name} RSS error: {e}", file=sys.stderr)
    return stories


def fetch_yahoo_japan(limit=10):
    stories = []
    for category, label in [('domestic', 'YahooJP'), ('it', 'YahooIT'), ('world', 'YahooWorld'), ('science', 'YahooSci')]:
        try:
            data = fetch_url(f'https://news.yahoo.co.jp/rss/categories/{category}.xml')
            items = re.findall(r'<item>(.*?)</item>', data, re.DOTALL)
            for item in items[:6]:
                title_m = re.search(r'<title>(.*?)</title>', item, re.DOTALL)
                link_m = re.search(r'<link>(.*?)</link>', item, re.DOTALL)
                desc_m = re.search(r'<description>(.*?)</description>', item, re.DOTALL)
                if not title_m or not link_m:
                    continue
                title = html_unescape(title_m.group(1).strip())
                link = link_m.group(1).strip()
                desc = html_unescape(desc_m.group(1).strip()) if desc_m else ''
                desc = re.sub(r'<[^>]+>', '', desc)[:200]
                title = re.sub(r'（[^）]+）$', '', title)
                title = re.sub(r'\([^)]+\)$', '', title)
                stories.append({
                    'tags': ['日本'], 'score': 0, 'title': title,
                    'url': link, 'comments': 0, 'source': label,
                    'comment_url': '', 'desc': desc
                })
        except Exception as e:
            print(f"Yahoo Japan {category} error: {e}", file=sys.stderr)
    seen = set()
    unique = []
    for s in stories:
        if s['url'] not in seen:
            seen.add(s['url'])
            unique.append(s)
    return unique[:limit]


def fetch_nhk(limit=5):
    stories = []
    try:
        data = fetch_url("https://www3.nhk.or.jp/rss/news/cat0.xml")
        items = re.findall(r'<item>(.*?)</item>', data, re.DOTALL)
        for item in items[:limit]:
            title_m = re.search(r'<title>(.*?)</title>', item, re.DOTALL)
            link_m = re.search(r'<link>(.*?)</link>', item, re.DOTALL)
            desc_m = re.search(r'<description>(.*?)</description>', item, re.DOTALL)
            if title_m and link_m:
                title = title_m.group(1).strip()
                desc = desc_m.group(1).strip() if desc_m else ''
                desc = re.sub(r'<[^>]+>', '', desc)[:200]
                stories.append({
                    'tags': ['日本'], 'score': 0, 'title': title,
                    'url': link_m.group(1).strip(),
                    'comments': 0, 'source': 'NHK', 'comment_url': '',
                    'desc': desc
                })
    except Exception as e:
        print(f"NHK fetch error: {e}", file=sys.stderr)
    return stories


def main():
    all_stories = []

    # --- Core sources ---
    all_stories.extend(fetch_hn())
    all_stories.extend(fetch_rss("https://techcrunch.com/feed/", "TechCrunch"))
    all_stories.extend(fetch_rss("https://feeds.arstechnica.com/arstechnica/index", "Ars"))
    all_stories.extend(fetch_yahoo_japan(10))
    all_stories.extend(fetch_nhk(5))

    # --- AI-focused sources ---
    all_stories.extend(fetch_rss("https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "TheVerge"))
    all_stories.extend(fetch_rss("https://www.technologyreview.com/feed/", "MITTR"))
    all_stories.extend(fetch_rss("https://blog.google/technology/ai/rss/", "GoogleAI"))
    all_stories.extend(fetch_rss("https://huggingface.co/blog/feed.xml", "HuggingFace"))

    # --- Programming sources ---
    all_stories.extend(fetch_rss("https://lobste.rs/rss", "Lobsters"))
    all_stories.extend(fetch_rss("https://dev.to/feed", "Dev.to"))
    all_stories.extend(fetch_rss("https://www.infoq.com/feed", "InfoQ"))

    # --- Japan sources ---
    all_stories.extend(fetch_rss("https://www.japantimes.co.jp/feed/", "JapanTimes"))

    # Sort by score, deduplicate
    all_stories.sort(key=lambda x: x.get('score', 0), reverse=True)
    seen = set()
    unique = []
    for s in all_stories:
        if s['url'] not in seen:
            seen.add(s['url'])
            unique.append(s)

    print(json.dumps(unique, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()