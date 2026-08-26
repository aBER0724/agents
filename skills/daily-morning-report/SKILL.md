---
name: daily-morning-report
description: 每日晨报生成 — 为 aBER 在东京备考修士定制，包含待办、打卡状态、天气、倒计时、日语语法点
version: 1.0
tags: [daily, morning, report, telegram, tokyo]
---

# 每日晨报生成

## 触发条件
- 每日东京时间 6:50 (UTC 21:50)
- 发送到 Telegram

## 报告内容

### 0. 读取技能参考文件（ grammar 点等）
⚠️ **必须用 `skill_view(name='daily-morning-report', file_path='references/jlpt-grammar-points.md')` 读取语法参考文件。** 同样可用 `skill_view(name='daily-morning-report', file_path='references/jlpt-vocabulary-kanji.md')` 获取語彙・漢字参考文件（近义词辨析、学术词汇、易混淆读音）。`read_file` 返回的格式每行带行号前缀（`1|...`），会破坏 markdown 表格解析。`skill_view` 返回干净的 markdown 内容，可以正确解析。

如果 `skill_view` 也不可用，硬编码语法点列表作为兜底。

### 1. 今日待办
从滴答清单的所有项目获取未完成任务，按紧急度分层显示：

**必显**（无条件显示）：
- 有截止日期且距今3天内的任务
- 优先级 🔴(5) 或 🟡(3) 的任务
- 🎓JP Master、🗣️Language 项目下的所有未完成任务

**排除（永不显示在待办列表中）**：
- 🗣️Language 项目下的日语/英语打卡任务（标题含「打卡」「单词」）—— 打卡状态在专门模块显示
- 语校课程类任务（标题含「课程」「授業」「クラス」或 content 含课表/日程内容）—— aBER 自己知道课表，不需要晨报提醒

**按忙碌度显隐**（当天必显项≤3条时显示，>3条时隐藏）：
- 无优先级、无截止日期的常规任务
- 优先级 🔵(1) 的任务

任务显示时，如果任务有 `content` 字段且包含课表/日程内容，应提取关键信息一并展示——**但仅限于非课程类任务**。语校课程类任务（标题含「课程」「授業」「クラス」或 Language 项目下的打卡任务）不在待办列表中显示，因为打卡状态有专门模块，课程aBER自己知道。

显示格式示例：
```
📋 今日待办
  🔴 TOEIC 托业考试（4月19日）⚠️ 2天后
  🔴 Paypay カード还款 ⚠️ 明天
  🟡 日语单词打卡（Anki）
  🟡 英语单词打卡（不背单词）
  知识库 ← 可选，当天不太忙时显示
```

### 2. 打卡状态

**首选方式：运行晨报统计脚本 + 打卡检查脚本**

**步骤一：运行晨报统计脚本**（先把昨天的最终 Anki 数据写入 Dida365）
```bash
cd <HOME>/ticktick-mcp && uv run python3 $HERMES_HOME/scripts/dida365_write_morning_stats.py
```
输出格式：`RESULT:ja_update=ok/not_found|yesterday_anki=YYYY-MM-DD:N|streak=S|en_yesterday=done/missed/api_error|date=...`

**步骤二：运行打卡检查脚本**（验证今天打卡状态并自动完成）
```bash
python3 $HERMES_HOME/scripts/dida365_check_daka.py
```
输出格式：`RESULT:ja=done/pending/na|en=done/pending|anki=N | 连续N天 | 新卡X/学习中Y/待复习Z | ja_auto_completed | en_auto_completed`

**关键设计**：
- Anki 卡片数在**今天检测到打卡时不写入** Dida365（只标记完成），因为用户会继续刷
- **第二天早上**才通过晨报统计脚本写入最终统计到已完成的日语待办
- 英语打卡通过**不背单词 API** 验证（learnywhere.cn），不再仅看 Dida365 任务状态
- 脚本内部已处理 AnkiConnect API 调用、时区问题、streak 计算逻辑

**打卡验证数据来源**：
- **JA（日语/Anki）**：通过 `anki-cli`（xbghc/anki-cli）同步 AnkiWeb 后直接读取本地 `collection.anki2` SQLite 数据库的 `revlog` 表。不依赖 AnkiConnect，不需要桌面端运行。
- EN（英语/不背单词）：learnywhere.cn `/api/bb/dashboard/calendar/search`
  - 只有当响应结构完整，且 list 中**明确包含目标日期记录**时才可判断
  - 目标日期记录中 `signin=1` 或 `today=1` = 当天已打卡
  - 目标日期记录存在但二者都不是 1 = 当天未打卡
  - API 失败、sid/cookie 过期、`data_body` 缺失、`list` 不是数组、目标日期缺失 = `api_error/na`，不能回退用 Dida365 任务状态判断
  - Dida365 任务只是提醒状态，不是英语学习事实来源

