---
name: daily-news
description: "Orien Daily — complete operations manual for the @OrienDaily Telegram channel ecosystem: news (朝刊/晚刊), song DJ (推歌), SNS monitor (聚光灯快报), knowledge push (计算主义者/零日报告/语言时务), and Telegram channel ops. Covers cron, scripts, format, pitfalls. Former skills absorbed: daily-song-dj, study-review, sns-monitor, telegram-channel-management."
version: 3.1.0
author: Orien
tags: [news, telegram, cron, orientation-daily]
---

# Orien Daily 新闻推送

每天早晚各一次日报：抓取 → LLM 选题 + 写中文概要 + Catppuccin 头图 → sendPhoto 一条消息推送到 @OrienDaily。

## 架构

```
Cron 早晚各一次：
  早报 07:00 JST (22:00 UTC) — 朝刊，汇总前晚到今早
  晚报 20:00 JST (11:00 UTC) — 晚刊，汇总当天一天

脚本 orien_daily_fetch.py --raw 输出 JSON
       ↓
JSON 注入 cron prompt 作为 {{SCRIPT_OUTPUT}}
       ↓
LLM 从中选 5-8 条最有价值新闻，写中文概要
       ↓
生成头图卡片 (orien_daily_card.py, 朝刊="早", 晚刊="晚")
       ↓
sendPhoto 一条消息发送 (图+caption 合一)
```
逐条发送到频道（先发总览消息，再逐条发新闻）
```

**模式**：
- `--raw`（默认，cron 使用）：脚本只抓取 + 去重 + 交错，输出 JSON 给 LLM。LLM 负责选题、写概要、发送。
- `--send`（调试用）：脚本直接格式化+发送（无中文概要，仅用原始 desc 字段）。每轮最多推 `MAX_STORIES_PER_ROUND=2` 条。

**频道选择**：
- 不带 `--prod` → 发送到测试频道 `-1003993864069`（@orien_dev）
- 带 `--prod` → 发送到正式频道 `-1003939091309`（@OrienDaily）
- **NEVER 在测试时误发到正式频道。** 手动测试务必不带 `--prod`。

**跨次去重**：
- 脚本维护 `news_sent_ids.json`，记录已发送的新闻 URL
- 每次发送前检查 URL 是否已存在，已发过的直接跳过
- 保留最近 500 条记录，自动清理旧记录
- `--send` 模式自带去重；`--raw` 模式仅做单次内去重（同 URL 合并）

**坑：先过滤再选取**：
脚本 `--send` 模式的候选列表逻辑：先排除已发过的 → 交错排列保证多样性 → 按优先级排序（HN 用真实 score，RSS 用 `RSS_BASE_SCORE=300`）→ 取前 N。**不能**先取前 N 再过滤，否则旧文章占坑导致新文章进不来。LLM 模式（`--raw`）由 LLM 自行选题，脚本只负责去重和输出 JSON。

## Cron 编辑防呆（2026-06 新增）

**不要用空字段去 `cronjob update` 早报/晚报/知识点任务。**

Orien Daily 的 `orien-daily-morning` / `orien-daily-evening` 不是普通脚本任务，真正的版式逻辑在 cron 的 **prompt** 里：选 8 条、递增期号、生成头图、`sendPhoto` 图文合一、caption 长度控制、朝刊/晚刊格式，全靠 prompt 驱动。知识点任务（CS/Security/日本語）也是纯 prompt 生成：`script` 为空是正常的，但 `prompt` 为空就是任务本体死亡。

如果更新 cron 时把下面这些字段传成空值：
- `prompt: ""`
- `skills: []`
- `script: ""`（对早报/晚报/脚本任务会误改；对知识点任务脚本为空本身正常）
- `workdir: ""`（误清空）

调度器会把旧配置覆盖掉。结果是：job 还能跑，`last_status` 甚至可能显示 `ok`，但发出来的东西会退化成**只有脚本裸输出、没有头图、没有旧格式**，或对知识点任务变成**裸系统外壳提示/无内容生成**。

### 正确编辑方式

1. 改 deliver / model / schedule 这类单项前，先确认该 job 的 `prompt_preview` 不是空的。
2. 更新时不要传空 `prompt`。如果工具要求整对象更新，就先从现有配置/备份里取回原 prompt，再连同其他字段一起提交。
3. 改完后立刻验证：
   - `prompt_preview` 仍有内容
   - 对早报/晚报：`script` 仍是 `orien_daily_fetch.py`，`enabled_toolsets` 仍含 `terminal`，`workdir` 仍是 `<HOME>`
   - 对知识点：`script` 可以为空，但 `prompt_len` 必须大于 100，`deliver` 必须是 `telegram:-1003939091309`
4. 只在测试频道 `@orien_dev` 重跑确认，检查是否仍是 **头图 + sendPhoto + 8条 caption** 的老格式。知识点 cron 如需验证，也必须先改到 dev/manual job，不能直接 run 正式频道。
5. 测试通过后再切回正式频道。

### 如果已经被清空，怎么恢复

优先级：
1. 从 `<HERMES_HOME>/cron/jobs.json.bak-*` 找回该 job 的旧 `prompt/script/workdir/enabled_toolsets`
2. 如果备份不全，再去 `<HERMES_HOME>/sessions/request_dump_cron_<job_id>_*.json` 里找历史请求，恢复原 prompt
3. 恢复后先发测试频道验证，不要直接打正式频道

知识点任务的已知 ID 与最低健康标准：
- CS：`6a436d968b3c`，schedule `0 3 * * *`，纯 prompt，`script` 空正常，`prompt_len > 100`
- Security：`623d0b760cfb`，schedule `0 5 * * *`，纯 prompt，`script` 空正常，`prompt_len > 100`
- 日本語：`9da28bfde085`，schedule `0 7 * * *`，纯 prompt，`script` 空正常，`prompt_len > 100`

这个坑已经真实发生过：任务还能执行成功，但内容样式已经死了。**所以验证标准不能只看 `last_status=ok`，还要看消息形态是不是对的，以及内容生成型 job 的 `prompt_len` 是否正常。**

## 关键配置


- **正式频道**: `-1003939091309` (public: `@OrienDaily`, link: https://t.me/OrienDaily)
- **测试频道**: `-1003993864069` (public: `@orien_dev`)
- **讨论群**: `-1003333285944` (Orien Daily Chat, Bot 已加入为管理员)
- **Bot**: `@aber_orien_bot`
- **Bot token**: `<HERMES_HOME>/.env` 中的 `TELEGRAM_BOT_TOKEN`（手动调 API 时从这里读取）
- **Cron wrap_response**: `<HERMES_CONFIG>` 中 `cron.wrap_response: false`（去掉 "Cronjob Response:" header，频道投递需纯内容）。⚠️ 注意：cron scheduler 通过 `load_config()` → `get_config_path()` 读配置，实际路径是 `<HERMES_CONFIG>`，**不是** `$HERMES_HOME/config.yaml` 或 `<HERMES_HOME>/config.yaml`。编辑配置时必须确认改对了文件，否则设置不生效。
- **早报 Cron job ID**: `89448861115d` (朝刊, 07:00 JST = 22:00 UTC)
- **晚报 Cron job ID**: `7c8f832fc939` (晚刊, 20:00 JST = 11:00 UTC)
- **推歌 Cron job ID**: `0c2fc4ff14c6`
- **CS 知识点 Cron job ID**: `6a436d968b3c` (12:00 JST = 03:00 UTC)
- **Security 知识点 Cron job ID**: `623d0b760cfb` (14:00 JST = 05:00 UTC)
- **日本語知识点 Cron job ID**: `9da28bfde085` (16:00 JST = 07:00 UTC)
- **SNS Monitor Cron job ID**: `c74c27b4f2bf` (every 6h, name: `sns-monitor`)
- **早报 Schedule**: `0 22 * * *` (UTC 22:00 = JST 07:00)
- **晚报 Schedule**: `0 11 * * *` (UTC 11:00 = JST 20:00)
- **Script**: `<HERMES_SCRIPTS>/orien_daily_fetch.py`（必须是实体文件，cp 到 `<HOME>/` 同步）
- **Cron script path**: `orien_daily_fetch.py`（⚠️ 不能带 `--raw` 参数——cron 的 script 字段不支持 CLI 参数，`--raw` 会被当成文件名一部分导致 "Script not found"。`--raw` 是脚本默认行为，无需传参）
- **Song DJ wrapper**: `daily_song_dj_raw_prod.sh`（⚠️ cron script 字段不支持 CLI 参数，需要传 `--prod --raw` 时必须用 wrapper 脚本）
- **Header card script**: `<HERMES_SCRIPTS>/orien_daily_card.py`（Catppuccin 配色，Inter + 霞鹜文楷字体，刊号 ISSUE NNN，关键词左下角）
- **Font dirs**: `<HERMES_HOME>/fonts/inter/`（Inter Display Bold 等），`<HERMES_HOME>/fonts/lxgw/`（霞鹜文楷 LXGWWenKai-Regular/Medium/Light.ttf）
- **Issue file**: `<HOME>/orien_daily_issue.txt`（刊号递增）
- **MAX_STORIES_PER_ROUND**: `2`（`--send` 调试模式每轮上限）
- **RSS_BASE_SCORE**: `300`（RSS 条目基础分，与 HN score 竞争排序时使用）
- **Bot token**: `<HERMES_HOME>/.env` 中的 `TELEGRAM_BOT_TOKEN`

## Push Names (magazine-style)

| Name | Content | Schedule | Cron ID |
|------|---------|----------|---------|
| 朝刊 | 早报新闻 | 07:00 JST | `89448861115d` |
| 晚刊 | 晚报新闻 | 20:00 JST | `7c8f832fc939` |
| 计算主义者 | CS 知识点 | 12:00 JST | `6a436d968b3c` |
| 零日报告 | Security 知识点 | 14:00 JST | `623d0b760cfb` |
| 语言时务 | 日本語知识点 | 16:00 JST | `9da28bfde085` |
| 每日黑胶 | 每日歌曲 | 08:00 JST | `0c2fc4ff14c6` |
| 聚光灯快报 | SNS 监控 | 每天3次 | `c74c27b4f2bf` (`sns-monitor`) |

## 选题标准（aBER 确认 2026-05-10）

- 选题标准：不绑定特定人设，有价值就行，过滤噪音和水分
- 固定 8 条，不要多也不要少；跨源选题，不要全是同一个源
- HN score 可参考热度但判断优先

## 日报格式（2026-05-10 aBER 确认，参考 @NewlearnerChannel）

每日两版：**朝刊**（07:00 JST）和**晚刊**（20:00 JST）。每版一条 sendPhoto 消息：头图卡片 + caption 合一。

### 发送流程（头图+新闻必须在同一条消息）

**aBER 明确要求：早晚报必须和头图一起发送，不能只发文字不发图。**

1. 从 JSON 中选出 8 条新闻，提炼 3-5 个关键词（用 · 分隔）
2. 递增期号：读取 `<HOME>/orien_daily_issue.txt` 当前值，写回 +1
3. 生成头图卡片：`python3 <HERMES_SCRIPTS>/orien_daily_card.py <HOME>/orien_daily_card.png "早" "关键词1 · 关键词2"` 或 `"晚"`
4. 用 `sendPhoto` 发送一条消息：图片为本地的 `<HOME>/orien_daily_card.png`，caption 用 HTML parse_mode 包含所有 8 条新闻
5. **头图和新闻必须在同一条 sendPhoto 消息里**——不要拆成两条，不要只发文字不发图

### 头图卡片（当前版：Precision Alignment Edition）

- 朝刊：Catppuccin Latte 配色（浅色模式）
- 晚刊：Catppuccin Mocha 配色（深色模式）
- **设计原则**：报纸风格网格布局 — ISSUE 左上 + @OrienDaily 右上 + Orien 品牌名左中(text色140pt LXGW) + DAILY(accent色64pt Inter-Black) + 动态胶囊edition标签(30pt) + 日期块右侧(240pt大数字+36pt月份+32pt星期) + 分割线(y=480) + FOCUS/RECAP标签(20pt) + 关键词(52pt LXGW)
- **字体**：Inter Display Black/Bold/Medium（西文）+ 霞鹜文楷 Medium/Regular（CJK）
- 字体路径：`<HERMES_HOME>/fonts/inter/`、`<HERMES_HOME>/fonts/lxgw/`（**Bold.ttf 已损坏用 Medium 代替**）
- 底部关键词区：无分割线，底部锚定（end_y=585）。FOCUS/RECAP 标签自动定位在关键词上方。1行关键词居下，2行往上推。44pt LXGW-Medium，最多2行自动换行截断
  - 关键词按 ` · ` 分隔，超宽自动换行到第2行，单词超长按字符截断加 `…`，最多2行超出省略
  - 1px 边框 20px 内缩
  - 边距：L=90, R=90, T=70
- 调用：`python3 <HERMES_SCRIPTS>/orien_daily_card.py <HOME>/orien_daily_card.png "早" "关键词1 · 关键词2"`
- 输出路径固定为 `<HOME>/orien_daily_card.png`（不要用 /tmp/，cron 环境下 /tmp 可能不一致）
- **头图卡片代码由 aBER 直接提供和维护**，如需修改布局/字号，等 aBER 给出新版代码再替换，不要自行调整坐标

### Caption 格式（一条消息包含所有新闻）

**2026-06-01 aBER 确认的紧凑版式（早晚报补发/预览也按这个来）：**
- 第一行合并：`#News 🌅 <b>Orien Daily 朝刊【M.D】</b>` 或 `#News 🌃 <b>Orien Daily 晚刊【M.D】</b>`
- 第一行后空一行
- 8 条新闻连续排列，条目之间**不要空行**
- 最后一条新闻后空一行，再写 `频道：@OrienDaily`
- 标题本身做 `<a href="URL">中文标题</a>`，不露裸 URL
- 这是 aBER 明确指正后的参考格式；不要回退到每条之间空一行的松散草稿格式

