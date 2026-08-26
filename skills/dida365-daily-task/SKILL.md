---
name: dida365-daily-task
description: 管理 Dida365 每日打卡/循环待办与相关 cron。任务读写优先走官方 MCP（mcp__dida365__* / https://mcp.dida365.com）；本 skill 保留打卡脚本、Anki/BB 校验与出愿清单结构规则。
version: 2.0.1
tags: [dida365, ticktick, cron, daily-task, reminder, official-mcp]
---

# Dida365 每日任务管理

## 适用场景
每日打卡创建/检查、出愿类结构化待办、以及需要 cron 模拟“每天一条”的循环场景。
官方 MCP 已暴露 `repeatFlag`，但历史 Open API 时代循环字段常被忽略；**打卡类任务仍用 cron 每天创建**，不要赌 App 循环。

通用 MCP 配置与工具表见 skill：`ticktick-mcp`。

**任务管理默认规则**：aBER 说想做/改进度/完成某事时，必须实际改滴答清单（见 `ticktick-mcp`），不要只口头记下。本 skill 负责打卡与结构化清单细节。

## 所有写操作走官方 MCP
⚠️ **禁止直接调 Dida365 Open API 的写端点**（POST /task、DELETE 等）。
会话内优先调用 Hermes native 工具：
- `mcp__dida365__create_task`
- `mcp__dida365__update_task`
- `mcp__dida365__complete_task`
- `mcp__dida365__delete_task`
- `mcp__dida365__get_project_with_undone_tasks`
- `mcp__dida365__list_undone_tasks_by_time_query`
- `mcp__dida365__batch_add_tasks`

配置：
- URL: `https://mcp.dida365.com`
- env: `MCP_DIDA365_API_KEY`（`<HERMES_HOME>/.env`）
- config: `<HERMES_CONFIG>` → `mcp_servers.dida365`

cron/脚本若当前会话没有 MCP 工具，用 HTTP JSON-RPC 调官方 endpoint（token 从 env 读，不要写死）：
```python
import json, re, urllib.request
from pathlib import Path

def dida_token():
    text = Path('<HERMES_HOME>/.env').read_text()
    m = re.search(r'^MCP_DIDA365_API_KEY=(.+)$', text, re.M)
    if not m:
        raise RuntimeError('MCP_DIDA365_API_KEY missing')
    return m.group(1).strip()

def dida_call(tool, arguments=None, timeout=30):
    headers = {
        'Authorization': f'Bearer {dida_token()}',
        'Content-Type': 'application/json',
        'Accept': 'application/json, text/event-stream',
    }
    payload = {
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {'name': tool, 'arguments': arguments or {}},
    }
    req = urllib.request.Request(
        'https://mcp.dida365.com', data=json.dumps(payload).encode(),
        headers=headers, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

# create
# dida_call('create_task', {'task': {...}})
# complete
# dida_call('complete_task', {'project_id': '...', 'task_id': '...'})
# project undone
# dida_call('get_project_with_undone_tasks', {'project_id': '...'})
```
旧 `TickTickClient` / `jacepark12/ticktick-mcp` / OAuth access_token 路径已废弃，不要再 sys.path.insert 那套。

### 创建打卡任务 payload
```json
{
  "title": "日语单词打卡",
  "projectId": "689760afe4b00140d089a89e",
  "columnId": "6897610985f3d173d87b5e11",
  "content": "Anki 日语打卡",
  "priority": 0,
  "isAllDay": true,
  "startDate": "2026-04-17T00:00:00.000+0900"
}
```

### 任务状态
- 0 = 活跃
- 2 = 已完成
- -1 = Won't Do（⚠️ 禁用！在Dida365中会让任务从所有列表彻底消失，等于删除）

### 项目与列 ID
- 🗣️Language project: `689760afe4b00140d089a89e`
- JA 列: `6897610985f3d173d87b5e11`
- EN 列: `689761012b705173d87b5e00`
- 🎓Master project（原 🎓JP Master）: `6843bed587f951ab547dd260`
- 🎓Master / 勉強 section: `6a25f8af5323511a9830bfcb`

### 学习规划类待办放置规则
当 aBER 要求创建“学习任务 / 学习计划 / 第二天任务指定”这类待办时，默认放在 `🎓Master` 项目的 `勉強` section，不要放在项目根部或默认 section。创建 payload 必须显式写 `projectId` 和 `columnId`。这类任务应该是执行触发器，不是长计划：内容控制在 3 个具体学习任务、每个任务有可见产出，避免制造“漂亮但不可执行”的计划。

**自动每日学习清单已关闭**：cron `每晚创建明日学习任务规划`（`2023c18fc59b`，脚本 `dida365_create_tomorrow_study_plan.py`）已删除。不要重建，除非用户明确要求恢复自动规划；学习计划改由对话按需制定后写入滴答。

## Cron 方案（模拟循环）

每天东京 06:00（UTC 21:00）自动创建当日打卡任务，早于晨报（06:50）确保待办已存在：
- cron schedule: `0 21 * * *`（UTC）= 东京 06:00
- 创建前先检查当天是否已存在同名任务（避免重复）
- **同时清理过时打卡待办**：标题含「日语」「英语」且 startDate 不是今天的活跃任务会被删除，无日期的残留废任务也清掉

## 打卡验证闭环（三脚本协作）

打卡提醒（多时间点）和睡觉提醒已全部删除。当前方案是三脚本协作：

1. **check_daka.py**（由 cron 触发或手动执行）：
   - JA：查 Anki 今日复习数 > 0 → 找到当天日语打卡待办 → **只标记完成，不写 content**（因为用户可能继续刷卡片数会变）
   - EN：查不背单词 API signin 字段 → 只有明确验证打卡才自动完成；API 失败、登录态失效、目标日期缺失时返回 unknown，不回退看 Dida365 任务状态
   - 完成后把 JA task_id 写入 `/tmp/dida365_ja_task_id.txt`（格式：`日期:id`），供晨报脚本用
