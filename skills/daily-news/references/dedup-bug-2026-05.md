# 去重 Bug：先截取再过滤导致新文章永远不发送

**日期**: 2026-05-10
**症状**: Cron 每 30 分钟触发，但频道一直没有新新闻推送。脚本输出 `Skipped 8 already-sent stories / Sent 0/8 stories`。

## 根因

`orien_daily_fetch.py` 的 `--send` 模式流程：

```python
# 错误写法 — 先取 top 8 再过滤
selected = stories[:MAX_STORIES]   #stories 按 interleave 排列，前排稳定
# → 8 个坑位被同一批旧文章占满 → 全部 skip → sent=0
```

`collect_all_stories()` 的 interleaved 排序是**稳定的**——HN 高分（score ≥ 200）文章和 RSS feed 头条位置固定。一旦这 8 条被标记为已发送，它们永远占据前 8 的位置，新文章排在后面永远进不了 `selected`。

## 修复

```python
# 正确写法 — 先过滤已发送，再取 top N
fresh = [s for s in stories if s['url'] not in sent_ids]
selected = fresh[:MAX_STORIES]
```

修复后立刻发出了 8 条新文章（NHK、Yahoo Japan、Ars 等），验证有效。

## 诊断方法

1. `cat news_sent_ids.json` — 查看已发送 URL 数量和内容
2. `python3 orien_daily_fetch.py --prod --send 2>&1` — 手动触发看 sent/skip 数
3. `python3 orien_daily_fetch.py --prod` — 看 raw JSON 有无新数据（有数据说明抓取正常，问题在发送侧）

## 通用教训

任何"候选列表 + 已处理去重 + 截取 top N"的模式，都必须**先排除已处理项再截取**，否则稳定排序的数据源会让旧项永远占坑。