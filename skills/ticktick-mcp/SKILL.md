---
name: ticktick-mcp
description: "滴答清单/Dida365 官方 MCP：aBER 的默认任务管理系统。任何待办、进度标记、完成/修改进度都必须自觉走滴答清单（mcp__dida365__*）。覆盖创建/更新/完成/搜索/看板/打卡/专注；禁止只聊天口头记下；禁止回退 jacepark12/ticktick-mcp 或裸 Open API 写端点。"
version: 2.1.4
---

# 滴答清单官方 MCP（Dida365 / TickTick）

## 何时使用（默认强制）
**滴答清单是 aBER 的默认任务系统，不是可选附件。**

只要用户表达下面任一意图，必须主动调用官方 MCP 改滴答清单，不要只在聊天里口头确认：
- 想做某事 / 准备做某事 / 以后要办 / 别忘了 / 提醒我
- 标记进度、更新进度、做到哪一步了
- 完成了 / 交完了 / 办好了 / 取消了 / 推迟了
- 拆任务、改标题、改日期、改优先级、挪项目
- 看今天/明天/某清单有什么、搜索既有任务

即使用户没说“加到滴答清单/滴答/TickTick”，只要语义是任务管理，默认走滴答。
不要用会话内 todo 工具或纯聊天备忘替代滴答，除非用户明确说“不要写进滴答”。

例外（不写滴答）：
- 纯知识问答、代码改动、文件整理、一次性即时操作且当场做完且用户没要跟踪
- 用户明确说只聊不记 / 不要建任务

## 当前配置（aBER 环境）
- MCP server 名：`dida365`
- URL：`https://mcp.dida365.com`
- Token 环境变量：`MCP_DIDA365_API_KEY`（存 `<HERMES_HOME>/.env`）
- Hermes 配置：`<HERMES_CONFIG>` → `mcp_servers.dida365`
- 连接验证：`HERMES_HOME=<HERMES_HOME> <HERMES_INSTALL>/bin/hermes mcp test dida365`
- 工具命名：`mcp__dida365__<tool>`（例如 `mcp__dida365__create_task`）

```yaml
mcp_servers:
  dida365:
    url: https://mcp.dida365.com
    headers:
      Authorization: Bearer ${MCP_DIDA365_API_KEY}
    timeout: 60
    connect_timeout: 30
```

旧的 `jacepark12/ticktick-mcp` stdio 方案已废弃，不要再装、不要再走 `uv run -m ticktick_mcp.cli`。

## 硬规则
0. **任务管理默认落滴答**：创建、改进度、标完成、推迟、取消、拆阶段，都在滴答完成。先搜后写，避免重复。操作后用一句短结果回用户（项目 + 标题 + 动作），不要只说“好的记住了”。
1. **写操作优先官方 MCP 工具**（`mcp__dida365__*`）。会话没加载到这些工具时，用 HTTP JSON-RPC 直连 `https://mcp.dida365.com`（读 `<HERMES_HOME>/.env` 的 `MCP_DIDA365_API_KEY`）。不要 `POST https://api.dida365.com/open/v1/task`。
2. **创建任务必须带 `projectId`**。不要丢进 inbox。
3. **时区默认 `Asia/Tokyo`**。
4. **全天任务**：`isAllDay=true`，`startDate`/`dueDate` 用当天 `00:00:00+0900` 风格，或 ISO 且显式 `timeZone=Asia/Tokyo`。
5. **完成判定**：未完成列表里还在 = 未完成；已完成用 `list_completed_tasks_by_date`。不要迷信 undone 接口能看到 `status==2`。
6. **不要在 skill / 交付物 / 聊天里回显完整 token**。
7. 会话里如果还没加载到 `mcp__dida365__*` 工具，可临时 HTTP 直连；长期修复让用户 `/reload-mcp` 或 `/reset`。
8. **项目路由默认（aBER 在日本生活）**：
   - **金融/订阅默认落点 = `💳金融`**：信用卡、银行卡、还款、口座登録、订阅取消/续费、GPT/软件订阅、保险/金融账单等，不要塞进 `🇯🇵JP Stay`。
   - **生活杂事默认落点 = `🇯🇵JP Stay`**：日常规划、吃饭见面、缴费、手机、住址手续、出行、购物、非金融类生活杂事。
   - 只有属性明确时才分流：
     - 学习/出愿/考试/研究计划/港硕申请 → `🎓Master`（原名 🎓JP Master；学习任务规划放 `勉強` 列）
     - 语言打卡（Anki/不背单词等） → `🗣️Language`
     - 工程/脚本/Hermes/代码 → `📟Dev`
     - 工作 → `💼Work`
     - 棒球 → `⚾Baseball`
     - 语校事务 → `🏫语校`
   - 模糊生活事项不要硬塞 Master；金融/订阅不要硬塞 JP Stay。
   - 现有项目装不下、主题会长期反复出现时，可 `create_project` 单独开 list，不必硬塞；开完把 projectId 记下来再用。