2. **create_daily.py**（06:00 JST，UTC 21:00）：
   - 查 Anki 历史数据验证过期 JA 任务（有复习则完成，无则删除）
   - 查不背单词 API 验证过期 EN 任务（有 signin 则完成，无则删除）
   - 创建当天的 JA 和 EN 打卡待办
   - ⚠️ EX 任务不再无脑 auto-complete，必须 BB API 确认才完成
3. **write_morning_stats.py**（06:50 JST，晨报前执行）：
   - 查 Anki 昨天的最终复习卡片数
   - 通过 saved task_id 或搜索找到昨天的 JA 待办（包括已完成的）→ 更新 content 为最终统计
   - 验证昨天的 BB signin 状态
   - 输出给晨报 cron 使用

**关键设计**：Anki 卡片数不在第一次检测到时写入，而是在第二天早上写入最终数据。因为用户会持续刷卡片数会变。

## Token 更新（官方 MCP）

官方 MCP 使用 `dp_...` token，不是旧 OAuth access_token。
1. 用户提供新 token
2. 写入 `<HERMES_HOME>/.env`：`MCP_DIDA365_API_KEY=...`
3. `HERMES_HOME=<HERMES_HOME> <HERMES_INSTALL>/bin/hermes mcp test dida365`
4. 会话 `/reload-mcp` 或 `/reset`
不要把 token 写进 skill 或脚本正文。

## 全部项目 ID

| 项目 | ID |
|------|-----|
| 🎓Master（原 🎓JP Master） | `6843bed587f951ab547dd260` |
| 🏫語校 | `69e36f46e4b00f7b016ae044` |
| 🇯🇵JP Stay | `686a3519e51ed10f43beb714` |
| 🗣️Language | `689760afe4b00140d089a89e` |
| 📟Dev | `68e5c54388dbd13345faec28` |
| 💼Work | `68e69ad1021a11231b7949b1` |
| ⚾Baseball | `68f637f2a8c5913a6d84540f` |

## Cron 脚本规则

- 脚本必须放在 `$HERMES_HOME/scripts/` 目录，cron 配置中只写文件名，不可用绝对路径

### 当前定时任务
| 时间(东京) | 时间(UTC) | 任务 | deliver | 脚本 |
|-----------|----------|------|---------|------|
| 06:00 | 21:00 | 创建当日单词打卡待办 + 处理过期任务 | local | dida365_create_daily.py |
| 06:50 | 21:50 | 每日晨报（含打卡验证 + Anki 统计写入） | telegram | dida365_write_morning_stats.py |
| 04:00 | 19:00(前一日UTC) | 最终打卡检查：确认昨日 Anki / 不背单词状态，未打卡则标 Won't Do，并保持雅思阅读循环任务 | telegram | dida365_final_daka_check.py |

⚠️ **不要再创建一天多次的打卡检查 cron**。aBER 不想白天频繁检查/自动勾待办；事实确认放在次日凌晨 04:00，一次性判断昨日是否完成。

### 打卡任务 tag 规则
- 单次「日语单词打卡（Anki）」必须带 tags: `日语`, `Anki`，放 `🗣️Language` 的 JA 列。
- 单次「英语单词打卡（不背单词）」必须带 tags: `英语`, `不背单词`，放 `🗣️Language` 的 EN 列。
- 「雅思阅读：读一篇英文长文」是循环任务，放 `🗣️Language` 的 EN 列，tags: `英语`, `雅思`。不要把它放进 🎓Master 或语校项目。

### 凌晨 04:00 最终检查语义
- Anki：查昨日最终卡片数和 streak；如果昨日卡片数为 0，昨日单次日语打卡待办改 `status=-1`（Won't Do / 不会做）。
- 不背单词：事实源是逆向 API 的 `signin` 记录，不是滴答待办勾选；如果明确未打卡，昨日单次英语打卡待办改 `status=-1`。
- 不背单词当前接口能稳定给 `signin/today/finish` 和连续/总天数，但没有可靠的“背了多少词/多少次”字段；禁止编造数量。
- 雅思阅读不要因为未打卡每天新建一次补偿任务；它应是一个独立的每日循环待办。检查脚本最多确认循环任务存在，不制造重复。

已删除的任务：打卡提醒①-④（12/15/18/21时）、提醒睡觉（23时）、每晚创建明日学习任务规划（`2023c18fc59b`）、一天多次打卡检查（`a3ee8ee8c7a0`）。

### 当前脚本
- **创建脚本**: `dida365_create_daily.py`（06:00 JST cron，创建今日打卡待办 + 处理过期任务；创建 JA/EN 单次打卡时必须写入 tags）
- **最终检查脚本**: `dida365_final_daka_check.py`（04:00 JST cron，检查昨日 Anki/BB；未打卡则把昨日单次任务改 Won't Do）
- **晨报统计脚本**: `dida365_write_morning_stats.py`（06:50 JST cron，写入昨日最终 Anki 统计到 Dida365）
- 脚本目录: `$HERMES_HOME/scripts/`（cron 配置中只写文件名，不可用绝对路径）

- 创建脚本逻辑：
  1. 查 Anki 历史数据（getNumCardsReviewedByDay），回溯7天
  2. 清理过期打卡任务：
     - JA：有 Anki 记录 → **先写入最终统计 content，再标记完成**（Dida365 项目数据隐藏已完成任务；complete 之后晨报脚本可能找不到它）
     - EN：查不背单词 API（只认 `signin=1`）→ 确认打卡则完成，否则删除；API unknown 时保留
  3. 创建今天的打卡任务（去重检查）
  4. 输出：`RESULT:created=...|stale=...|yesterday_anki=日期:卡数|streak=N|date=...`