### 3. 东京天气

**天气获取方式优先级：Open-Meteo API → wttr.in JSON API → 跳过天气模块**

⚠️ **必须先尝试 Open-Meteo，只有 Open-Meteo 失败才用 wttr.in。** wttr.in 在 cron 环境中不稳定（2026-05 实测经常返回空响应），Open-Meteo 是唯一稳定可靠的方案。不要跳过 Open-Meteo 直接用 wttr.in。

### 天气方案一：Open-Meteo API（✅ 推荐，最稳定）
- URL: `https://api.open-meteo.com/v1/forecast?latitude=35.6762&longitude=139.6503&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum&timezone=Asia/Tokyo&forecast_days=1`
- Header: `User-Agent: Mozilla/5.0`（实测不加也能用，但加上更稳妥）
- 用 Python `urllib.request` 调用
- 返回数据：
  - `current.temperature_2m`: 当前温度 (°C)
  - `current.apparent_temperature`: 体感温度 (°C)
  - `current.relative_humidity_2m`: 湿度 (%)
  - `current.precipitation`: 当前降水量 (mm)
  - `current.weather_code`: WMO 天气代码
  - `current.wind_speed_10m`: 风速 (km/h)
  - `daily.weather_code[0]`: 今日天气代码
  - `daily.temperature_2m_max[0]`: 今日最高温
  - `daily.temperature_2m_min[0]`: 今日最低温
  - `daily.precipitation_probability_max[0]`: 今日最大降水概率 (%)
  - `daily.precipitation_sum[0]`: 今日总降水量 (mm)
- ⚠️ `current` 和 `daily` 是返回 JSON 的顶级字段，不是嵌套在 `data` 下

### 天气方案二：wttr.in JSON API（备选）

如果 Open-Meteo 不可用，尝试 wttr.in：
- URL: `https://wttr.in/tokyo?format=j1`
- Header: `User-Agent: curl/7.68.0`（否则可能被拒）
- 用 Python `urllib.request` 调用
- ⚠️ `current_condition[0].lang_zh` 不存在（会抛 KeyError），用 `weatherDesc[0].value` 获取英文描述后手动翻译
- wttr.in 天气描述中文速查：Patchy rain nearby → 间断小雨 | Light rain → 小雨 | Cloudy → 阴 | Partly Cloudy → 多云 | Sunny → 晴

**WMO 天气代码对照**：
| Code | 描述 |
|------|------|
| 0 | 晴 |
| 1 | 晴转多云 |
| 2 | 多云 |
| 3 | 阴天 |
| 45/48 | 雾 |
| 51-55 | 小雨/中雨/大雨 |
| 61-65 | 雨 |
| 71-75 | 雪 |
| 80 | 阵雨 |
| 95 | 雷阵雨 |

**穿搭建议规则**（基于最高温和降水概率）：
- 降水量 > 0 或 降雨概率 > 50%: 加「带伞☂️」
- 最高温 < 15°C: 厚外套🧥
- 最高温 15-20°C: 薄外套够了
- 最高温 20-25°C: 长袖或薄外套
- 最高温 > 25°C: 短袖即可👕
- 温差 > 10°C: 加「早晚温差大」提醒

**wttr.in 天气描述中文速查**：Patchy rain nearby → 间断小雨 | Light rain → 小雨 | Cloudy → 阴 | Partly Cloudy → 多云 | Sunny → 晴

⚠️ **不要用 browser_navigate 访问天气网站**（有 CAPTCHA 封锁风险）
⚠️ **wttr.in 在 cron 环境中不稳定**：经常返回空响应。如果 Open-Meteo 也失败再尝试 wttr.in。
⚠️ **Dida365 API 需要 SSL 跳过验证**：`ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE`（但实测大多数情况不跳过也能用，出现问题再加）

### 4. 修士备考倒计时