```
#News

🌅 Orien Daily 朝刊【5.10】

1️⃣ <a href="URL">ChatGPT 5.5 Pro 深度体验</a> — 数学家发现推理力显著提升，但仍会自信地给出有缺陷的证明

2️⃣ <a href="URL">Bun Rust 重写达到 99.8% 测试兼容</a> — JS 运行时性能竞赛进入新阶段

...

频道：@OrienDaily
```

朝刊用 🌅，晚刊用 🌃。

### 格式硬规则

1. **一条 sendPhoto 消息**：头图 + caption 合一，不要拆成多条
2. 标题是中文概要，用 `<a href>` 做超链接，**点击标题跳转原文**
3. 标题后面用 `—` 加一句话补充说明
4. 每条一行，编号 emoji 开头（1️⃣2️⃣...）
5. 固定 8 条，不要多也不要少
6. 朝刊用 🌅 标识，晚刊用 🌃 标识
7. 开头 `#News` 标签
8. 末尾 `频道：@OrienDaily`
9. **标题控制在 20 字以内，补充说明控制在 15 字以内**——sendPhoto caption 上限 1024 字符，8 条新闻 + 开头结尾约占用 150 字符，每条新闻约 100 字符。测试验证：精炼标题下单可控制在 970 字符内
10. **紧凑空行规则（aBER 2026-06-01 确认）**：`#News` 和标题之间保留一个空行；标题后不要再空一行直接接第 1 条；新闻条目之间不要空行；第 8 条和 `频道：@OrienDaily` 之间保留一个空行。之前每条新闻之间空行被指出“有多的空行”。
11. **不要写"精选N条"、"往下看"、"往下翻"** — aBER 明确要求去掉
12. **自然叙述风格**：不要堆 bullet points 或结构化大纲，要有起承转合
13. **Tag 放在消息末尾**，不要放在标题前面
14. 风格参考 @NewlearnerChannel：简洁、有料、不啰嗦

### sendPhoto caption 注意

- **Caption 最大 1024 字符**（Telegram 硬限制）。图片本体不计入 caption 字符数，真正受限的是 `caption` 字段本身。
- 标题控制在 20 字以内，补充说明控制在 15 字以内，确保总 caption 不超限。
- **发送前必须硬确认 `len(caption) <= 1024`**：这不是写作建议，是 `sendPhoto` 前的门禁。超限时不要发送、不要拆成两条，先压缩标题和补充说明。
- 压缩优先级：先砍补充说明，再砍标题形容词；保留事实、编号、链接和固定 8 条新闻数量。
- 发送脚本里必须打印或记录 `caption_len`，并在 Bot API 调用前有断言/显式判断：
  ```python
  while len(caption) > 1024:
      caption = compress_caption(caption)
  assert len(caption) <= 1024, f"caption too long: {len(caption)}"
  print("caption_len", len(caption))
  ```
- **绝对不能只发文字不发图**——aBER 明确要求早晚报必须和头图一起发送。
- **不要对生产频道的 cron job 执行 `run`**——会直接往频道发消息。测试只能发到 @orien_dev。
- **删除频道消息前必须先跟 aBER 确认**——曾因删 YEJI 散图时误删 CS/Security/日本語 知识点。

### 时间显示规则

- **所有时间只用 JST（UTC+9）表达**——aBER 明确要求不要显示 UTC。换算示例：`0 22 * * *` 是 UTC 22:00 = JST 07:00
### 格式演变记录（坑）