- 检查脚本逻辑：
  - JA：Anki 今日复习数 > 0 → 只输出 `ja=done` / `ja_verified`，**不完成 Dida365 任务、不写 content**。原因：Anki 当天卡片数会继续变化，必须等第二天早上拿最终值。
  - JA task_id 写入 `/tmp/dida365_ja_task_id.txt`（格式：`日期:id`），供第二天早上兜底定位。
  - EN：查不背单词 API（只认 `signin=1`，禁止用 `today=1`）→ 打卡了就自动完成；API 失败时输出 `en=na`，不回退看 Dida365 活跃任务状态
  - 如果 Anki 查询失败，ja_status=na（不自动完成）
  - 输出：`RESULT:ja=done/pending/na|en=done/pending|anki=N | 连续N天 | ... | ja_verified | en_auto_completed`
  - ⚠️ 检查脚本是“当天验证，不最终归档”：JA 只验证，不完成；EN 可当天完成，因为 BB 打卡是布尔状态，不存在卡片数继续增长的问题。
- 晨报统计脚本逻辑：
  1. 查 Anki 昨日最终复习数、连续天数、牌组统计
  2. 读取 `/tmp/dida365_ja_task_id.txt` 找到昨天的 JA 待办 task_id（即使是已完成状态也能更新 content）
  3. 写入内容格式：`Anki打卡: YYYY-MM-DD 复习N张 | 连续N天 | 剩余: 新卡X/学习中Y/待复习Z`
  4. 验证昨天的 BB signin 状态
  5. 输出：`RESULT:ja_update=ok/not_found|yesterday_anki=...|en_yesterday=done/missed/api_error|date=...`

- 创建脚本可直接 `python3` 执行；新逻辑应读 `MCP_DIDA365_API_KEY` 并调官方 MCP，不要依赖 ticktick-mcp 包路径。

## 脚本依赖与执行

新脚本/改造脚本应只依赖标准库 + `<HERMES_HOME>/.env` 的 `MCP_DIDA365_API_KEY`，通过官方 MCP HTTP JSON-RPC 或 Hermes MCP 工具操作任务。
旧 cron 脚本若仍 import TickTickClient，属于待迁移债务；改的时候一次切干净，不要双轨。

## Anki 时区陷阱

`getNumCardsReviewedByDay` 返回的日期 key 不一定是 JST 日期！可能受 Anki 客户端本地时区影响。
**正确做法**：不要用 `by_day_dict.get(yesterday_jst, 0)` 硬查昨天，而是**回溯7天找最近有复习记录的日期**：
```python
for candidate in [yesterday_jst, yesterday_utc]:
    if candidate in by_day_dict and by_day_dict[candidate] > 0:
        last_study_cards = by_day_dict[candidate]
        break
if last_study_cards == 0:
    for i in range(2, 8):  # 再往前查6天
        check = (now_jst.date() - timedelta(days=i)).strftime("%Y-%m-%d")
        if check in by_day_dict and by_day_dict[check] > 0:
            last_study_cards = by_day_dict[check]
            break
```

## 连续天数（streak）计算

streak 从**最近学习日期**往前数，不是从固定的"昨天"开始：
```python
streak = 0
if last_study_date:
    check_date = datetime.strptime(last_study_date, "%Y-%m-%d").date()
else:
    check_date = now_jst.date() - timedelta(days=1)
while True:
    ds = check_date.strftime("%Y-%m-%d")
    if ds in by_day_dict and by_day_dict[ds] > 0:
        streak += 1
        check_date -= timedelta(days=1)
    else:
        break
```

## 过期任务处理逻辑（create_daily.py）

创建今日任务时，同步处理过期任务：
1. 非 task 的所有打卡任务按日期分类：今天的保留，其他都是 stale
2. **日语任务**：如果对应日期有 Anki 复习记录 → 标记完成（不写 content，晨报脚本写）；没有 Anki 记录 → 删除
3. **英语任务**：查不背单词 API 验证 → 打卡了标完成，没打卡删掉；API 失败时昨天 fallback 完成，更早的删除

4. 无 startDate 的废任务 → 删除

实际执行时：4/24和4/25的英语都标记完成，4/24和4/25的日语都标完成+注"未打卡"（因为没有对应日期的Anki记录可确认打卡）

## 删除任务
```python
# 正确端点
DELETE /project/{projectId}/task/{taskId}  # 返回 200/201/204
# 错误端点（不要用）：
# DELETE /project/{projectId}  → 返回 500
# DELETE /task/batch  → 端点不存在
```

## 滴答任务结构化清单规则（申请/出愿/资料核对类）

当把大学出愿、申请材料、资料核对等复杂清单写入 Dida365/TickTick 时，任务结构必须兼顾「可执行」和「可读」：