**倒计时数据源优先级**：
1. **Dida365 / TickTick 是唯一真源**：优先读取 🎓Master 项目里真实存在的考试、面试、合格发表、出愿节点任务；晨报倒计时必须和滴答清单对应。
2. 如果 Dida365 里有学校考试任务，就按 Dida365 任务标题与 dueDate 生成倒计时；不要使用本 skill 里的旧静态日期覆盖滴答。
3. Obsidian / admission-notes 只作为核对材料，不作为晨报倒计时真源。
4. 只有 Dida365 获取失败时，才用本 skill 的静态候选日期兜底，并在晨报中标注“滴答读取失败”。

**硬规则**：
- 只显示今天或未来的目标；已过去的目标一律隐藏，不写“已过 X 天”。
- 不要把不同学校合并成“8月笔试”；東科、名大、東理的考试日期不同，必须分开显示。
- 不要再显示已过期的上岡教授、SIT、JLPT 倒计时，除非今天仍未超过对应日期。
- 每次生成晨报时都重新按 JST 当天日期计算天数，不使用旧输出。

当前已确认的考试倒计时候选：
- 東京理科大学 創域理工 情報計算科学：2026-08-01 筆記試験 10:00-12:40；2026-08-02 面接 10:00〜
- 名古屋大学 情報学研究科 知能システム：2026-08-05 筆記試験；2026-08-06 口頭試問；2026-08-17 合格発表
- 東京科学大学 情報理工学院 情報工学系：2026-08-18 09:30-12:00 筆答専門試験

过期后自动隐藏的历史候选：
- 2026-07-05：JLPT N2
- 2026-06-26：SIT SSFS口述試験
- 2026-05-31：上岡教授面谈准备锚点

显示格式示例：
```
🎯 倒计时
- 東理筆記：距 8/1 还有 X 天
- 名大筆記：距 8/5 还有 X 天
- 東科筆答：距 8/18 还有 X 天
```

### 4.5 JLPT 倒计时
JLPT 2026年7月考试日期：2026年7月5日。仅在 2026-07-05 当天或之前显示；之后隐藏。

### 5. 每日一句日语
从 `references/jlpt-grammar-points.md`（N2/N1）、`references/jlpt-vocabulary-kanji.md`（語彙・漢字）中轮换选取。格式：
```
「语法句型」→ 中文意思 → 例句（日）→ 例句（中）
```
示例：
```
「〜わけではない」→ 并不是… → 彼が失敗したわけではない。→ 他并不是失败了。
```

## 输出格式模板

```
☀️ aBER 早安，[今天日期，日本时间]

📋 今日待办
- （排除语校课程和打卡任务后的待办列表）

📝 打卡状态
- 日语单词（Anki）：✅/❌
- 英语单词（不背单词）：✅/❌

🌤️ 东京天气
- [天气] | [气温]
- 穿搭建议：[建议]

🎯 倒计时
- 修士备考：距离 2026年8月1日 还有 XX 天
- JLPT：距离 2026年7月5日 还有 XX 天

📖 每日一句日语
- 「语法」→ 意思 → 例句（日）→ 例句（中）
```

## 滴答清单数据获取方式

**通过 TickTick MCP 工具获取数据**（不要用 curl 直连 API）：

使用 `ticktick` MCP server 提供的工具：
1. `get_projects` → 获取所有项目列表（替代 `GET /project`）
2. `get_project_tasks` → 获取指定项目的任务列表（替代 `GET /project/{id}/data`）
3. `get_all_tasks` → 获取所有任务（可一次性获取，但数据量大时建议按项目）
4. `get_tasks_due_today` → 获取今天到期的任务
5. `get_tasks_due_tomorrow` → 获取明天到期的任务
6. `get_tasks_due_in_days` → 获取 N 天内到期的任务
7. `search_tasks` → 按标题/内容搜索任务

**打卡状态获取**：
- 用 Python `urllib.request` 直连 Dida365 API 获取 🗣️Language 项目（`689760afe4b00140d089a89e`）的任务
- 标题含「日语」或「Anki」→ 日语打卡
- 标题含「英语」或「不背单词」→ 英语打卡
- ⚠️ **Dida365 API 不返回已完成任务（status=2）！** `/project/{id}/data` 只返回活跃任务（status=0）
- 打卡状态判断逻辑：**活跃列表中有该打卡任务 → ❌未完成；活跃列表中无该打卡任务 → ✅已完成**
- ⚠️ 因为 API 不返回已完成任务，不能用 status==2 判断。只能用「存在即未完成，消失即已完成」的逻辑
- ⚠️ 打卡任务可能有多天的重复记录（今天的和之前逾期的都在活跃列表中），需要全部检索
- 晨报中标注：「❌未完成（已过期X天）」比单纯写「❌未完成」更有信息量