aBER 多次纠正过格式，别踩同样的坑：
- ❌ 不要在标题前加分类前缀（如 `🤖 AI | 标题`）→ aBER 明确要求去掉
- ❌ 不要写"精选N条"、"往下看"、"往下翻" → aBER 明确要求去掉
- ❌ 不要拆成多条消息逐条发 → 一条 sendPhoto 消息搞定（头图+caption）
- ❌ 不要每30分钟零散推送 → 改为早晚报各一次
- ❌ 不要按来源打 tag → 按内容打
- ❌ 不要编造 URL → 链接必须来自脚本 JSON 数据中的 `url` 字段
- ❌ 不要按特定人设选题 → aBER 明确说"只是不想太多噪音，没有价值的内容"
- ❌ 不要把链接单独放在 🔗 后面 → 标题本身用 `<a href>` 可点击，末尾不需要额外 🔗
- **图片和文字必须在同一条 sendPhoto 消息里**（aBER 2026-05-10 明确要求：早晚报必须和头图一起发送，不能只发文字不发图）
- ❌ 不要把头图和文字分成两条消息 → sendPhoto + caption 合一条
- **sendPhoto caption 上限 1024 字符**——8条新闻如果标题精炼（≤20字）+ 补充说明（≤15字），可以控制在 970 字符内。如果超 1024，优先缩短标题；实在不行才拆成两条（sendPhoto 短caption + sendMessage 完整文字）
- ❌ 不要只发文字不发图 → aBER 明确要求早晚报必须和头图一起发送
- ❌ 不要用"卡布奇诺"配色 → 是 **Catppuccin**（Latte 浅色/朝刊，Mocha 深色/晚刊）
- ❌ 不要用小字体 → 缩略图下必须可读：Orien 160pt, 日期 210pt, 关键词 36pt, ISSUE/星期 28pt, 其他辅助文字 22-40pt。aBER 多次要求放大小元素。
- ❌ 不要把链接单独放在 🔗 后面 → 标题本身用 `<a href>` 可点击，末尾不需要额外 🔗
aBER explicitly requested **Catppuccin** color scheme (not "卡布奇诺" cappuccino). Latte for 朝刊, Mocha for 晚刊. Mauve as accent color. Also requested **霞鹜文楷 (LXGW WenKai)** for CJK text replacing IPA Gothic.

See `references/sns-monitor-incident-2026-08.md` for the validated Cobalt/PATH repair, callback-delivery separation, and failure-reporting workflow.



**每日推送必须成功**——不允忍跳过。如果 cron 报 error（超时、API 错误等），立即 `cronjob run` 重试，持续重试直到成功发出。

**知识点 cron 的双确认机制**：
- ⚠️ `deliver: origin` 有问题（2026-05-13 发现）：cron 无持久聊天上下文，origin 投递目标不确定，send_message 到频道可能被系统拦截
- **修复方案**：将三个知识点 cron 的 deliver 改为 `telegram:-1003939091309`（直接发频道），prompt 移除 send_message 调用指令，改为直接输出内容让系统投递
- 保留 DM 确认：prompt 末尾要求发确认到 aBER DM（`telegram:5143065116`）
- 错误通知绝不会出现在频道

**知识点 cron 防超时规则**：
- Prompt 里必须包含："不要调用 session_search 或任何记忆检索工具，不要搜索历史记录"
- Deliver: `telegram:-1003939091309`（直接投递到 @OrienDaily 频道，系统自动转发，LLM 不需要 send_message）
- DM 确认：prompt 末尾不做 DM 确认，系统自动投递

⚙️ **2026-05-13 修复**：之前 `deliver: origin` 导致消息未到达频道（cron 无持久上下文，origin 目标不确定），已改为 `telegram:-1003939091309` 直接投递。prompt 也移除了 send_message 指令（系统自动投递，LLM 只需输出内容）。

⚙️ **2026-05-13 修复 #2**：cron deliver 到频道时，系统默认加 "Cronjob Response: XXX" header 包裹内容，导致频道消息开头有冗余文字。修复：在 `<HERMES_CONFIG>`（⚠️ 不是 `$HERMES_HOME/config.yaml`——cron scheduler 通过 `load_config()` → `get_config_path()` 读取 `<HERMES_CONFIG>`，改错文件会导致设置不生效）设置 `cron.wrap_response: false`，投递内容即为纯消息，不再加 header。

⚙️ **2026-05-13 修复 #3**：知识点内容混入繁体中文（神諭、體、鏈、點等）。修复：所有知识点 cron prompt 加语言限制声明——只允许简体中文、日语、英语三种语言，禁止繁体中文。

⚙️ **2026-05-13 修复 #4**：cron 的 `script` 字段不支持 CLI 参数。`orien_daily_fetch.py --raw` 被整体当成文件路径，导致 "Script not found"。修复：改为 `orien_daily_fetch.py`（`--raw` 是默认行为，无需传参）。

⚙️ **2026-05-13 修复 #5**：Telegram 遮罩/剧透格式。Hermes send_message 和 cron delivery 自动使用 Markdown parse_mode，Markdown 下遮罩用 `||text||`。之前 prompt 里写 `<tg-spoiler>` 是 HTML 语法，在 Markdown 模式下不生效，会显示为纯文本标签。所有知识点 cron prompt 已改为 `||text||`。

⚙️ **2026-05-13 修复 #6（已确认）**：SNS monitor 的 hashtag 过滤阈值从 50 降为 10（aBER 确认），`hashtag_min_retweets` 保持 5 不变。主账号和 fan 账号不受此阈值限制。降低后所有帖子已在 sent_ids 中无新帖可发，等新内容出现后自动推送。

⚙️ **2026-05-13 排障经验**：手动调 Telegram Bot API 时，token 在 `<HERMES_HOME>/.env` 的 `TELEGRAM_BOT_TOKEN` 字段。用 `python3 -c "from dotenv import load_dotenv; load_dotenv('<HERMES_HOME>/.env'); import os; print(os.getenv('TELEGRAM_BOT_TOKEN'))"` 读取，或直接 `grep TELEGRAM_BOT_TOKEN <HERMES_HOME>/.env`。不要满世界找 token。

⚙️ **2026-05-13 修复 #6**：daily-song-dj cron 同样有 script 参数问题。`daily_song_dj.py --prod --raw` 不能放在 script 字段。创建了 wrapper 脚本 `daily_song_dj_raw_prod.sh`，cron script 字段改为 `daily_song_dj_raw_prod.sh`。

⚙️ **2026-05-13 修复 #7**：run_monitor.sh 只存在于 `<HOME>/konatsu-monitor/`，不在 cron 解析路径 `<HERMES_SCRIPTS>/` 下。已 cp 到 `<HERMES_SCRIPTS>/run_monitor.sh`。

⚙️ **2026-05-13 修复 #8**：SNS monitor 长期静默——根因是 run_monitor.sh 不在 `<HERMES_SCRIPTS>/` 导致脚本从未执行。修复后还需验证 gallery-dl / Twitter 连通性。**⚠️ 绝对不能在正式频道直接跑 monitor.py 测试**——脚本 config 里 channel_id 指向正式频道，跑了就会发内容。测试前必须先改 channel_id 为测试频道。

⚙️ **2026-06-01 修复 #11**：`sns-monitor` cron 报 `RuntimeError: No LLM provider configured` 时，先检查 cron job 自身的 `model/provider` 是否仍指向旧值。此次根因是 job 里仍写 `glm-5` + `custom`，但当前 `<HERMES_CONFIG>` 可用 provider 已变为 `newapi-zf` + `gpt-5.5`。修复：更新 `sns-monitor` 的 `model/provider` 为当前可用的一对。不要手动 `cronjob run` 测试 SNS monitor，因为脚本会直接往正式频道发内容；等下一轮自动跑，或先改到测试频道再验证。

## SNS Monitor failure alerting and Cobalt startup

The SNS monitor script sends the actual posts directly to `@OrienDaily`; the cron job is responsible for the operator status/error report. Keep the cron `deliver` target on the owner's DM (`telegram:5143065116`), not the dev channel. A blank cron prompt is valid only when the script itself is the complete job; for SNS Monitor, verify that script failures are still surfaced as the final cron response. Do not treat `last_status: ok` as proof that monitoring worked: inspect the cron output and monitor logs for the script's exit code and `Done. Total sent:` line.

Cobalt is started by `<HERMES_SCRIPTS>/ensure_cobalt.sh` before `run_monitor.sh` invokes `monitor.py`. When Cobalt is launched from source via pnpm, the wrapper must export the Node/Corepack toolchain path before calling the health check/start script, for example:

```bash
export PATH="<HOME>/.nvm/versions/node/v22.22.2/bin:<HOME>/.local/bin:$PATH"
```

After repairing startup, verify `http://127.0.0.1:9666/` returns HTTP 200, then run one complete monitor cycle and require exit code 0 plus a concrete send/no-new-post result. Preserve the monitor's run-budget behavior; do not increase subprocess timeouts merely to mask a slow Cobalt startup.



1. Cron deliver 设为 `telegram:-1003939091309`（直接发频道 @OrienDaily）
2. LLM prompt 里只需要直接输出内容，不需要用 `send_message` 发频道——系统自动投递
3. **如果需要调试**：先将 deliver 改为 `telegram:-1003993864069`（@orien_dev 测试频道），验证通过后改回正式频道
4. **绝对不能对正式频道 cron 执行 `run`**——会直接往频道发消息
脚本 `orien_daily_fetch.py` 抓取以下 13 个来源：
- Hacker News (API, score ≥ 200 优先)
- TechCrunch (RSS)
- Ars Technica (RSS)
- Yahoo Japan (RSS)
- NHK (RSS)
- The Verge AI (RSS)
- MIT Technology Review (RSS)
- Google AI Blog (RSS)
- HuggingFace Blog (RSS)
- Lobsters (RSS)
- Dev.to (RSS)
- InfoQ (RSS)
- Japan Times (RSS)