0. **先确认目标容器，不要把“待办”误写进 Obsidian**：用户说“参考 X 的出愿待办，把 Y 也列出待办”时，默认是 Dida365/TickTick 的 `🎓Master` 项目，不是 Obsidian 募集要项笔记。先用 `mcp__dida365__get_project_with_undone_tasks` / `search_task` 搜索既有 X 任务，读取它的粒度、日期范围、命名风格，再创建/更新 Y。
1. **不要凭旧笔记或旧 PDF 写日期**：Obsidian 里的募集要项链接可能是上一年度资料。写滴答前必须打开学校官网/当前募集要项，规范化目标为 `[年度] [入学時期] [入試区分] [課程] [専攻]`；旧年度只能作为结构参考，日期、必着/消印、材料清单必须来自当前官方来源。
2. **不要把所有事项塞进父任务 description**：父任务只保留入口链接、来源、总体说明。真正要跟踪的动作必须拆成子任务。
3. **不要把碎片规则拆成独立子任务**：如「不放送付状」「不用クリップ」「邮费足够」这类单项约束，不应单独成为子任务；它们属于对应阶段子任务的 description。
4. **子任务粒度 = 能独立执行的一步**：例如「Web出愿信息填写」「志望理由書写作」「英语スコアシート准备」「邮寄包组装」「到着/受理状态确认」。如果一个子任务标题不能让用户立刻知道要做什么，就继续拆；如果只是一个注意事项，就放 description。
5. **子任务 description 内用标准 Markdown checklist**：使用 `- [ ] xxx`，不要裸写 `[ ] xxx`，Dida/Markdown 识别和可读性更稳。
6. **日期范围用 `startDate + dueDate`**：出愿窗口这类跨度应设为区间（如 `2026-06-04T00:00:00.000+0900` 到 `2026-06-10T23:59:00.000+0900`），不要自作主张拆成一天内的日程块，除非用户明确要日内排程。
7. **时区必须显式写 `Asia/Tokyo`**：尤其是日本考试/出愿任务。TickTick API 回读可能以 UTC 存储，但 `timeZone` 应统一为 `Asia/Tokyo`，避免显示偏移。
8. **创建/更新用官方 MCP 的完整 task 对象**：显式写 `projectId`、`columnId`、`timeZone=Asia/Tokyo`、`isAllDay`、`startDate`、`dueDate`。不要回退裸 Open API，也不要用已废弃的 TickTickClient 瘸包装器。
9. **复杂 CJK/Markdown payload 先写成 JSON 或外部文件**：不要把大段中文/日文/Markdown checklist/全角符号塞进嵌套 shell heredoc + Python 三引号，容易在代码生成时变成语法错误。稳定做法：先用 JSON 序列化任务数组到 `/tmp/*.json`，执行脚本再读取 JSON 创建任务。
10. **批量创建前做去重签名，创建后回读验证**：搜索目标标题前缀（如 `名古屋报名`、`名古屋 0.`）避免重复创建；创建后再次 `get_project_with_data`，验证任务数量、标题、startDate/dueDate、timeZone。
11. **如果用户要求“再拆细一点”**：先判断用户要的是「更多动作项」还是「多层结构」。如果用户说“子待办的子待办 / 多层待办 / 放在阶段下面”，必须做成 `父任务 → 阶段子任务 → 动作级孙任务`，不要只把一级子任务数量从 13 条扩到 36 条。推荐阶段数 5-8 个，动作项 25-40 个。
12. **Dida365 支持二层 parentId，但更新 parentId 可能复制而不是移动**：创建测试任务时，POST 返回里可能 `parentId=None`，但回读 `/project/{id}/data` 会显示正确 parentId。把既有任务“移动”到新父级时，POST `/task` 带 `id + parentId` 可能产生同名副本，旧任务仍留在原 parent 下。操作后必须按 `title/id/parentId` 回读验证，若出现重复，删除旧 parent 下的重复动作项，只保留目标阶段下的那份。
13. **多层结构的验证口径**：最终必须验证：阶段任务数量正确且 `parentId=根父任务`；动作任务数量正确且 `parentId in 阶段ID集合`；直接挂在根父任务下的动作项为 0；同名动作项重复数为 0。只验证“创建成功”不够，那会漏掉复制型脏数据。
14. **年份纠错是整树操作**：用户说“东理/東理任务年份还是去年”，先定位父任务（标题常含 `東理 出願準備`），再读 `childIds`。父标题年度、content 出愿期、各阶段 start/due 一起改。别只改父标题。入学年（如 2027）与出愿年（常为前一年）要同时写对。
15. **“材料寄出去了全部打勾”**：完成材料准备到邮寄阶段即可；保留举件确认、受験票、考试准备。阶段 content 用 `- [x]` 标记已完成 checklist；阶段关闭用 `complete_task`/`complete_tasks_in_project`。

推荐结构：父任务 → 5-8 个阶段子任务 → 25-40 个动作级孙任务 → 每个动作任务 description 里放 `- [ ]` checklist。这样列表视图有分组，阶段能折叠，动作能推进。别把阶段和动作平铺在同一级，那是会制造拖延入口的垃圾结构。

## 批量操作模式
批量创建/删除时，循环调用单任务 API 即可（Dida365 无批量端点）。55个任务约60秒完成。

## 给既有任务追加核对清单

当用户说“在滴答清单里把某个报名/申请任务添加更多待办/确认项”，优先理解为**更新既有任务 content 为核对清单**，不要默认拆成多个子任务或新任务。尤其用户说“不要添加子待办/子任务/紫带搬”（语音识别可能误听）时：
1. 用 `get_projects()` 找项目；常见升学申请项目是 `🎓Master` (`6843bed587f951ab547dd260`)。
2. 用 `get_project_with_data(project_id)` 搜索标题/内容里的关键词定位现有任务。
3. 先读取现有 `content`，保留用户已经放进去的链接或备注。
4. 用 `update_task(project_id=..., task_id=..., title=原标题, content=新清单)` 更新；`title` 必传，避免 “task title is empty”。
5. 更新后再次 `get_project_with_data` 验证关键来源行或清单行存在。

Checklist 内容建议用 `[ ]` 行，Dida365 会比长段落更适合逐项核对；不要创建子任务，除非用户明确要求“拆成子任务/子待办”。