**任务字段说明**：
- `status`: 0=未完成，2=已完成
- `priority`: 5=高(🔴)，3=中(🟡)，1=低(🔵)，0=无
- `dueDate`: 截止日期（ISO 8601）
- `timeZone`: 时区字段
- `repeatFlag`: 重复规则（RRULE 格式）

**注意**：
- ⚠️ 不要用 curl 直连 API，统一走 MCP 工具
- 滴答清单 API 不支持 `GET /task`（返回 500）
- 打卡任务可能没有 dueDate

**Cron 打卡脚本说明**：
- `dida365_write_morning_stats.py`：晨报前执行，写入昨天最终 Anki 统计到 Dida365 已完成待办，验证 BB 昨天打卡
- `dida365_check_daka.py`：随时可用，检测今天打卡状态并自动完成待办。JA 只 complete 不写 content；EN 通过 BB API 验证
- `dida365_create_daily.py`：06:00 JST 执行，清理过期任务（JA 用 Anki 验证，EN 用 BB API 验证）+ 创建今日待办
- 三个脚本在 `$HERMES_HOME/scripts/` 目录下，cron 中只写文件名

## 补充输出模块

### 6. 明日预告（可选）
如果明天有重要任务或考试，提前列出：
```
⚡ 明日预告
- 📝 4月23日 (木) 课程 【5課 漢字テスト】
- 芝浦工業大TAO（15:00截止）
```

### 7. 近期截止提醒（可选）
如果 2-3 天内有截止日期的文件/申请等，额外提醒：
```
📅 后天 4/24 截止提醒
- 履歴書（経歴書）
- 研究概要（A4 1頁）
- 研究計画書
- 毕業証明書・成績証明書
```

### 天气追加情報
tenki.jp 页面可获取：
- 黄砂飞来警告（如「黄砂が飛来する可能性」）
- 气象预报士的穿衣建议（如「朝は冷えているので服装で上手に調節してください」）
- 这些信息比 Open-Meteo 更丰富，值得在 browser 方案中加入

## Cron Job Configuration Pitfalls

1. **Script path must be filename-only.** Cron looks for scripts in `$HERMES_HOME/scripts/` (resolved to `<HERMES_HOME>/scripts/`). Never use absolute paths like `<HERMES_SCRIPTS>/` — that directory starts empty. If scripts move, create symlinks: `ln -sf <HERMES_HOME>/scripts/X.py <HERMES_SCRIPTS>/X.py`.

2. **Skills field must reference actual skill names.** The `skills` field in cron config is NOT optional decoration — it determines which skill context the agent loads. Wrong values like `native-mcp` or `web` cause the skill to be silently skipped, and the agent generates the report without any of the skill's detailed instructions (leading to wrong timezone conversions, missing modules, incorrect API calls, etc.). Correct values for this job: `["daily-morning-report"]`.

3. **Anki 数据获取方式**：所有 Anki 统计通过 `anki-cli`（xbghc/anki-cli）获取，同步后直接读取本地 SQLite `revlog` 表。不依赖 AnkiConnect 或桌面端。如果 `anki sync` 失败（网络问题），脚本会使用上次同步的本地数据并标注 `sync_error`。

4. **AnkiWeb sync protocol fallback** (when AnkiConnect is unavailable): AnkiWeb has no stats API, but the sync protocol can download the full .anki2 SQLite database (zstd-compressed). Steps: (1) POST https://sync.ankiweb.net/sync/hostKey with `{"u": "email", "p": "password"}` to get session key; (2) GET https://sync.ankiweb.net/sync/download?s=1&k=<key> to download db; (3) Decompress zstd → open as SQLite → query `revlog` table for review history. Alternative simpler approach: use Playwright+Chromium to login to AnkiWeb web UI and scrape deck due numbers (not review history — that's desktop-only). Credentials: stored in fact_store (tag: anki). Playwright is at `<HOME>/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome`, use `NODE_PATH=<HERMES_INSTALL>/node_modules`.

5. **Cron provider must match Hermes config**: news/song cron jobs had provider `openrouter` but Hermes main provider changed to `custom`, causing "No LLM provider configured" errors. Always verify cron provider matches current `$HERMES_HOME/config.yaml` before creating/updating jobs.