**交错排列**：脚本对去重后的数据按源分组，每个源最多贡献 3 条，HN 按 score 降序取 top 3，其他源保持原始顺序取前 3。最终交错输出约 39 条给 LLM，LLM 从中选出最有价值的 **8 条**，写中文概要，推送到频道。固定 8 条，不要多也不要少。

输出 JSON 字段：`{tags, score, title, url, comments, source, desc, image}`

注意：
- HN API 不返回 `desc` 字段，所以 HN 条目的概要完全由 LLM 撰写。RSS 源通常有 `desc` 但 LLM 仍需提炼为中文概要，不能直接粘贴。
- `image` 字段：RSS 源的封面图（从 `media:content`、`media:thumbnail`、`enclosure`、`<img>` 提取）。约 25% 的条目有图。有图时用 Telegram `sendPhoto` + caption 发送；无图时用 `sendMessage`。脚本 `send_stories()` 已内置降级逻辑：`sendPhoto` 失败自动回退到纯文本。

## Cron prompt 设计

Cron 使用 `--raw` 模式（脚本输出 JSON，LLM 选题+写概要+发送）。

Cron prompt 要点：
1. 脚本通过 `{{SCRIPT_OUTPUT}}` 注入 JSON（script 字段设为 `orien_daily_fetch.py --raw`）
2. LLM 从 JSON 中选题（5-8条，有价值优先，宁缺毋滥，噪音和水分过滤掉）
3. 为每条写 1-2 句中文概要
4. **一条消息汇总所有新闻**，格式参考 @NewlearnerChannel：`#News` + `🌃 Orien Daily【M.D】` + 编号列表 + 末尾 `频道：@OrienDaily`
5. 每条末尾用 `🔗 <a href="URL">来源短名</a>` 提供可点击链接
6. **不要写"精选N条"、"往下看"**
7. 用 terminal 工具调用 Telegram Bot API 发送

**安全策略注意**：cron prompt 不能包含 curl 命令模板（`exfil_curl` 模式会被拦截），让 LLM 自行用 terminal 调用 Bot API。

## --send 模式逻辑（仅调试用）

`--send` 模式是脚本直接发送（无 LLM、无中文概要），仅用于调试。主要模式是 `--raw`（LLM 选题+写概要+发送）。

`--send` 模式的选题逻辑：
1. 过滤已发过的 URL（`sent_ids`）
2. `interleave_stories()` 交错排列保证源多样性
3. 按优先级排序：HN 用真实 score，RSS 源用 `RSS_BASE_SCORE=300`
4. 取前 `MAX_STORIES_PER_ROUND=2` 条
5. 逐条发送（无中文概要，仅用 RSS desc 字段）

**坑：先过滤再选取**：不能先取前 N 再过滤，否则旧文章占坑导致新文章进不来。

## sendPhoto 实现细节

**新闻推送必须用 sendPhoto（头图 + caption 合一条消息）**。aBER 2026-05-10 明确要求：早晚报必须和头图一起发送，不能只发文字不发图。

### Python sendPhoto 代码模板（multipart/form-data，cron prompt 中内嵌）

```python
import urllib.request, json
from io import BytesIO

token = open("<HERMES_HOME>/.env").read().split("TELEGRAM_BOT_TOKEN=")[1].split("\n")[0].strip().strip('"').strip("'")
chat_id = "-1003939091309"

boundary = "----PythonBoundary7MA4YWxk"
body = BytesIO()

def add_field(name, value):
    body.write(f"--{boundary}\r\n".encode())
    body.write(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
    body.write(value.encode("utf-8") + b"\r\n")

def add_file(name, filename, data, content_type):
    body.write(f"--{boundary}\r\n".encode())
    body.write(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode())
    body.write(f"Content-Type: {content_type}\r\n\r\n".encode())
    body.write(data + b"\r\n")

add_field("chat_id", chat_id)
add_field("caption", "caption文本(≤1024字符)")
add_field("parse_mode", "HTML")

with open("<HOME>/orien_daily_card.png", "rb") as f:
    add_file("photo", "card.png", f.read(), "image/png")

body.write(f"--{boundary}--\r\n".encode())

url = f"https://api.telegram.org/bot{token}/sendPhoto"
req = urllib.request.Request(url, data=body.getvalue(),
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
print("OK" if result.get("ok") else f"ERROR: {result}")
```

### 坑

- **卡片输出路径**：用 `<HOME>/orien_daily_card.png`，不用 `/tmp/`（cron 环境下 /tmp 可能不一致）
- **execute_code 里 Pillow 不可用**：卡片生成必须用 terminal 工具，不能在 execute_code 里跑 orien_daily_card.py
- **caption 1024 字符硬限制**：8 条新闻精炼标题下约 930-970 字符，必须在限制内
- **不能用 curl**：安全策略拦截 exfil_curl 模式，cron prompt 不能包含 curl 命令模板

## Telegram Bot API 常用操作速查

```python
# 发送消息
POST /bot{token}/sendMessage  { chat_id, text, parse_mode=HTML, disable_web_page_preview=true }

# 发送图片+caption
POST /bot{token}/sendPhoto    { chat_id, photo=<URL>, caption=<HTML>, parse_mode=HTML }

# 编辑消息
POST /bot{token}/editMessageText { chat_id, message_id, text, parse_mode=HTML }

# 删除消息
GET  /bot{token}/deleteMessage?chat_id=...&message_id=...

# 获取频道/群信息
GET  /bot{token}/getChat?chat_id=...
```

注意：Bot API 无法**读取**频道历史消息（没有 getChatHistory 方法），只能通过发送时返回的 `message_id` 追踪。

## Cron 脚本路径与配置注意

Cron 运行器的安全策略会 `readlink -f` 解析脚本路径，拒绝指向 `<HERMES_SCRIPTS>/` 外部的符号链接。**所有 cron 使用的脚本必须存在于 `<HERMES_SCRIPTS>/`**——source code 可以在 `<HOME>/` 或项目目录，但必须 cp 一份到 scripts/。

**必须用 `cp`，不能用 `ln -s`：**
```bash
cp <HOME>/orien_daily_fetch.py <HERMES_SCRIPTS>/orien_daily_fetch.py
```

更新脚本时两个位置都要同步。

**⚠️ Cron `script` 字段不支持 CLI 参数**——`orien_daily_fetch.py --raw` 会被整体当成文件名，导致 "Script not found"。解决方案：
- 如果参数是脚本默认行为（如 `--raw`），直接去掉参数，只写文件名
- 如果必须传参数（如 `daily_song_dj.py --prod --raw`），写 `.sh` wrapper 脚本调用原脚本，cron script 字段填 wrapper 名
- Wrapper 示例（`daily_song_dj_raw_prod.sh`）：`#!/bin/bash` + `exec python3 "$(dirname "$0")/daily_song_dj.py" --prod --raw "$@"`
- Wrapper 也必须 cp 到 `<HERMES_SCRIPTS>/`

**Bot token**：手动调 Telegram API 时从 `<HERMES_HOME>/.env` 读取 `TELEGRAM_BOT_TOKEN`。不要满世界 grep——token 在 env 文件里，用 `python3 -c "from dotenv import load_dotenv; load_dotenv('<HERMES_HOME>/.env'); print(os.getenv('TELEGRAM_BOT_TOKEN'))"` 读取，或用字符串 split：`open("<HERMES_HOME>/.env").read().split("TELEGRAM_BOT_TOKEN=")[1].split("\n")[0].strip().strip('"').strip("'")`。

## Cron deliver vs actual post target (critical)

For Orien Daily early/late news jobs, there are **two separate delivery layers**:

1. `deliver` in the cron config controls where the cron framework sends its own callback / status / final text.
2. The prompt itself may contain Python `sendPhoto` / Bot API code with a **hard-coded Telegram channel ID** that sends the real news post.

That means changing `deliver` to the dev channel does **not** guarantee the news body goes to dev. If the prompt still contains `chat_id = "-1003939091309"`, the real post will still go to `@OrienDaily`, while the cron callback goes somewhere else.

### Safe preview rule

Before any preview / test run of `orien-daily-morning` or `orien-daily-evening`:
- inspect both the cron `deliver` field **and** the prompt body
- replace any hard-coded production channel IDs or `@OrienDaily` send targets inside the prompt with the dev channel target
- only then run the cron job for preview

If only the outer `deliver` is changed, you can still accidentally pollute the production channel.

## Cron update pitfall: empty fields can wipe the real prompt

When repairing or changing Orien Daily cron jobs via `cronjob update`, do **not** pass empty placeholders for fields you intend to preserve. In particular, sending `prompt: ""` on update can wipe the actual news-editor prompt and leave the job running with only raw script output.

For `orien-daily-morning` / `orien-daily-evening`, a wiped prompt causes the job to lose the required behavior:
- selecting the fixed 8 stories
- generating the header card
- using `sendPhoto`
- formatting as 朝刊 / 晚刊

### Repair rule