9. **进度更新优先改既有任务**：能 `search_task` / 项目 undone 找到就 `complete_task` 或 `update_task`；找不到再新建。复杂事项用父任务 + 阶段子任务，不要只改聊天记录。
10. **刚建完就被纠正日期/时段**：用户说“不对是下周三 / 不是早上是晚上”时，**必须 `update_task` 同一 `task_id`**，禁止再 `create_task` 造副本。回用户只报最终日期+时段。
11. **相对日期先算再写**：中文“今天/明天/这周三/下周三/这周末”按 `Asia/Tokyo` 当前日历换算成具体 `YYYY-MM-DD` 再写入 `startDate`/`dueDate`。用户若在下一句改口，以最新说法为准立刻改任务。
12. **只有“早上/中午/晚上”没有钟点**：保持 `isAllDay=true`，把时段写进 `content`（如“下周三晚上”），**不要臆造 18:00 之类钟点**，除非用户给了具体时间。
13. **出愿/报名父任务年份纠错**：用户说“年份还是去年的 / 怎么还是 2025/2026”时，不要只改标题。先 `search_task` 找父任务，再 `get_task_by_id` 拉 `childIds`，**父任务标题/内容/日期 + 全部阶段子任务日期一起改**。入学年度与出愿年度别混：例如 2027 入学常见出愿窗口在 **2026 年**。
14. **“材料都寄出去了，把待办打勾”**：只完成**已发生阶段**（材料准备、邮寄包、已寄出/已到达）。保留后续阶段：举件/受理确认、受験票、考试准备。checklist 正文里已完成项改 `- [x]`；真正关闭任务用 `complete_task` / `complete_tasks_in_project`（单次最多 20）。
15. **语音/口语纠错后再搜**：aBER 常把「東理」说成「冬里/东里」。搜任务时并行试 `东理`/`東理`/`举件`/`出願`，不要因为首词听写错就新建重复任务。

## aBER 常用项目 ID
先 `mcp__dida365__list_projects` 核对，历史已知：

| 项目 | projectId |
|---|---|
| 🎓Master（原 🎓JP Master） | `6843bed587f951ab547dd260` |
| 🇯🇵JP Stay | `686a3519e51ed10f43beb714` |
| 🗣️Language | `689760afe4b00140d089a89e` |
| 📟Dev | `68e5c54388dbd13345faec28` |
| 💼Work | `68e69ad1021a11231b7949b1` |
| ⚾Baseball | `68f637f2a8c5913a6d84540f` |

**默认新建任务放 `🇯🇵JP Stay`**（日本生活规划主清单）。  
仅学习/出愿/港硕类放 **🎓Master**；学习任务规划放 Master 的 **`勉強` section/column**，不要丢项目默认区。  
改项目名时**保留 emoji 前缀**（如 `🎓Master`），不要写成纯 `Master`；被纠正后立刻 `update_project` 补回 icon。

## 工具速查（官方 47 个）

### 项目
- `list_projects`
- `get_project_by_id`
- `get_project_with_undone_tasks`
- `create_project` / `update_project`
- `list_columns` / `create_column` / `update_column`
- `list_project_groups` / `create_project_group` / `update_project_group` / `delete_project_group`

### 任务
- `create_task`：参数 `task`（OpenTask 对象）
- `update_task`：参数 `task_id` + `task`
- `batch_add_tasks` / `batch_update_tasks`
- `get_task_by_id` / `get_task_in_project` / `fetch`
- `complete_task` / `complete_tasks_in_project` / `delete_task`
- `move_task`
- `search_task` / `search`
- `filter_tasks`
- `list_undone_tasks_by_date`（最多 14 天）
- `list_undone_tasks_by_time_query`：`today` / `last24hour` / `last7day` / `tomorrow` / `next24hour` / `next7day`
- `list_completed_tasks_by_date`
- `get_comment` / `add_comment` / `delete_comment`
- `list_tags` / `create_tag`

### 习惯 / 专注 / 倒计时
- habits：`list_habits` `get_habit` `create_habit` `update_habit` `upsert_habit_checkins` `get_habit_checkins`
- focus：`create_focus` `get_focus` `get_focuses_by_time` `delete_focus`
- `list_countdowns`
- `get_user_preference`