## 注意事项
- 所有时间使用日本时间 (JST, UTC+9)
- 风格简洁直球，不废话
- 查天气失败时跳过该模块
- 滴答清单 API 调用失败时标注"无法获取"
- 任务优先级：🔴=5(高) 🟡=3(中) 🔵=1(低) 无=0
- 截止日期临近的用 ⚠️ 标注天数："⚠️ 明天"、"⚠️ 2天后"。⚠️ 仅用于距今 ≤3 天的任务，不要给 5 天或更远的任务加 ⚠️。超过 3 天的任务只显示日期，不加警告符号。
- 当天紧急任务≤3条时，多显示一些常规任务；>3条时只显示紧急的

## Cron 环境数据获取的实际执行方式

Cron job 运行时，MCP 工具可能不在当前 toolset 中直接可用。推荐使用 Python 客户端直连方式：

**方式一：Python 客户端直连（推荐）**
直接 import TickTickClient，最简洁可靠：
```python
import sys
sys.path.insert(0, '<HOME>/ticktick-mcp')
import os
os.environ['TICKTICK_CLIENT_ID'] = 'btPxROvQ748BuS3bRy'
os.environ['TICKTICK_CLIENT_SECRET'] = 'ueLAVU6hyWY8%UU^f$d@^qy6adYN^x84'
os.environ['TICKTICK_BASE_URL'] = 'https://api.dida365.com/open/v1'
os.environ['TICKTICK_AUTH_URL'] = 'https://dida365.com/oauth/authorize'
os.environ['TICKTICK_TOKEN_URL'] = 'https://dida365.com/oauth/token'
os.environ['TICKTICK_ACCESS_TOKEN'] = '3f314b6c-5b46-4033-9fa1-fb88584fda05'
os.environ['TICKTICK_REFRESH_TOKEN'] = ''
from ticktick_mcp.src.ticktick_client import TickTickClient

client = TickTickClient()
projects = client.get_projects()        # list[dict] with id, name
for p in projects:
    data = client.get_project_with_data(p['id'])  # dict with tasks, completedTasks
    tasks = data.get('tasks', [])                  # active tasks (status=0)
```
⚠️ 环境变量必须在 `from ticktick_mcp.src.ticktick_client import TickTickClient` 之前设置

**方式二：urllib 直连 REST API**（无需 ticktick-mcp 代码库）
用 Python `urllib.request` 直连 Dida365 REST API：
1. 读取 access_token — 有两个来源：
   - Hermes config 中 `mcp_servers.ticktick.env.TICKTICK_ACCESS_TOKEN`（优先）
   - `<HOME>/ticktick-mcp/.env` 中的 `TICKTICK_ACCESS_TOKEN`
2. 使用 Python `urllib.request` 调用 Dida365 REST API（⚠️ `requests` 库可能不可用，用 stdlib）：
   - `GET https://api.dida365.com/open/v1/project` → 获取项目列表
   - `GET https://api.dida365.com/open/v1/project/{project_id}/data` → 获取项目任务
   - ⚠️ 必须创建 SSL context 跳过验证：`ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE`
   - Header: `Authorization: Bearer {access_token}`
3. 按 dueDate 过滤当天任务（注意时区转换：dueDate 是 UTC，需转 JST）
4. 打卡判断逻辑：活跃列表中有 = ❌未完成，无 = ✅已完成

**时区注意事项**：打卡任务的 dueDate 使用 `Asia/Shanghai` 时区（UTC+8），比 JST（UTC+9）晚1小时。过滤「今天」的任务时需要用 JST 日期匹配，否则可能出现日期偏移（如上海时区4/20的任务在JST已经是4/21）。

## mcporter 调用方式（Cron 环境）

Cron 环境下原生 MCP 客户端可能不可用，优先使用 delegate_task + Python requests 直连 API。
如需 mcporter，语法如下：

```bash
# 正确的调用语法（工具名不加前缀）
npx mcporter call --stdio "uv run --directory ~/ticktick-mcp -m ticktick_mcp.cli run" \
  --name ticktick get_tasks_due_today --output json

# 错误示例（不要加 ticktick. 前缀）
npx mcporter call ... ticktick.get_tasks_due_today  # ❌ 会报 "Unknown tool"
```

## 与 dida365-daily-task 技能的关系

Dida365 API 的详细文档（项目 ID、端点、时区陷阱、SSL 等）在 `dida365-daily-task` 技能中维护。本技能仅引用打卡检查脚本和任务获取逻辑，不重复 API 细节。如需查阅 API 端点、项目 ID、任务状态码等，请先加载 `dida365-daily-task`。

## Cron 与脚本配置陷阱