If a cron update accidentally wipes the prompt:
- recover the prompt from a known-good backup source before running the job again
- verify that `prompt_preview` is non-empty and still mentions header-card generation and `sendPhoto`
- do not assume `last_status=ok` means the format is correct; a wiped prompt may still run successfully but produce the wrong output format

### Deletion / rollback when a wrong news post reaches production

If an Orien Daily preview or wrong-timed issue reaches the production channel and the user explicitly authorizes deletion:
- first locate the exact Telegram message by matching the published text on the public channel page
- on `https://t.me/s/OrienDaily`, the channel post container exposes `data-post="OrienDaily/<message_id>"`
- use that exact `message_id` for `deleteMessage`
- never guess message IDs and never bulk-delete surrounding posts

This is especially important for deleting an accidental 晚刊 posted before evening while preserving the corresponding 朝刊.

## References

- `references/cron-preview-and-delete.md` — notes on prompt wipe, deliver-vs-post-target split, and safe deletion lookup by `data-post`


**Never use `cronjob run` on jobs that deliver to production channels (@OrienDaily).** Running a cron job sends real content to the channel — there is no "dry run" mode. To test, always send to the dev channel (`@orien_dev`) first, then manually verify before sending to production. This mistake was made on 2026-05-11 when the CS knowledge cron was accidentally triggered, posting unreviewed content to @OrienDaily.

**Same rule for manual script execution**: never run `monitor.py` or any script that has `channel_id` pointing to the production channel in its config, unless you intend to send real content. To test, change config to dev channel first. Running `monitor.py` directly on 2026-05-13 risked sending unscreened content to @OrienDaily — command was interrupted but the mistake was made.

## Cron 配置详情

- **Cron job ID**: `89448861115d`
- **Schedule**: `0 23 * * *` (UTC 23:00 = JST 08:00，每天早上一次日报)
- **Model**: `glm-5` + `custom`
- **Script**: `orien_daily_fetch.py --raw`（脚本输出 JSON 注入 prompt）
- **Toolsets**: `terminal`
- **Deliver**: `telegram:5143065116`（DM 预览模式，实际推频道由 LLM 调 Bot API 完成）

当前早报 cron prompt（2026-05-10 更新，含完整 sendPhoto 代码模板）：

核心要点（完整 prompt 存储 cronjob 中，此处仅列关键要求）：
1. 从 JSON 选 8 条新闻，提炼 3-5 个关键词（用 · 分隔）
2. 递增期号：`cat <HOME>/orien_daily_issue.txt` 读当前值，写回 +1
3. 生成头图：`python3 <HERMES_SCRIPTS>/orien_daily_card.py <HOME>/orien_daily_card.png "早" "关键词1 · 关键词2"`
4. sendPhoto 一条消息发送（图片 + caption 合一）
5. 频道 ID: -1003939091309（正式）
6. **Caption 不超 1024 字符**，标题≤20字、补充≤15字
7. 头图和新闻必须在同一条 sendPhoto 里，不能只发文字

Cron prompt 中内嵌了完整的 Python sendPhoto multipart/form-data 代码模板（用 urllib.request，不用第三方库），因为安全策略不允许 curl 命令模板（exfil_curl 拦截）。

- `skills` 字段只放 skill 名称，不放 toolset 名称（`web`/`terminal` 是 toolset，放 `enabled_toolsets`）
- `script` 字段只写文件名
- `model` 和 `provider` 必须一起改（如 `glm-5` + `custom`）
- `workdir` 设为 `<HOME>`
- **Cron prompt 里必须包含完整的 sendPhoto Python 代码模板**，因为 LLM 需要用 Python urllib.request 构建 multipart/form-data 上传本地图片文件。不能只说"用 Bot API 发送"，必须给出现成代码。
- **Cron prompt 里必须包含期号递增步骤**：读 `<HOME>/orien_daily_issue.txt`，+1 写回
- **卡片输出路径用 `<HOME>/` 而非 `/tmp/`**——cron 环境下 /tmp 可能不稳定
- **新闻脚本测试时必须不带 `--prod`**，避免干扰正式频道。aBER 曾因误发到正式频道而要求清理。

## 测试频道与正式频道

- **测试频道**: `@orien_dev` (ID: `-1003993864069`) — 用于测试新格式、新功能、新流程
- **正式频道**: `@OrienDaily` (ID: `-1003939091309`) — 生产环境推送

**规则**: 默认发正式频道。测试新功能时先用 `@orien_dev`，确认没问题后切换到 `@OrienDaily`。不是"aBER 说了才发正式"，而是"测试通过后默认发正式"。

## 推歌（daily-song-dj）

Cron job `0c2fc4ff14c6`，每天 08:00 JST 推一首歌到频道。

### 脚本架构

```
daily_song_dj.py (--send 默认模式)
      ↓
用 Deezer API 按风格选曲（每天一种风格，按天轮换）
      ↓
封面图 + 两条消息发送到频道
```

- **脚本路径**: `<HERMES_SCRIPTS>/daily_song_dj.py`（必须是实体文件），同步副本在 `<HOME>/daily_song_dj.py`
- **`--send` 模式**（默认）：Deezer 搜索 → 选曲 → 直接发送到频道（确定性脚本，不依赖 LLM）
- **`--raw` 模式**：输出 JSON 给 LLM 写 DJ 介绍文字

### 搜索方案（2026-05-10 更新：改为 Spotify Web API 直搜）

**主用 Spotify Web API**（OAuth 用户级 token，绕过服务器 IP 403 封锁）：
- Search: `GET https://api.spotify.com/v1/search?q=...&type=track&limit=20`
- Token 自动刷新（PKCE refresh_token，只需 client_id，不需 client_secret）
- 返回：track.name, artists[0].name, album.name, album.images[0].url, id, duration_ms
- Spotify 链接直接构造：`https://open.spotify.com/track/{id}`
- 封面图从 Spotify `album.images[0]` 获取（640px）

**Deezer 已弃用**（之前用于搜歌+封面，现已全部替换为 Spotify API）

### Spotify OAuth 授权（已完成 2026-05-10）

- Client ID: `431d0bb3729440598d5827b1f34f16c0`
- Client Secret: `74a2c1f49ae14a1c961d35c03f7e77f9`
- **Redirect URI: `http://127.0.0.1:43827`**（注意：不带 `/spotify/callback` 路径！Spotify 后台配置的就是裸地址，多加路径会报 redirect_uri mismatch）
- Auth method: PKCE（Authorization Code + S256 code_challenge）
- Token 文件: `<HOME>/spotify_tokens.json`（含 access_token + refresh_token）
- 刷新公式: 只需 client_id（不需要 client_secret），POST `accounts.spotify.com/api/token` with `grant_type=refresh_token`
- Spotify 用户: aBER (ID: 31rze7lacz6tcxaw2rrfcbsiudfi)
- **坑**: Spotify 后台的 Redirect URI 必须与请求中完全匹配（包括尾斜杠有无），否则 `redirect_uri: Not matching configuration`

### 发送格式（aBER 确认 2026-05-10，单 sendPhoto 消息）

**一条 sendPhoto 消息**：封面图 + HTML caption（包含歌名、艺术家、专辑、DJ 介绍、Spotify 超链接、标签）。

```
🎵 <b>Song Title</b> — Artist
专辑：Album · Duration

[LLM-written DJ intro, 1-2 sentences, casual radio-DJ style in Chinese]

🔗 <a href="spotify_track_url">Spotify</a> · #推歌 #风格Tag
```

**硬规则**：
- **只用 Spotify 链接**，不用 Deezer（aBER 明确说 Deezer 无法直接播放）
- 链接用超链接形式，**不显示完整 URL**（`<a href="...">Spotify</a>`，不要裸 URL）
- 标签按内容打（#后摇 #电子 等），1-3 个
- 封面图从 Spotify API `album.images[0]` 获取（640px）
- 风格按天轮换：后摇/氛围/Lo-fi/Jazz/古典/另类摇滚/电子/J-Pop/盯鞋/民谣
- 风格不连续几天重复
- 历史记录文件：`<HOME>/daily-song-history.json`

### SNS Monitor（加藤小夏等）

Cron job `c74c27b4f2bf`，每 6 小时检查一次 Twitter/X 新帖并推送到频道。