## 课程表批量创建模板
```python
# 每天4限合并为一个任务，时间 9:00-12:20
payload = {
    "title": f"{date_str} ({dow}) 课程",  # 或特殊日如"入学式"
    "projectId": project_id,
    "content": "\n".join([f"第{i}限: {periods[str(i)]}" for i in range(1,5)]),
    "isAllDay": False,
    "startDate": f"{date_iso}T09:00:00.000+0900",
    "dueDate": f"{date_iso}T12:20:00.000+0900",
    "timeZone": "Asia/Tokyo"
}
# 4限内容相同时（如休假日），标题直接写活动名，不展开
```

## 导出 ICS 日历文件

将项目任务导出为 .ics 格式，可导入 Google Calendar / Apple Calendar 等：

```python
import urllib.request, json
from datetime import datetime, timedelta

def parse_dt(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")

def escape_ics(text):
    if not text:
        return ""
    return text.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")

# API 返回 UTC 时间（+0000），需转成东京时间
jst_offset = timedelta(hours=9)

for task in tasks:
    start_dt = parse_dt(task['startDate']) + jst_offset
    end_dt = parse_dt(task['dueDate']) + jst_offset if task.get('dueDate') else start_dt + timedelta(hours=3, minutes=20)
    
    dtstart = start_dt.strftime("%Y%m%dT%H%M%S")
    dtend = end_dt.strftime("%Y%m%dT%H%M%S")
    
    lines.append("BEGIN:VEVENT")
    lines.append(f"UID:{task['id']}@dida365")
    lines.append(f"DTSTART;TZID=Asia/Tokyo:{dtstart}")
    lines.append(f"DTEND;TZID=Asia/Tokyo:{dtend}")
    lines.append(f"SUMMARY:{escape_ics(task['title'])}")
    if task.get('content'):
        lines.append(f"DESCRIPTION:{escape_ics(task['content'])}")
    lines.append("END:VEVENT")

# ICS 格式要求 CRLF 换行
ics_content = "\r\n".join(lines)
```

关键点：
- `startDate`/`dueDate` 是 UTC 时间（`+0000`），导出时加9小时转东京时间
- 课程详情在 `content` 字段，放 DESCRIPTION
- ICS 换行用 `\r\n`（CRLF）

### 不背单词（BB）判定必须保守

`check_bb_signin(date_str)` 只能在**明确拿到目标日期记录**时返回 True/False：
- 找到目标日期且 `signin=1` → `True`
- 找到目标日期但 `signin=0` → `False`
- HTTP/JSON 异常、登录态失效、`data_body` 缺失、`list` 不是数组、目标日期不在列表中 → `None`

`today=1` **不能**作为完成依据。2026-06-08 实测：用户明确没有打卡英语，但 BB API 返回过 `today=1`，旧逻辑把英语误判为 done 并自动完成了 Dida365 任务。事实源只能认 `signin=1`，不要认 `today=1`。

过期 EN 任务处理也必须保守：
- `True` → 可以标记完成
- `False` → 可以按未打卡处理
- `None` → 保留任务并输出 `EN:api_unknown_kept(...)`，不要自动完成，也不要删除

这是为了避免 sid/cookie 过期或接口返回空壳数据时，把“查不到”误判成“已打卡”或“未打卡”。

### API 端点
```
GET https://learnywhere.cn/api/bb/dashboard/calendar/search?sid={SID}&month=YYYY-MM&type=cur
```

### 认证
- `sid`：加密会话凭证，从抓包获取。可能过期，需刷新
- `Cookie`：`_bl_uid=xxx`

### 请求 Headers
```
User-Agent: LangeasyLexis/5.9.24 Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15
Accept: application/json, text/plain, */*
Cookie: _bl_uid=xxx
```

### 响应结构
```json
{
  "data_body": {
    "list": [
      {"date": "2026-05-09", "signin": 1, "today": 1, "finish": 0},
      {"date": "2026-05-08", "signin": 0, "today": 0, "finish": 0}
    ],
    "signin_continuous_days": 1,
    "signin_total_days": 203
  }
}
```

### 判定逻辑
- `signin=1` 或 `today=1` → 当天已打卡
- 当月数据用 `type=cur`，上月用 `type=prev`（**注意**：`type=prev` 返回的是请求月份的前一个月）
- 当月的 `signin` 字段可能延迟更新，`today=1` 是当天刚打卡的实时标记

### ⚠️ 陷阱
- **sid 会过期**：抓包获取的 sid 有效期未知，需要定期刷新
- **type=cur vs type=prev**：`month=2026-05&type=cur` 返回5月数据；`month=2026-05&type=prev` 返回4月数据
- **当月 signin 延迟**：已过去的月份 signin 字段稳定，但当月的日期可能全为0直到月结算。`today=1` 是唯一可靠的当天打卡标记

### 当前凭证（脚本中硬编码）
```python
BB_SID = "k0t5CNBsU5GDZc1N84CAy..."  # 从抓包获取
BB_COOKIE = "_bl_uid=qpmqLoj254O0sLa9zxI6qbm3tasj"
```

### 不背单词（BB）判定必须保守

BB API 的返回不能用“缺失=未打卡”这种垃圾逻辑。`check_bb_signin(date_str)` 必须三态返回：
- `True`：明确找到目标日期记录，且 `signin=1` 或 `today=1`
- `False`：明确找到目标日期记录，但 `signin=0` 且 `today=0`
- `None`：HTTP/JSON 异常、登录态失效、返回结构不完整、`data_body.list` 缺失、或目标日期不在列表里

`None` 只能表示“无法判断”，不能自动完成英语打卡，也不能当成未打卡删除。晨报应显示 `api_error` / `na`，让问题暴露出来。

### 过期打卡任务删除边界

清理过期打卡待办时，只允许操作 `🗣️Language` 项目里的日语/英语打卡任务：标题必须命中 `日语/英语` 且命中 `单词打卡/不背单词/Anki` 这一类关键词；不能碰其他项目，不能碰今天的任务。