1. **Cron skill 名必须正确**：晨报 cron 的 skills 误配置为 `native-mcp` 和 `web`（不存在），被跳过后 prompt 缺失关键指引导致输出错误。正确配置：skills 应包含 `daily-morning-report`。
2. **Cron 脚本路径只用文件名**：cron 配置中只写 `dida365_write_morning_stats.py`，不用绝对路径。Hermes 自动在 `$HERMES_HOME/scripts/` 下查找。已发生事故：cron 路径写成 `<HERMES_SCRIPTS>/...` 但目录为空。已用 symlink `<HERMES_SCRIPTS>/*.py → $HERMES_HOME/scripts/*.py` 兜底，但 cron 配置应只用文件名。
3. **Anki 同步失败时的降级**：`anki sync` 可能因网络问题失败，脚本会使用上次同步的本地数据并标注 `sync_error`。不要把同步失败当成 critical failure，其余模块照常生成。
4. **Cron provider 必须与 Hermes 当前配置一致**：news cron 和 song cron 的 provider 误配置为 `openrouter`，但 Hermes 主 provider 已换为 `custom`，导致 "No LLM provider configured" 运行时错误。创建/更新 cron 时，必须检查 provider 与 `$HERMES_HOME/config.yaml` 中当前配置一致，不能硬编码过期的 provider。

## 已知问题

1. **时区偏移问题**：`get_tasks_due_today` 可能返回 0 任务，但 `get_tasks_due_tomorrow` 实际包含当天任务。建议同时调用两个接口，综合判断当天任务。

2. **重复签到任务**：Language 项目可能有重复的打卡任务（如两个"日语单词打卡"），需要去重显示。

3. **Status 字段**：`Status: Active` 表示未完成，`Status: Completed` 表示已完成（不是 status=2）

4. **Cron 环境下 MCP 工具不可用**：cron job 中 MCP 工具不在 toolset 中，`delegate_task` 也无法访问 MCP 工具。有以下三种获取 TickTick 数据的方案：

   **方案 A：Python 客户端直连（推荐，最简洁）**
   ```python
   import sys
   sys.path.insert(0, '<HOME>/ticktick-mcp')
   import os
   os.environ['TICKTICK_CLIENT_ID'] = 'btPxROvQ748BuS3bRy'
   os.environ['TICKTICK_CLIENT_SECRET'] = 'ueLAVU6hyWY8%UU^f$d@^qy6adYN^x84'
   os.environ['TICKTICK_BASE_URL'] = 'https://api.dida365.com/open/v1'
   os.environ['TICKTICK_AUTH_URL'] = 'https://dida365.com/oauth/authorize'
   os.environ['TICKTICK_TOKEN_URL'] = 'https://dida365.com/oauth/token'
   os.environ['TICKTICK_ACCESS_TOKEN'] = '3f314b6c-5b46-4033-9fa1-fb88584fda05'
   os.environ['TICKTICK_REFRESH_TOKEN'] = ''
   from ticktick_mcp.src.ticktick_client import TickTickClient
   client = TickTickClient()
   projects = client.get_projects()
   for p in projects:
       data = client.get_project_with_data(p['id'])
       tasks = data.get('tasks', [])
   ```
   ⚠️ 环境变量必须在 import TickTickClient **之前**设置，且切勿遗漏任何一个，否则会抛出 ValueError
   ⚠️ `get_projects()` 返回的是 list[dict]，每个 dict 含 `id` 和 `name`
   ⚠️ `get_project_with_data(id)` 返回含 `tasks`（活跃）和 `completedTasks`（已完成）的 dict

   **方案 B：urllib 直连 REST API**（无需第三方库，但代码更冗长）
   - 读取 access_token → `Authorization: Bearer {token}`
   - `GET https://api.dida365.com/open/v1/project` → 项目列表
   - `GET https://api.dida365.com/open/v1/project/{id}/data` → 项目任务
   - ⚠️ 必须创建 SSL context 跳过验证
   - ⚠️ `requests` 库可能不可用，用 stdlib `urllib.request`

   **方案 C：curl + json.loads（Cron 环境实测可行）**
   在 Hermes cron sandbox 中，可用 `terminal(command='curl -s ...')` + `json.loads(result["output"])` 直接调 API，比 urllib 更简洁：
   ```python
   from hermes_tools import terminal
   import json
   base_url = "https://api.dida365.com/open/v1"
   token = "3f314b6c-5b46-4033-9fa1-fb88584fda05"
   headers = f'Authorization: Bearer {token}'
   # Get projects
   r = terminal(command=f'curl -s -H "{headers}" "{base_url}/project"', timeout=15)
   projects = json.loads(r["output"])
   # Get project tasks
   for p in projects:
       r2 = terminal(command=f'curl -s -H "{headers}" "{base_url}/project/{p["id"]}/data"', timeout=15)
       data = json.loads(r2["output"])
       tasks = data.get("tasks", [])
   ```
   ⚠️ 每个项目一次 curl 调用，多个项目时注意总耗时

   **方案 C：mcporter CLI**（最不稳定，依赖 npx + node）
   ```bash
   npx mcporter call --stdio "uv run --directory ~/ticktick-mcp -m ticktick_mcp.cli run" \
     --name ticktick get_tasks_due_today --output json
   ```
   ⚠️ 工具名不加 `ticktick.` 前缀

