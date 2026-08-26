# 2026-06-01 朝刊补发与格式修正

## 背景

早报 cron `orien-daily-morning` 因 `prompt contains invisible unicode U+2060` 被安全层拦截，导致当天自动早报未发出。静态 `<HERMES_HOME>/cron/jobs.json` 中 prompt 已检查为干净；更可能是脚本抓取到的 RSS/网页标题或摘要中含 Unicode format-control 字符，注入 `{{SCRIPT_OUTPUT}}` 后触发拦截。

## 修复

`<HOME>/orien_daily_fetch.py` 增加 `strip_invisible_unicode()`，在 raw JSON 输出前递归移除 Unicode `Cf` 类字符；同步到 `<HERMES_SCRIPTS>/orien_daily_fetch.py`。

验证命令：

```bash
python3 <HERMES_SCRIPTS>/orien_daily_fetch.py > /tmp/orien_daily_raw.json
python3 - <<'PY'
import json, unicodedata
s=open('/tmp/orien_daily_raw.json', encoding='utf-8').read()
print('items', len(json.loads(s)))
print('invisible_cf', sum(1 for ch in s if unicodedata.category(ch)=='Cf'))
PY
```

期望：`invisible_cf 0`。

## 补发测试流程

1. 只向测试频道 `@orien_dev` (`-1003993864069`) 发送预览，禁止先碰正式频道。
2. 用 `orien_daily_card.py` 生成朝刊头图：
   ```bash
   python3 <HERMES_SCRIPTS>/orien_daily_card.py <HOME>/orien_daily_card_preview.png "早" "Turnstile · 数据中心 · 台风6号 · CI/CD"
   ```
3. 通过 Telegram Bot API `sendPhoto` 发送图片 + HTML caption，一条消息内完成。
4. caption 长度必须 `<1024`。本次最终测试版 `caption_len=956`。

## aBER 纠正的格式

最终确认版式：

```text
#News

🌅 <b>Orien Daily 朝刊【6.1】</b>
1️⃣ <a href="...">标题</a> — 补充
2️⃣ <a href="...">标题</a> — 补充
...
8️⃣ <a href="...">标题</a> — 补充

频道：@OrienDaily
```

要点：

- `#News` 后空一行。
- 标题后不空行，直接接第 1 条。
- 新闻条目之间不空行。
- 第 8 条和 `频道：@OrienDaily` 之间空一行。
- 每条仍是单行，标题做 HTML 链接，不露 URL。

## 预览记录

- 第一版：message_id `274`，条目之间空行过多，被指出“有多的空行”。
- 第二版：message_id `275`，新闻连续但末尾频道前缺空行。
- 第三版：message_id `276`，最终版式正确。