批量删除必须先 dry-run 打印 `task_id/title/date/action`，确认待删集合只包含过期打卡任务后再执行删除。不要用 `Won't Do`：Dida365 里它接近“从列表消失”，可追踪性差。
- URL: `https://ankiconnect.aberrrrrrr.space/`，Key: `<LEGACY_WEBDAV_PASSWORD>`
- 必须加 User-Agent header（浏览器 UA），否则 Cloudflare 返回 403
- 依赖 Anki 桌面端处于打开状态
- **AnkiConnect 可能返回 HTTP 530**（Cloudflare 错误）：服务器偶尔不可达，脚本必须有 fallback——530 时跳过 Anki 统计，输出 `anki_error=HTTP 530`，不阻塞其他流程
- 打卡检查脚本 dida365_check_daka.py 输出格式：`RESULT:ja=done/pending/na|en=done/pending|anki=N | 连续N天`
- 独立统计脚本：`$HERMES_HOME/scripts/anki_stats.py`

## ⚠️ startDate 不可清除（API 硬限制）

Dida365 Open API **不支持清除 startDate 字段**：
- POST /task 设 `startDate=None` → **创建新任务**（不更新原任务），原任务保留
- POST /task 设 `startDate=""` → 创建新任务，startDate 被自动填为 dueDate 的值
- PATCH /task → 返回 500 "Request method 'PATCH' not supported"

**后果**：任何尝试把 startDate 清空的批量操作都会产生大量重复任务。

**正确处理方式**：
1. 接受 startDate 存在，把 startDate 设成和 dueDate 一样（在 Dida365 app 里显示为"全天任务"而非"时间段"）
2. 或者在 app 里手动编辑
3. 如果已经产生了重复，按 `startDate == dueDate` 判断新任务并删除，保留原始任务

**批量更新防重复流程**：
```python
# 更新后必须检查重复
tasks_by_title = {}
for task in project_data.get('tasks', []):
    if task.get('title') in target_titles:
        tasks_by_title.setdefault(task['title'], []).append(task)

for title, tasks in tasks_by_title.items():
    if len(tasks) > 1:
        # 保留原始任务（startDate != dueDate），删除新创建的
        for task in tasks:
            if task.get('startDate') == task.get('dueDate'):
                client._make_request('DELETE', f'/project/{pid}/task/{task["id"]}')
```

## Pitfalls
- **Dida365 POST /task 创建副本而非更新** — 传已有任务 ID 的 payload 会创建新任务（新 ID），原任务不变。PATCH/PUT 返回 500。更新必须用 TickTickClient 的 `update_task()` 或先 DELETE 再重建。2026-06 确认。
- repeatFlag 在 Dida365 Open API 中被完全忽略，无法设置循环任务
- Dida365 不返回 refresh_token，约49天过期需重新授权
- 删除任务需要 project_id + task_id 两个参数
- aBER 时区：东京 JST (UTC+9)，cron 用 UTC 需减9小时
- ticktick-mcp 路径：`<HOME>/ticktick-mcp`（非 ~/ticktick-mcp）
- CLI 只支持 `run` 和 `auth` 子命令，无 list-projects 等；任务操作需走 MCP 或直接 HTTP API
- 打卡创建必须在晨报之前完成（当前 06:00 创建 → 06:50 晨报）
- AnkiConnect `getNumCardsReviewedByDay` 返回 UTC 日期 key，不能硬查 yesterday_jst；必须回溯7天找最近有复习记录的日期
- streak 从 last_study_date 往前数连续天数
- 前一天没 Anki 记录→删掉过时打卡任务；前一天有 Anki 记录→更新描述写入统计并标记完成
- **创建全天打卡任务必须用完整 payload** — 不要用 `TickTickClient.create_task()` 这个瘸包装器；它不带 `columnId/timeZone/dueDate`，Dida365 回读会出现 `startDate=前一天15:00+0000`、`timeZone=Asia/Shanghai`、列为空等脏状态，界面看起来像“昨天待办还留着”，而脚本又可能把它换算成今天导致不新建。打卡任务创建必须走 `client._make_request('POST','/task', payload)`，显式写入 `projectId + columnId + content + isAllDay + startDate + dueDate + timeZone='Asia/Tokyo'`。
- **Anki 时区问题** — `getNumCardsReviewedByDay` 返回的日期 key 可能在 UTC 或客户端本地时区，不能简单用 JST yesterday 匹配。脚本已改为回溯7天找最近有复习的日期
- **系统 Python 需要 python-dotenv** — 已通过 `pip install --break-system-packages python-dotenv` 安装。脚本首行加 `sys.path.insert(0, "<HOME>/ticktick-mcp")`
- **streak 计算从最近学习日期开始** — 不是从固定的"昨天"，而是从 `last_study_date` 往前连续数
- **更新任务时 title 是必填字段** — POST /task 部分更新时省略 title 会返回 500 "task title is empty"
- **过期打卡任务处理规则**：JA 有 Anki 记录→只标完成（不写content），无记录→删除；EN 有 BB signin→标完成，无 signin→删除。今日任务一律保留
- **Dida365 dueDate 时区规则** — dueDate 带 `+0000` 后缀但 `timeZone` 字段标注了实际时区。当 `timeZone=Asia/Tokyo` 时，dueDate 里的时间**就是 JST**，不是 UTC。例如 `dueDate=2026-05-10T12:00:00.000+0000` + `timeZone=Asia/Tokyo` = JST 12:00（中午），而不是 UTC 12:00 = JST 21:00。**只有 `timeZone=UTC` 或无 timeZone 时才需要 +9h 转换**。isAllDay=true 的全天任务例外：`15:00+0000` 代表整天（不管 timeZone）。
  ❌ 错误：`dueDate` 是 UTC → 无脑 +9h → 棒球赛显示 21:00
  ✅ 正确：检查 `timeZone` 字段 → `Asia/Tokyo` → 时间就是 JST → 12:00 就是中午