4. **不背单词 API（BB）验证**：英语打卡不再只看 Dida365 任务状态，而是通过 learnywhere.cn API 查询 `signin`/`today` 字段。API 调用方式见 `dida365-daily-task` skill。⚠️ sid 可能过期需要刷新抓包

5. **Anki 卡片数写入时机**：不在检测到打卡时写入 Dida365（用户可能继续刷），而是在第二天早上通过 `dida365_write_morning_stats.py` 写入最终统计到已完成的 JA 待办

6. **Dida365 API `GET /project/data` 返回空**：不带 project ID 的 `/project/data` 端点返回 200 但 body 为空（0 bytes），不是错误。必须先 `GET /project` 获取项目列表，再逐个 `GET /project/{id}/data` 获取各项目任务。

6. **Dida365 API SSL 验证**：实测 `urllib.request.urlopen` 直连 `api.dida365.com` 不需要跳过 SSL 验证，开箱即用。如果遇到证书问题再加 SSL context skip，但大多数情况下无需特殊处理。

6. **wttr.in User-Agent 说明**：用 `terminal(command='curl ...')` 调 wttr.in 时，curl 自动发送 `User-Agent: curl/X.Y.Z`，无需手动添加。但用 Python `urllib.request` 调 wttr.in 时必须手动加 `User-Agent: curl/7.88.1` header，否则可能被拒绝。⚠️ `lang_zh` 字段在 j1 格式中不存在，会抛 KeyError。用 `weatherDesc[0].value` 获取英文天气描述后手动翻译中文。在 cron 环境中可以用 `terminal(command='curl -s "https://wttr.in/Tokyo?format=j1"')` 调用，然后 `json.loads(result["output"])` 解析。

7. **wttr.in JSON 字段速查**：`current_condition[0].tempC` (当前温度), `current_condition[0].FeelsLikeC` (体感温度), `current_condition[0].humidity` (湿度), `current_condition[0].weatherDesc[0].value` (英文描述), `weather[0].maxtempC`/`mintempC` (高/低温), `weather[0].hourly[i].chanceofrain` (逐时降雨概率%), `weather[0].hourly[i].tempC` (逐时温度)。

7. **打卡任务时区偏移**：打卡任务的 dueDate 使用 Asia/Shanghai (UTC+8)，比 JST 晚1小时。JST 4/21 06:50 时，上海时区的 4/20 任务可能在 JST 视角已逾期。过滤今日任务时应以 JST 日期为准。

8. **Dida365 API 不返回已完成任务**：`GET /project/{id}/data` 只返回 `status=0` 的活跃任务，`status=2`（已完成）的任务直接从响应中消失。

   ⚠️ **打卡状态判断 — 绝不能用 status 字段！必须用「存在性判断」逻辑：**
   ```
   # ❌ 错误！API 不返回 status=2 的任务，这个判断永远为 False
   if task['status'] == 2:
       checkin_done = True

   # ✅ 正确！遍历活跃任务列表：
   #  - 找到今日的打卡任务 → ❌未完成（还在活跃列表中）
   #  - 没找到今日的打卡任务 → ✅已完成（已从活跃列表移除）
   today_checkin_tasks = [t for t in active_tasks
     if '日语' in t['title'] and '单词' in t['title'
     and jst_date(t['dueDate']) == today]
   anki_done = len(today_checkin_tasks) == 0  # 没找到 = 已完成
   ```