- **脚本路径**: `<HOME>/konatsu-monitor/monitor.py`（必须是实体文件），同步副本在 `<HERMES_SCRIPTS>/monitor.py`
- **Cron script**: `run_monitor.sh`（wrapper，内部调用 `python3 monitor.py "$@"`）
- **配置文件**: `<HOME>/konatsu-monitor/config.yaml`
- **频道**: @OrienDaily（ID: -1003939091309）
- **当前账号**: 加藤小夏 (Twitter: @cncnpi)
- **当前账号**: 黄礼志 (Twitter: @yjbubble, fan_accounts: yejigallery)
- **当前账号**: 剣道 (hashtag-only, twitter: null, hashtag_min_likes: 5, hashtag_min_retweets: 10, hashtag_keywords: [大会, 試合, 優勝, 準優勝, 日本代表, 全日本, 段位, 審査, 昇段, 王座, 選手権, インターハイ, 国体, ニュース, 結果, 入賞, 金メダル, 銀メダル, 銅メダル, 世界選手権, 武道, 剣士, 日本一, 準決勝, 決勝, トーナメント] — news-only filter)
- **当前账号**: MLB日本選手 (hashtag-only, twitter: null, hashtag: [大谷翔平, 山本由伸, ダルビッシュ有, 村上宗隆, イチロー], hashtag_min_likes: 100, hashtag_min_retweets: 30, hashtag_keywords: [大谷, Ohtani, Shohei, 山本由伸, Yamamoto, ダルビッシュ, Darvish, 千賀, Senga, 前田, Maeda, 鈴木誠也, Suzuki, イチロー, Ichiro, MLB, 大リーグ, 日本人, ホームラン, 完投, ノーヒット, 選手権, WBC] — high-threshold news filter)
- **当前账号**: サカナクション (hashtag-only, twitter: sakanaction, hashtag: サカナクション, hashtag_min_likes: 30, hashtag_min_retweets: 10, hashtag_keywords: [サカナクション, sakanaction, 山口一郎, 新曲, アルバム, ツアー, ライブ, フェス, MV, 配信, シングル] — music news filter)
- **Instagram 已禁用**：收到自动化警告，暂时注释掉 instagram 配置
- **Cron schedule**: 每天 3 次（JST 08:00, 12:00, 20:00 / UTC 23:00, 03:00, 11:00）
- **Cron deliver**: `telegram:5143065116`（aBER DM，2026-05-16 修改：脚本已直接发送内容到频道，LLM 只做状态汇报，不再往频道发调试日志）
- **帖子文字获取**：对 Twitter/X，下载后用 `gallery-dl --dump-json <tweet_url>` 提取 `content` 字段作为帖子正文
- **手动测试方法**：monitor.py 没有 `--channel` 参数，channel_id 从 config.yaml 读取。测试到 dev 频道需临时改 config 中 `channel_id` 为 `@orien_dev`，跑完后改回 `-1003939091309`
- **Hashtag 阈值逻辑**：`hashtag_min_likes: 10`（2026-05-13 从 50 降为 10，aBER 确认），`hashtag_min_retweets: 5`。主账号（twitter）timeline 和 fan 账号（fan_accounts）帖子不受此阈值限制，全量推送。只有 hashtag 搜索结果才按 likes/retweets 过滤。
- **All post types now send images directly to the channel** (2026-05-16 fix): Including hashtag posts. Previously, the hashtag flow was two-step (script writes JSON → LLM evaluates and sends text-only), but LLM agents cannot upload local images to Telegram. Now `monitor_twitter_hashtag()` also uses `send_single()`/`send_album()` to directly upload images, consistent with all other sources.
- **Hashtag caption format（2026-05-22 最终修复）**: `📸 @{author}` (header 不带 #tag，多图加 `×N`)，然后正文（`_format_post_text()`），底部 `<a href="url">原文</a> #{name}`。之前 header 行同时有 `#{tag}` 和底部 `#{name}`，加上原文自带的 tag 导致 `#剣道` 出现三次——aBER 指出后改为一处（header 只保留作者名，不加 tag）。
  - **sent_ids.json hashtag entries** now include `count`, `author`, `likes`, `retweets` fields (previously only had `source` and `sent_at`).
- **SNS failure alerting is mandatory:** `sns-monitor` must deliver failures to the user's PM (`telegram:5143065116`), not a test channel. Never treat `last_status: ok` as proof of a healthy run: inspect script output and cron artifact. A failed collection script must report job, run time, root cause, and impact. Keep the script's real media destination separate from cron callback delivery.
- 翻译语言排除列表（2026-05-21 修复）：`_needs_translation()` 使用 `langdetect.detect_langs()` 检测语言，**排除 zh-cn/zh-tw/zh/en/ja**（中文和英日语不翻译，其他语言翻译成简体中文）。之前版本只排除了中文，导致日语推文也被翻译——aBER 指出后修复。短文本（<4字符）直接跳过 langdetect 避免误判（短中文如"今天"会被判为韩语）。
  - 翻译格式（aBER 2026-05-16 确认）：**只翻译非中/英/日语**。原文（去 hashtag 的 body）+ 空行（`\n\n`）+ 中文翻译，不加任何 emoji 或前缀符号。
  - **Hashtag 处理**：翻译前先将 hashtag 从 body 中剥离（`re.findall(r'#\S+', text)` 提取、`re.sub(r'#\S+', '', text)` 清除），翻译只作用于 body；翻译完毕后再将 hashtag 原样拼接在末尾（空格分隔）。
- **Image dedup**（2026-05-18 新增，2026-05-20 更新）：所有源（twitter/instagram/hashtag/fan）发送前用 perceptual hash (`imagehash.average_hash`, Hamming distance ≤10) 去重，跳过跨帖重复图片。函数链：`_compute_phash()` → `_is_duplicate_image()` → `_dedup_prepared()` → `_record_image_hashes()` → `_load_image_hashes()`/`_save_image_hashes()`。哈希存 `image_hashes.json`（上限500条）。全部图片重复的帖标记 `deduped` 状态（`sent_ids.json`）。`img_hashes` 在 `monitor_account()` 开头一次加载，传入各子函数。视频/非图文件用 MD5 前缀 `md5_` 做精确匹配。依赖 `imagehash` + `Pillow`（pip 已装）。
  - **人名保护**：`_protect_names()` 函数在翻译前将已知人名/品牌名（YEJI/ITZY/LIA/YUNA/CHAERYEONG/MIDZY/加藤小夏/小夏/Konatsu/Spotify 等）替换为占位符（`__NAME_0__` 等），翻译后用 `_restore_names()` 还原，防止 Google Translate 误翻（如 YEJI→野鸡、ITZY→ITZY 保持但可能被拆乱）。**必须在 `_format_post_text()` 中先 `_protect_names()` → `_translate_to_chinese()` → `_restore_names()`，保护列表在 `_PROTECTED_NAMES` 常量中，新增 idol 时需手动添加。
  - **示例（韩语）**：`📸 @lililina01 #YEJI\nITZY의 YEJI가 스포티파이 솔로 스트리밍 1위 차지!\n\nITZY 的 YEJI 在 Spotify 上独奏流媒体排名第一！\n原文 #黄礼志`
  - **示例（日语，不翻译）**：`🔍 @nisiosazane 加藤小夏 ×4\n昨日はNewBalanceの広告に...\n原文 #加藤小夏`
  - **依赖**：`pip install deep-translator langdetect`（已安装在系统 Python 3.13 中）
- **Caption 格式**（2026-05-16 最终确认版）：
  - 账号本人推文: `📸 {name} (X)` 或 `📸 {name} (IG)`，多图加 `×N`
  - hashtag推文: `📸 @{author}`（header 不带 #tag，避免与底部 `#{name}` 和原文自带 tag 三重重复——aBER 指出 `#剣道` 出现三次后修复），多图加 `×N`
  - fan账号推文: `🔍 {name} via @{fan_handle}`，多图加 `×N`，有视频用 `🎥` 替换 `📸`
  - 正文部分：`_format_post_text()` 处理——先剥离 hashtag（保留原文末尾），对 body 文本截取 300 字
  - 非中/英/日语言自动翻译：原文（去 hashtag）+ 空行 + 中文翻译，翻译不加任何 emoji 或前缀符号
  - hashtag 不参与翻译，原样保留在正文末尾
  - 底部: `<a href="url">原文</a> #{name}`
  - 示例（韩语）: `📸 @lililina01\nITZY의 YEJI가 스포티파이 솔로 스트리밍 1위 차지! 58.7M...\n\nITZY 的 YEJI 在 Spotify 上独奏流媒体排名第一！...\n原文 → #黄礼志`
  - 示例（日语，不翻译）: `📸 @nisiosazane ×4\n昨日はNewBalanceの広告に起用された...\n原文 → #加藤小夏`
- **贴吧标签**：每个账号自动生成 `#名字` 格式标签（如 #加藤小夏）

- ⚠️ **Hashtag 帖子无图片 BUG（2026-05-15 发现，2026-05-16 修复）**：`monitor_twitter_hashtag()` 改为直接发送（和 twitter/fan 一样用 `send_single`/`send_album`），不再经过 LLM 评估。所有通过的 hashtag 帖子自动带图发到频道。sent_ids.json 中的 hashtag 条目现在也有 `count` 和 `author` 字段。
- ⚠️ **SNS Monitor cron 不再往频道发调试日志（2026-05-15 修复）**：deliver 从频道改为 aBER DM (`telegram:5143065116`)。脚本直接发内容到频道，LLM 只做状态汇报（1-2句话确认），不再往频道发筛选日志、内部状态等。之前 LLM agent 会把"筛选结果"、"已记录到sent_ids.json"、"候选"等调试信息发到频道。
- **SNS Monitor cron deliver changed to aBER DM** (`telegram:5143065116`, 2026-05-16): The script now sends content directly to the channel. The LLM agent only provides a brief status summary (1-2 sentences), not full logs. Previously the agent was sending debug logs, screening results, and internal state to the channel.
- ⚠️ **Testing discipline (2026-05-16 reinforced)**: ALL previews/tests MUST go to @orien_dev (`-1003993864069`), NEVER to @OrienDaily (`-1003939091309`). On 2026-05-16, a translation preview was mistakenly sent to the production channel. Always use the dev channel ID for testing, and confirm with aBER before sending to production.
- ⚠️ **YAML null vs Python None pitfall (2026-05-21 found)**: `config.yaml` 中 `twitter: null` 读入 Python 是 `None`，不是 `""`。`account.get("twitter", "")` 对 `None` 返回 `None`（因为 key 存在，默认值不生效），导致后续 `.lower()` 报 `AttributeError`。正确写法：`account.get("twitter") or ""`。这个 bug 在新增 hashtag-only 账号（如剣道，`twitter: null`）时触发——hashtag 搜索会跳过 author 检查但在 own_tweet 过滤里调了 `.lower()`。
- ⚠️ **Telegram HTML parse error from raw text (2026-05-22 fix)**: Tweet text can contain `<tunnel>`, `<3`, or other HTML-like fragments that Telegram's HTML parser treats as tags, causing `Bad Request: can't parse entities: Unsupported start tag "tunnel"`. Fix: `_escape_caption()` function in `_send_posts()` — extracts intentional `<a href>` links, escapes everything else with `html.escape()`, then restores the intentional links.
- ⚠️ **`tg_send` timeout reduced (2026-05-22)**: Was 120s per request — one slow Telegram API call could hang the entire monitor run for 2+ minutes. Reduced to 30s to prevent cron timeouts.
- ⚠️ **SNS monitor 总时限防死锁（2026-06-06 修复）**：cron 外层约 120s，`monitor.py` 内部现在用 `RUN_BUDGET_SECONDS=105` 做软预算；gallery-dl 单次最多 35s，ffmpeg 转码最多 45s，剩余预算不足时跳过重视频/后续 hashtag/account，避免一个 4K 视频转码或热门 hashtag 把整轮拖死。若要调整，用环境变量 `SNS_MONITOR_BUDGET_SECONDS`，不要把单个 subprocess timeout 重新放大到 300s。
- ⚠️ **`hashtag` config field supports list type (2026-05-22)**: For multi-hashtag accounts (like MLB日本選手 tracking 大谷翔平+山本由伸+Ohtani etc), `hashtag` can be a YAML list instead of a single string. The code iterates over each tag, downloading and sending posts. Use this when one topic spans multiple hashtags.
- ⚠️ **Caption HTML escape pitfall (2026-05-22)**: Tweet text often contains `<tunnel>`, `<3`, or other angle-bracket fragments that Telegram's HTML parser treats as tags → `Bad Request: can't parse entities: Unsupported start tag "tunnel"`. Fix: `_escape_caption()` in `_send_posts()` extracts intentional `<a href>` links, runs `html.escape()` on everything else, then restores the links. This is applied centrally in `_send_posts()` before sending to Telegram.
- ⚠️ **`hashtag_keywords` config field for content-based filtering (2026-05-22)**: New optional config field per account. When set, hashtag posts are only sent if their text or author matches at least one keyword. Used for 剣道 (news-only: 大会/試合/優升/選手権 etc) and MLB日本選手 (player names: 大谷/Ohtani/Yamamoto etc). Without `hashtag_keywords`, all engagement-passing posts are sent (original behavior for 加藤小夏/黄礼志).
- ⚠️ **langdetect 短文本误判（2026-05-21 确认）**: `langdetect.detect()` 对短中文文本（<4字符）会误判为韩语或其他语言。改用 `detect_langs()`（返回概率列表取第一个）并进行双保险：1) 文本长度 <4 直接 `return False`（不翻译）；2) 排除列表包含 `zh-cn/zh-tw/zh/ja/en`，不仅排除中文。
- ⚠️ **Manual testing hashtag posts already in archive**: gallery-dl 的 `--download-archive` 和 `sent_ids.json` 都会记录已下载/已发送的帖子。要重新发送已归档的帖子测试效果，要么手动清除 archive/sent_ids 中的对应记录，要么直接调用 `monitor._send_posts()`/`send_album()`/`send_single()` 绕过发送逻辑——但注意 Path vs str 对象兼容性（`send_album` 内部对 filepath 调用 `.suffix`，必须传 Path 对象不能传 str）。
- **翻译人名保护**（2026-05-16 发现）：Google Translate 会把韩文/日文人名翻成中文汉字（YEJI→野鸡、小夏→KonatsuKato），必须在翻译前用 `_protect_names()` 将人名替换为占位符，翻译后再用 `_restore_names()` 还原。保护列表在 `_PROTECTED_NAMES` 常量中，新增 idol 时需手动添加。：`🈳`（U+1F233 全角汉字替代）在 caption 中不显示；`｜`（全角竖线 U+FF5C）也被吞；`»`（右书名号）可显示但风格不满意。最终方案（aBER 2026-05-16 确认）：翻译和原文之间**空一行纯换行**，不加任何前缀符号或 emoji。格式：原文\n\n翻译。