## 常用调用模板

### 1) 创建普通任务
```json
// mcp__dida365__create_task
{
  "task": {
    "projectId": "6843bed587f951ab547dd260",
    "title": "東理 出願準備",
    "content": "按阶段推进",
    "priority": 3,
    "timeZone": "Asia/Tokyo",
    "isAllDay": true,
    "startDate": "2026-07-11T00:00:00.000+0900",
    "dueDate": "2026-07-11T00:00:00.000+0900",
    "kind": "TEXT"
  }
}
```

### 2) 创建带 checklist 的父任务
```json
{
  "task": {
    "projectId": "6843bed587f951ab547dd260",
    "title": "出愿材料总包",
    "kind": "CHECKLIST",
    "desc": "创域 情報計算科学",
    "items": [
      {"title": "入学願書", "status": 0},
      {"title": "履歴書", "status": 0},
      {"title": "志望理由書", "status": 0}
    ],
    "timeZone": "Asia/Tokyo",
    "isAllDay": true,
    "priority": 5
  }
}
```

### 3) 子任务 / 阶段任务
先创建父任务拿 `id`，再 `create_task` 或 `batch_add_tasks` 带：
```json
{
  "projectId": "...",
  "parentId": "<parent_task_id>",
  "title": "阶段1：一票否决项",
  "columnId": "<optional_column_id>"
}
```

### 4) 完成任务
```json
// mcp__dida365__complete_task
{"project_id": "...", "task_id": "..."}
```

### 5) 今天未完成
```json
// mcp__dida365__list_undone_tasks_by_time_query
{"query_command": "today"}
```

### 6) 搜索
```json
// mcp__dida365__search_task
{"query": "東理"}
```

### 7) 看板列
```json
// mcp__dida365__list_columns
{"project_id": "6843bed587f951ab547dd260"}
```
创建/移动到某列时写 `columnId`。

## OpenTask 关键字段
- `title`：标题
- `content`：正文（TEXT/NOTE）
- `desc`：CHECKLIST 描述
- `projectId`：必填习惯
- `parentId`：子任务；拆掉父级时 `update_task` 可设 `parentId=""`
- `columnId`：看板列
- `priority`：0 none / 1 low / 3 medium / 5 high
- `status`：0 active / 2 completed / -1 abandoned
- `kind`：`TEXT` | `NOTE` | `CHECKLIST`
- `items`：checklist 子项
- `tags`：标签数组
- `startDate` / `dueDate` / `timeZone` / `isAllDay`
- `reminders`：如 `TRIGGER:-PT60M`
- `repeatFlag`：RRULE/ERULE。官方 MCP 已暴露该字段；是否在 App 完全生效以实测为准。旧 Open API 时代常被忽略，不要假设一定能循环。
- 清空日期：`update_task` 文档说明可把 `startDate`/`dueDate` 设为 `1970-01-01T00:00:00.000+0000`

## 应急：会话未加载 MCP 工具时
仅脚本/运维使用 HTTP JSON-RPC：

```python
import json, urllib.request, os, re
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
        'jsonrpc': '2.0',
        'id': 1,
        'method': 'tools/call',
        'params': {'name': tool, 'arguments': arguments or {}},
    }
    req = urllib.request.Request(
        'https://mcp.dida365.com',
        data=json.dumps(payload).encode(),
        headers=headers,
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())
```

注意：直连时某些调用可能要求 `Accept` 包含 JSON/SSE；`hermes mcp test` 已验证官方 endpoint 可用。

## 迁移对照（旧 → 新）
| 旧 jacepark12 / TickTickClient | 新官方 MCP |
|---|---|
| `get_projects` | `list_projects` |
| `get_project_tasks` / project data | `get_project_with_undone_tasks` / `filter_tasks` |
| `create_task(...)` | `create_task`（`task` 对象） |
| `update_task(...)` | `update_task` |
| `complete_task` | `complete_task` |
| `delete_task` | `delete_task` |
| OAuth access_token + refresh 坑 | `MCP_DIDA365_API_KEY`（`dp_...`）Bearer |
| stdio `uv run -m ticktick_mcp.cli run` | HTTP `https://mcp.dida365.com` |

## 设置 / 换 token
1. 用户提供新的 `dp_...` token
2. 写入 `<HERMES_HOME>/.env`：`MCP_DIDA365_API_KEY=...`
3. 确认 config 有 `mcp_servers.dida365`
4. `HERMES_HOME=<HERMES_HOME> <HERMES_INSTALL>/bin/hermes mcp test dida365`
5. 网关会话执行 `/reload-mcp` 或 `/reset`