- **打卡待办标题不带日期后缀** — aBER 手动改过标题，去掉了日期后缀（如"日语单词打卡"而非"日语单词打卡 2026-04-17"），cron 创建时应遵循此格式
- **创建待办必须指定 projectId** — Dida365 Open API 没有收集箱（Inbox）查询接口，在收集箱创建的任务 API 完全无法看到或操作。所有待办必须指定项目
- **检查脚本必须匹配所有活跃打卡任务，不限日期** — 如果只匹配today/yesterday，过期未打的旧任务会被跳过，导致提醒漏掉。逻辑应为：活跃列表里任何带startDate的打卡任务=未打，无则=已打
- **检查脚本不能只读不写** — 发现 Anki 已打卡后，必须找到当天日语待办并调 TickTick MCP `complete_task` 标记完成，否则待办永远停留在未完成状态（这是之前的 bug：脚本只读了 Anki 数据输出状态，从来没回写完成到 Dida365）
- **不背单词 API 判定必须保守** — `check_bb_signin(date)` 只能在响应结构完整、`data_body.list` 是 list、且明确找到目标日期记录时返回 `True/False`。如果登录态失效、响应为空壳、缺 `data_body/list`、目标日期缺失、JSON/HTTP 异常，一律返回 `None` / `api_error`。不要把“没找到日期”当成“未打卡”，那是登录态/接口质量未知。
- **EN 任务不能用 Dida365 状态兜底判定打卡** — Dida365 里的英语待办只是提醒状态，不是不背单词事实来源。BB API 返回 `None` 时，状态应为 `na/api_error`，不能自动完成，也不能据此说 pending/done。
- **EN 过期任务遇到 BB API unknown 必须保留** — 只有 `True` 才标完成，只有明确 `False` 才删除。`None` 时保留任务并输出类似 `EN:api_unknown_kept(date)`，让登录态问题暴露，不要 fallback 完成昨天任务，也不要删除更早任务。
- **过期打卡待办删除必须限域** — aBER 接受删除过期打卡待办，但怕误删。删除范围必须写死为 `🗣️Language` 项目内，标题含日语/英语且含单词打卡/不背单词/Anki，且日期早于今天。不要用 Wont Do（在 Dida365 中接近隐藏/删除）。批量删除前先 dry-run 输出 task id/title/date，再执行真实删除。
- **Anki 卡片数不在检测完成时写入 Dida365** — 因为用户会继续刷卡数会变。只在第二天早上通过 `dida365_write_morning_stats.py` 写入最终统计。check_daka.py 只做 complete_task，不做 update_task content
- **已完成任务的 content 可以更新** — 测试验证 Dida365 API 允许对 status=2 的任务做 update_task（只改 content 不改 status），这是晨报脚本更新打卡统计的基础
- **API 不返回已完成任务（status=2）** — `/project/{id}/data` 只返回活跃任务（status=0）。不要用 status==2 判断。导出已完成任务必须先在 app 里恢复成未完成。尝试过的端点都无效：`/project/{id}/completed`、`/task/completed`、`?status=2`、`?includeCompleted=true`
- **⚠️ POST /task 更新现有任务会创建副本！** — 这是最坑的 API 行为：当 payload 包含 `id` 字段试图更新任务时，Dida365 可能创建一个新任务（新 ID）而不是更新原任务。尤其是当 payload 结构和原任务有差异（如 startDate=None、缺少字段等）时必现。`PATCH` 和 `PUT` 方法均不支持（返回 500）。**唯一可靠的更新方式**：如果需要修改 startDate 等不可清除字段，必须先 `DELETE` 旧任务再 `POST` 创建新任务。操作步骤：(1) 获取旧任务完整属性（title/content/parentId/dueDate/priority/timeZone/isAllDay/tags/status）；(2) DELETE 旧任务；(3) 用旧属性 + 修改后的字段 POST 创建新任务。注意 parentId 会保留（值不变但挂在正确父级下），但不会出现子任务级联问题（子任务的 parentId 是旧任务 ID，删除旧任务后子任务变成孤儿——需要同步更新子任务的 parentId 指向新任务 ID）。
- **⚠️ startDate 无法清除** — Dida365 API 不支持将 startDate 设为 None（忽略）或空字符串（自动设为 dueDate）。如果需要"只有截止日没有开始日"的效果，只能设置 `startDate = dueDate`（显示为单日任务而非时间段）。在 app 里手动编辑是唯一能完全去掉 startDate 的方式。
- **POST 更新创建副本的排查方法** — 如果怀疑创建了重复任务：(1) 用 `get_project_with_data` 回读；(2) 按 title 分组统计出现次数；(3) 同名任务出现 2 次 = 一定是副本问题；(4) 对比 startDate 和 dueDate 差异判断哪个是原始任务、哪个是副本（副本的 startDate 通常等于 dueDate 或被 API 自动填充）。删除副本时用 `DELETE /project/{projectId}/task/{副本ID}`。
- **脚本只保留一份** — `$HERMES_HOME/scripts/` 下只保留权威版本，其他路径的旧副本已删除
- **⚠️ TickTickClient.update_task() 也会创建副本** — MCP 包装器的 `update_task(project_id, task_id, title, content)` 底层调的也是 POST /task，同样有创建副本的风险。如果 content 和原任务差异大，或者原任务有 startDate/isAllDay 等字段而 payload 没带，API 可能把它当新任务处理。**安全做法**：需要修改 startDate 等关键字段时，不用 update_task，改为手动 DELETE + POST 全量重建。
- **⚠️ Cron 脚本路径必须只用文件名** — cron 配置中只写 `dida365_write_morning_stats.py`，绝不可用绝对路径如 `<HERMES_SCRIPTS>/...`。已发生生产事故：cron 路径写成 `<HERMES_SCRIPTS>/dida365_write_morning_stats.py`，但该目录为空，脚本实际在 `$HERMES_HOME/scripts/`（即 `<HERMES_HOME>/scripts/`）。Hermes cron 会自动在 `$HERMES_HOME/scripts/` 下查找文件名。已通过 symlink `<HERMES_SCRIPTS>/*.py → $HERMES_HOME/scripts/*.py` 作为兜底，但 cron 配置应只用文件名。
- **⚠️ Cron provider 必须与 Hermes 当前配置一致** — news cron 和 song cron 的 provider 误配置为 `openrouter`，但 Hermes 主 provider 已换为 `custom`，导致 "No LLM provider configured" 运行时错误。创建/更新 cron 时，必须检查 provider 与 `$HERMES_HOME/config.yaml` 中当前配置一致，不能硬编码旧 provider。
- **Cron skill 名必须使用实际存在的 skill** — 误配置 `native-mcp` 和 `web`（不存在）导致 skill 加载被跳过，prompt 缺失关键指引。晨报正确：`daily-morning-report`，创建待办正确：`dida365-daily-task`。
- **批量更新必须防重复** — Dida365 API 在 POST /task 试图设置 `startDate=None` 或 `startDate=""` 时不会更新原任务，而是**创建新任务**。任何涉及清除字段的批量更新操作后，必须按标题去重检查，删除 `startDate == dueDate` 的新副本，保留原始任务。详见上方「startDate 不可清除」章节。
- **读取 .env token 用宽松匹配** — `line.startswith("TICKTICK_ACCESS_TOKEN=*** 在 execute_code 中会因引号嵌套产生 SyntaxError。安全写法用 `"TICKTICK_ACCESS_TOKEN" in line` 再 split：
  ```python
  with open("<HOME>/ticktick-mcp/.env") as f:
      for line in f:
          if "TICKTICK_ACCESS_TOKEN" in line:
              os.environ["TICKTICK_ACCESS_TOKEN"] = line.split("=", 1)[1].strip()
              break
  ``` — SNS 监控的 sent_ids.json 如果包含嵌套子字典（如 `"sent": {...}`），脚本只读顶层 keys 做去重，导致子字典内的记录全部被误判为"新帖"重复发送。所有已发送的帖子 ID 必须作为顶层 key 存放（id → metadata 格式），不能嵌套。
- **过期打卡任务删除必须保守**：aBER 担心误删。清理过期打卡待办时，只能处理 `🗣️Language` 项目中标题明确属于日语/英语打卡的任务（如含 `日语`/`英语` 且含 `单词打卡`/`不背单词`/`Anki`）。必须先 dry-run 输出将删除的 `task_id/title/date`，确认范围后才删除；不碰今天任务、不碰其他项目、不碰标题不明确的任务。
- **禁用 Won't Do 处理打卡任务**：aBER 确认过期打卡待办仍用删除，不用 Won't Do。Won't Do 在 Dida365 中接近隐藏/消失，容易制造不可追踪状态。
- **⚠️ check_daka.py 必须挂 cron 才能自动完成当天任务** — create_daily.py 只处理昨天的 stale 任务（完成或删除），不碰今天的。check_daka.py 是当天实时自动完成的唯一机制：检测到 Anki 今日复习 > 0 → 标完成当天 JA 待办；检测到 BB signin → 标完成当天 EN 待办。2026-06-06 之前从未挂 cron，导致用户刷完 Anki 后待办一直显示过期直到第二天。cron schedule: `30 1,4,7,10,13 * * *`（UTC）= 东京 10:30/13:30/16:30/19:30/22:30，5 次/天覆盖主要学习时段。job_id: `a3ee8ee8c7a0`。
- **⚠️ 打卡 cron 的 LLM prompt 必须只解析 `RESULT:`，禁止自由解释** — `dida365_check_daka.py` 的输出是唯一事实源。Prompt 必须明确：只有 `en=done` 或 `en_auto_completed` 才能说英语/英文已完成；`en=pending` 必须说英语未完成或静默；`en=na` 只能说不背单词 API 无法判断。只有 `anki=error:` 原文包含错误时，才能说 Anki 同步失败/502/Bad Gateway。禁止根据 Dida365 活跃任务、旧消息、或“任务不存在”推断学习事实；禁止说“日语无任务”，`ja=done/pending/na` 才是三态真相。2026-06-07 出现过 `ja=done|en=pending|anki=874` 被 LLM 胡说成“英文已完成；日语无任务；Anki 502”，根因是 prompt 太松。
- **推荐的 check_daka cron prompt 形状**：`严格规则：只解析最后一行 RESULT；禁止根据滴答清单任务状态、旧消息、常识或猜测补充结论。字段含义：ja=done/pending/na，en=done/pending/na。输出规则：ja_auto_completed 且无 en_auto_completed → “日语打卡已自动完成；英语仍未完成。”；en_auto_completed → “英语打卡已自动完成。”；ja=done|en=pending 且无 auto_completed → 静默；en=na → “不背单词 API 无法判断，英语状态先不动。”；ja=na → “Anki 无法判断，日语状态先不动。”`。
- **create_daily 未运行时晨报仍可跑** — 如果 06:00 的创建脚本因任何原因未执行，Language 项目会为空（0 活跃任务），当天不会自动创建打卡待办。晨报脚本应检测此情况并输出警告