## 修考复习推送（CS / Security / 日本語）

三条独立 cron 分别推送，全部发到 @OrienDaily 频道。

### ⚠️ 知识点选题去重机制

目前没有自动去重文件。每次 cron 执行时，agent 需要读取 `<HERMES_HOME>/sessions/` 下的历史 session JSON 重建已推送主题列表——这既慢又不可靠。

**历史选题记录**保存在 `references/cs-topic-history.md`，包含 2026-05 月所有 CS 知识点标题和方向分类。cron agent 应在选题前先查阅此文件，并在推送成功后追加新条目。

**session 文件命名规则**：`session_cron_{cron_id}_{YYYYMMDD}_{HHMMSS}.json`，其中 CS cron ID 为 `6a436d968b3c`。搜索 glob：`<HERMES_HOME>/sessions/session_cron_6a436d968b3c_*.json`。读取最新几条 session，取 assistant 消息的首行即可提取标题。

**方向分布注意**：OS/Linux 内核方向已偏重，后续应优先从离散数学、纯算法、计算机网络方向选题。详见 `references/cs-topic-history.md` 底部的选题指引。

### CS 知识点（Cron `6a436d968b3c`，12:00 JST / 03:00 UTC）
- 领域：算法、数据结构、OS、网络、编译原理、体系结构、离散数学、**开发基础技能**（Git 版本控制、CI/CD 流水线、GitHub/GitLab 工作流、Linux 命令行、Shell 脚本、Docker 容器化、SSH 与远程运维、Make 与构建系统）。**不含数据库**（aBER 当前不涉及）
- 每天 1 条，固定不连续重复同一细分方向
- 写法：自然叙述（有起承转合），禁止堆 bullet points。用直觉引入→原理讲解→课后题→易混淆点
- 配图：只在架构/流程/数据结构等图解有帮助时才生成，纯概念不配图。用 GPT Image 2（model: `gpt-image-2`，API 在 `<HERMES_CONFIG>`）
- 格式：`🔑 **标题** ... 🧪 课后一题 ... ||答案|| ... 💡 易混淆点 ... #CS`（tag 在末尾，剧透用 `||text||` Markdown 语法）
- **禁止 ASCII 图和字符画**（aBER 明确说 Telegram 里会乱）

### Security 知识点（Cron `623d0b760cfb`，14:00 JST / 05:00 UTC）
- 同 CS 格式，领域：密码学、网络攻防、Web安全、逆向工程、恶意软件、身份认证、安全协议、漏洞原理、安全工具原理
- 课后题格式不同：场景分析题，末尾 `💡 核心记忆`（不是"易混淆点"）
- Tag: `#Security`

### 日本語知识点（Cron `9da28bfde085`，16:00 JST / 07:00 UTC）
- 三类轮换：A.学术日本語文型 B.技術日本語読み方 C.面接・会話日本語
- 写法：自然叙述，例句用 CS/Security 场景，读み方用假名不用罗马字
- aBER 明确说"不要讲読み方那种"（技术词汇读法单独发可以，但不要整条都在讲易混读音）——优先学术文型和面接表達
- 格式：`📚 **标题** ... 💡 記憶ポイント ... #日本語`（tag 在末尾）

### ⚠️ 语言硬规则

- **频道内容只允许简体中文、日语、英语三种语言**——aBER 2026-05-13 明确要求
- **绝对不能使用繁体中文（繁體）**——「神諭→神谕」「體→体」「鏈→链」「點→点」「極其→极其」「洩露→泄露」等都是常见繁体混入
- **知识点 cron 的 prompt 里必须包含语言限制声明**
- 所有频道推送一律简体中文

### 通用写法规则（aBER 2026-05-10 反馈）
- **自然叙述风格**：aBER 说"全都是结构化的文章并没有像自然语言一样有上下的承接"——必须有起承转合，不要堆 bullet points
- **Tag 在末尾**：aBER 要求 tag 放最后，不放标题前面
- **不提"修考"**：aBER 说提到修考让人脱离技术学习的方向，改成自然的技术学习内容
- **答案用 Telegram 遮罩格式**：Markdown 模式下用 `||text||`，**不要用** `<tg-spoiler>text</tg-spoiler>`（那是 HTML parse_mode 的语法，Hermes send_message 和 cron delivery 默认 Markdown 模式，`<tg-spoiler>` 会被当成纯文本显示）
- **配图用 AI 模型**：不用 matplotlib（画出来太粗糙），用 GPT Image 2 生成 Catppuccin Mocha 配色的 flat vector infographic
- **不是每条都配图**：只有架构/流程/图解类才配，纯概念讲解不发图