## 参考
- `references/date-and-completed.md`：相对日期换算、时段写法、已完成任务查询、全天回读形态。

## Pitfalls
- 旧 skill 的 OAuth / refresh_token 逻辑对官方 MCP 无效。
- 不要把 token 写进 skill 正文或 git。
- `list_undone_tasks_by_date` 跨度最多 14 天。
- `get_focuses_by_time` 跨度最多 1 个月。
- 批量完成：`complete_tasks_in_project` 单次最多 20 个。
- 看板任务没带 `columnId` 时，会掉进默认列，看起来像“建了但找不到”。
- 用户说“提醒我”默认是建 Dida 待办，不是只在聊天里口头提醒。
- aBER 要求：任何想做的任务、标记/修改进度，都默认在滴答清单完成；禁止只口头记下。
- 相关每日循环逻辑见 `dida365-daily-task`；那个 skill 也应优先官方 MCP，不再依赖 TickTickClient。
- **已完成任务可见**：`list_completed_tasks_by_date` 可用，需 `search.startDate` + `search.endDate`（可选 `projectIds`）。字段含 `status=2`、`completedTime`。`get_project_with_undone_tasks` / today undone **看不到**已完成项。
- **全天任务回读形态**：东京全天任务常回读为 `startDate/dueDate=前一天T15:00:00+0000` + `timeZone=Asia/Tokyo` + `isAllDay=true`，这是正常存储，不是写错成“昨天”。
- **社交/吃饭类任务**：默认 `🇯🇵JP Stay`；用户连续纠正日期/时段时只更新原任务，不要连环新建。
- **“今天早上要去做 X”口语陷阱**：有时用户下一句会改成“下周三晚上”。首写可按字面建，但必须准备好同一 task 立刻改日期；**改口就 update，别 duplicate**。
- **出愿父任务别只改标题年份**：用户抱怨“还是去年年份”时，子任务 dueDate 往往仍停在旧年度；必须整树校正，并在 content 写清当前状态（已寄出/已到达/待举件）。
- **批量完成出愿阶段时别误关考试准备**：材料寄出 ≠ 全流程结束。`complete_tasks_in_project` 只传明确完成的阶段 id；父任务是否 complete 取决于是否还有后续动作。
- **不要自动跑「每日学习清单」cron**：aBER 已移除 `每晚创建明日学习任务规划`（job `2023c18fc59b`）。学习计划改由对话里按需制定并写入滴答，不要重建该 cron，除非用户明确要求恢复自动规划。
- **冗余规划任务要清**：用户说某条“不用留着了”（如过时的港硕项目锁定清单），先 `search_task` 确认再 `delete_task`，不要只改标题留空壳。
- **凌晨“明天”日期规则**：aBER 在 JST 凌晨 04:00 前说“明天”，通常指这次睡醒后的当天，而不是日历意义上的下一天。例如 7/13 00:30 说“明天买东西”应建到 7/13 全天，不是 7/14。04:00 后再按普通“第二天”处理。写入前必须用 `date` 查 JST 当前时间。
- **语音识别不确定词不要塞备注**：如果用户语音里有疑似误识别词（如“抽脂酒精/十斤”可能是“消毒酒精/纸巾”），任务标题用最可能的干净版本；不要把“原话/疑似识别”写进任务 content。需要确认就在聊天里问，或回一句“我按 X 记了，不对再改”。
- **课程表/PDF OCR 建任务必须先预览**：从 PDF、截图、课程表抽取任务时，如果 OCR 有明显乱码、日文错字或表格错位，禁止直接批量创建滴答任务。先输出预览表让 aBER 确认；确认后再 `batch_add_tasks`。如果已经误建，用户说“识别不对/清理掉”，必须删除本轮新建的全部任务，不要只删一部分。
- **打卡事实源不是滴答勾选**：用户问“能不能查英语/日语打卡记录”时，不能只看 Dida365 待办是否完成。英语事实源是不背单词逆向 API 的 `signin` 记录；日语事实源是 Anki 统计。Dida365 打卡任务只是提醒/展示层，用户通常不会手动 check。相关 cron 与脚本规则见 `dida365-daily-task`。
- **项目改名保留 emoji**：`🎓JP Master` → `🎓Master` 时 projectId 不变；若写成纯 `Master` 被纠正，立刻 `update_project` 补回 `🎓`。