9. **打卡任务日期过滤（重要修正）**：日常打卡任务的 dueDate 格式为 `2026-04-30T15:00:00.000+0000`，这是 UTC 时间，等于 JST 次日 00:00。**不能**用 `dueDate[:10]` 截取日期直接比较（那会得到 UTC 日期，比 JST 少一天）。正确做法：对 all-day 任务（`isAllDay=true` 且时间为 `T15:00:00+0000`），JST 日期 = UTC 日期 +1 天。对于其他时间，**必须结合 `timeZone` 字段判断**：

   ⚠️ **dueDate 时区核心规则**：API 返回的 dueDate 带 `+0000` 后缀，但 `timeZone` 字段标注了实际时区。当 `timeZone=Asia/Tokyo` 时，dueDate 里的时间**就是 JST**，不是 UTC。例如 `dueDate=12:00+0000` + `timeZone=Asia/Tokyo` = JST 12:00 中午，而不是 UTC 12:00 = JST 21:00。**只有 `timeZone=UTC` 或无 timeZone 时才 +9h 转换**。isAllDay=true 的全天任务 `15:00+0000` 仍代表整天。

   ❌ 错误：无脑 +9h → 语校课程显示成深夜、棒球赛显示成 21:00
   ✅ 正确：检查 task 的 timeZone 字段 → `Asia/Tokyo` → 时间就是 JST → 直接用

   ```python
   from datetime import datetime, timedelta
   
   def jst_date_from_task(task):
       """从任务获取 JST 日期，正确处理 timeZone"""
       due = task.get('dueDate')
       if not due:
           return None
       tz = task.get('timeZone', 'UTC')
       dt = datetime.strptime(due[:19], '%Y-%m-%dT%H:%M:%S')
       if task.get('isAllDay'):
           # 全天任务: 15:00+0000 代表 JST 当天整天
           return (dt + timedelta(days=1)).strftime('%Y-%m-%d')
       if tz == 'Asia/Tokyo':
           # timeZone=Asia/Tokyo: 时间就是 JST，不需要 +9h
           return dt.strftime('%Y-%m-%d')
       else:
           # UTC 或无 timeZone: 需要 +9h
           return (dt + timedelta(hours=9)).strftime('%Y-%m-%d')
   ```

10. **dueDate 时区后缀解析**：Dida365 返回的 dueDate 格式为 `2026-04-30T15:00:00.000+0000`，Python `datetime.fromisoformat()` 不识别 `+0000` 后缀（只接受 `+00:00`）。必须先做字符串替换：`due_date_str.replace('+0000', '+00:00')`，否则抛 `ValueError`。

11. **逾期打卡检测**：遍历所有活跃任务，找到 dueDate（转为JST后）早于今天的打卡任务，统计连续逾期天数。输出格式：「⚠️ 逾期提醒：Anki和不背单词 4/28-4/30 连续3天未打卡」

0. **Token 过期**：access_token 约49天过期，需重新 OAuth 授权并更新 config.yaml 和 .env 中的值。

12. **日本祝日检测**：晨报中可标注当天是否为日本祝日（如憲法記念日、文化の日等），尤其黄金周期间（4/29-5/5）提醒「黄金週」。简单祝日列表：4/29 昭和の日、5/3 憲法記念日、5/4 みどりの日、5/5 こどもの日。

13. **`_days_until` 计算必须对有 dueDate 的任务生效**：如果任务有 `_jst_date`（JST 日期字符串），`_days_until` 应为非 None 整数。生成报告时必须验证：有 dueDate 的任务一定有 `_days_until`，否则排序和 ⚠️ 标记会出错。常见 bug 原因：`jst_date_from_task` 返回了字符串但后续 `strptime` 解析失败，或 `_jst_date` 赋值后在 `optional` 分支丢失。

13. **今日任务为空的处理**：Dida365 API 返回的是每个项目的活跃任务列表。如果当天是祝日/周末且没有专门创建的当日任务，`get_tasks_due_today` 可能返回0条。此时应：检查所有活跃任务的 dueDate（转JST后），筛选出当天和逾期的任务一起显示。对于打卡类重复任务，only当天的记录有实际意义，逾期的是提醒补打卡。

补考科目对比见 Obsidian vault: `1-Project/MasterExam/MOC-MasterExam.md` 及 `募集要项/` 目录。aBER的每日时间模板详见 `references/aber-daily-schedule.md`。
- Cron job: `daily-morning-report` (UTC 21:50 = 东京 06:50)
- 发送目标: Telegram
- 使用工具: TickTick MCP（get_projects, get_project_tasks, get_tasks_due_today 等）, Python urllib（天气）