### 频道与测试

- 测试频道：`@orien_dev`（ID: `-1003993864069`）
- 正式频道：`@OrienDaily`（ID: `-1003939091309`）
- 默认发正式频道，测试新格式用 @orien_dev

## References

- **[Spotify & Deezer API Notes](references/spotify-deezer-api.md)** — Spotify 403 封锁问题、Deezer API 用法、封面图获取链路、sendPhoto caption HTML 限制
- **[去重 Bug 诊断](references/dedup-bug-2026-05.md)** — 先截取再过滤 vs 先过滤再截取的根因分析、修复记录、通用教训
- **[日报 Digest 格式](references/daily-digest-format.md)** — 早间日报单条消息格式（#News + 编号列表 + 来源链接）、cron 流程
- **[日报卡片设计规范](references/card-design-spec.md)** — 1200×630 布局图、Catppuccin 色值表、字体栈（Inter Display + 霞鹜文楷）、刊号机制、CLI 用法
- **[Daily Song DJ 详细文档](references/daily-song-dj.md)** — 推歌 cron 完整操作参考：Spotify OAuth、风格轮换、编译过滤、DJ intro 提示词、历史去重、pitfalls（吸收自 daily-song-dj skill）
- **[Daily Song 格式和标签](references/daily-song-format.md)** — 推歌消息格式模板、标签池、Spotify 链接验证规则、MusicBot-Go 未来计划（吸收自 telegram-channel-management skill）
- **[知识点推送详细文档](references/study-review.md)** — CS/Security/日本語 三类知识推送的完整操作参考：写作风格、各类内容规范、Cron 配置、发送方式、pitfalls（吸收自 study-review skill）
- **[CS 选题历史](references/cs-topic-history.md)** — 2026-05 月 CS 知识点已推送标题与方向分布统计、选题去重指引
- **[SNS Monitor 详细文档](references/sns-monitor.md)** — 聚光灯快报 cron 完整操作参考：账号配置、架构、gallery-dl pitfalls、视频转码、多图相册、hash 标签监控、what doesn't work（吸收自 sns-monitor skill）
- **[Image Dedup & Translation](references/image-dedup-translation.md)** — Perceptual hash image dedup implementation (imagehash + Hamming distance ≤10), auto-translation format (langdetect + deep-translator), name protection (_protect_names/_restore_names), pitfalls (TG emoji swallowing, hashtag stripping)
- **[Translation Name Protection](references/translation-name-protection.md)** — `_protect_names()`/`_restore_names()` 函数详解：防止 Google Translate 误翻人名（如 YEJI→野鸡），`_PROTECTED_NAMES` 列表维护方法
- **[Telegram Channel Ops 详细文档](references/telegram-channel-ops.md)** — Telegram 频道管理参考：Bot 添加、频道 ID 发现、sendPhoto/sendMessage/sendMediaGroup 代码模板、Cron 投递规则、rate limiting、视频转码（吸收自 telegram-channel-management skill）
- **[Cobalt 自托管配置](references/cobalt-setup.md)** — Cobalt API 服务器配置、启动脚本、JWT secret、健康检查、Instagram 下载用法（吸收自 sns-monitor skill）
- **[频道 ID 发现日志](references/channel-id-discovery.md)** — 私有频道 ID 发现方法的完整调试日志：什么方法失败、什么方法成功（吸收自 telegram-channel-management skill）
- **[API 访问测试](references/api-access-testing.md)** — Telegram Bot API 访问测试命令和结果（吸收自 telegram-channel-management skill）
- **[消息格式示例](references/format-examples.md)** — Orien Daily 消息格式：已批准格式和被拒绝格式（吸收自 telegram-channel-management skill）
- **[OrienDaily Dev Manual Preview Jobs](references/orien-daily-dev-manual-preview.md)** — safe dev/manual preview workflow for 朝刊/晚刊; production and dev cron split, parked schedules, sync rules, and 2026-07-12 production misfire lesson
- **Rich Message footer tag rule（2026-08-03 aBER确认）**：早报/晚报 Rich Message 末尾不再写 `频道：@OrienDaily`。正式与 dev/manual 模板都应使用内容 tag：早报末尾写 `#早报`，晚报末尾写 `#晚报`。旧已发布 Rich Message 不补改；如果用户要求修改旧 Rich 消息，先按 `oriendaily-cron-safety` 的 Rich 编辑限制在 dev 验证，不能用 `editMessageText` 破坏 Rich 布局。
- **[2026-06-01 朝刊 U+2060 与空行修正](references/morning-digest-u2060-and-spacing-2026-06-01.md)** — 早报 cron 被不可见 Unicode 拦截的修复、raw JSON sanitize 验证命令、补发预览流程、aBER 确认的紧凑空行版式
- **[Cron Delivery Debug Log (2026-05-13)](references/cron-delivery-debug-2026-05.md)** — 8-bug chain discovery: origin delivery, wrap_response header, 繁体中文, CLI args in script field, spoiler format, bot token location, missing monitor script, production channel testing pitfall. All fixes documented with before/after config table.
- **[Cron 配置 Bug 记录](references/cron-config-bugs.md)** — 脚本路径/symlinks、skill 名称、provider 配置、sent_ids 嵌套、Dida365 时区、deliver:origin 丢失消息（含 sns-monitor）、script 不支持 CLI 参数、wrap_response header、Telegram 遮罩格式、hashtag 阈值过高（已降为10）、手动测试直发生产频道、sns-monitor deliver 修复等 bug（吸收自 telegram-channel-management skill）
- **[sent_ids 格式修复](references/sent-ids-format-fix.md)** — 三次 incident 的根因分析：嵌套 dict、gallery-dl 目录结构、格式不一致（吸收自 telegram-channel-management skill）
- **[RSS 数据源](references/rss-sources.md)** — 13 个活跃数据源 + 配置失败源 + Atom/RSS 格式说明（吸收自 telegram-channel-management skill）
- **[Web 搜索技巧](references/web-search-techniques.md)** — Japanese 内容搜索、Twitter/X 数据抓取、Instagram scraping、Pillow 图片处理、cron exfil_curl 限制（吸收自 telegram-channel-management skill）
- **[ASR/Groq 配置](references/asr-groq-config.md)** — Groq Whisper STT API 配置、测试代码、语言选择（吸收自 telegram-channel-management skill）
- **[Telegram Bot API 参考](references/telegram-bot-api.md)** — Bot API 调用代码模板、token 读取、HTML 格式要求（吸收自 study-review skill）

## Scripts

- **[orien_daily_card.py](scripts/orien_daily_card.py)** — 头图卡片生成脚本（Catppuccin 配色）
- **[konatsu_monitor.py](scripts/konatsu_monitor.py)** — SNS 监控增量脚本（吸收自 sns-monitor/telegram-channel-management）
- **[orien_daily.py](scripts/orien_daily.py)** — 日报发送脚本（吸收自 telegram-channel-management）
- **[orien_daily_fetch.py](scripts/orien_daily_fetch.py)** — 多源新闻抓取脚本（吸收自 telegram-channel-management）

## 频道评论区

频道 `@OrienDaily` 绑定了讨论群 `-1003333285944`（Orien Daily Chat）。Bot 已加入讨论群并为管理员。

**但自动评论目前不可行**：讨论群未开启话题模式（`is_forum: False`），Telegram 的频道评论机制需要群开启话题（forum/topics）才能让 Bot 通过 `message_thread_id` 在帖子下创建评论线程。未开启话题时，Bot 发到群里的消息只是普通群消息，不会挂到频道帖子下方。

已尝试过的方案（均失败）：
- `reply_parameters` 传入频道帖子的 `message_id` + `chat_id`：消息发到了群里但不显示为评论
- `message_thread_id` 传入各种 ID：要么无效要么发成普通群消息

**如果要启用评论**：需在 Telegram 群设置里开启"话题"功能，之后每条频道推送会自动在群里创建话题，Bot 可在对应话题下回复实现评论。

## 推送目标

- DM 预览：`deliver: "telegram:5143065116"`（早晚报使用，脚本通过 Bot API 直接发送到频道）
- 频道推送：`deliver: "telegram:-1003939091309"`（知识点 cron 使用，系统自动投递）
- 推歌：`deliver: "telegram:-1003993864069"`（测试频道，每日歌曲脚本直接发频道做测试）
- 知识点（CS/Security/日本語）：`deliver: "telegram:-1003939091309"`（⚠️ 之前用 `origin` 有问题，2026-05-13 改为直接发频道，prompt 移除 send_message 指令）

⚠️ **调试流程**：如需调试知识点 cron，先将 deliver 改为 `telegram:-1003993864069`（@orien_dev），验证通过后改回正式频道。绝对不能对正式频道 cron 执行 `run`。