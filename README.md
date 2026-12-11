## Agents

我的 agent 配置.

### SKILL

| 技能 | 作用 |
|---|---|
| `skills/astack` | 一个主会话拆任务, 多个 dev 并行改, reviewer 审查后合并 |
| `skills/astack-cindy` | 同一套流程, 在 Cindy 里运行 |

#### astack

主会话当 lead. lead 拆目标, 派任务, 合并结果. lead 不写功能代码.

| 路径 | 内容 |
|---|---|
| `skills/astack/SKILL.md` | lead 的完整流程 |
| `skills/astack/models.md` | 每个角色的模型, 和备用顺序 |
| `skills/astack/seed/AGENTS.md` | 项目规则模板: 门禁, 规则, 自进化 |
| `skills/astack/seed/REVIEW.md` | 审查标准模板 |
| `subagents/dev.md` | 实现一条任务 |
| `subagents/reviewer.md` | 只读审查 |
| `subagents/writer.md` | 只读写用户可见文案 |

子代理文件不含规则. dev 和 reviewer 读项目根的 `AGENTS.md` 和 `REVIEW.md`.

##### 用法

在项目里运行 `/astack <PRD 路径, 或一句话任务>`.

项目缺 `AGENTS.md` 或 `REVIEW.md` 时, `/astack` 按 `seed/` 的模板补. 已有的文件不覆盖.

一次运行对应一个目标. 做到交付就结束. 进度记在项目的 `TASKS.md`. 中断后再运行一次, 会接着做.

##### 分工

- lead 是主会话本身. lead 拆任务, 派发, 合并, 记录 `TASKS.md`.
- dev 最多 5 个. 槽位是目录: `.worktrees/dev/1` 到 `.worktrees/dev/5`. 槽位第一次用到时建, 之后跨任务复用. 派发时, lead 在空闲槽位建一个分支. 分支名是 `<类型>/<编号>-<短名>`, 例如 `fix/T4-crash-on-empty`. 类型只用 `feat`, `fix`, `refactor`, `docs`, `chore` 五个值. 分支名不含槽位号. 合并或放弃后, 分支收走, 槽位回到空闲.
- reviewer 只读. reviewer 按 `REVIEW.md` 给出 PASS 或 FAIL. writer 只读, 按 key 写文案. 机械检查写在 `AGENTS.md` 的「门禁」里, 由一条 `verify` 命令跑. 逻辑问题由 reviewer 判断.

#### astack-cindy

在 Cindy 里运行 astack. 它先加载 `astack`, 再只写 Cindy 的差异.

##### 用法

在项目里运行 `/astack-cindy <PRD 路径, 或一句话任务>`.

##### 和 astack 的差别

| 项 | astack | astack-cindy |
|---|---|---|
| 团队 | 主会话调用子代理 | `start_team` 建团队 |
| worktree | lead 建, 放在 `.worktrees/` | Cindy 建, 放在 `.cindy-worktrees/` |
| 模型 | 读 `models.md` | 读 `models.md`, 用 `set_worker_runtime` 换备用 |
| 角色说明 | `subagents/` 里的文件 | 写进每个 Worker 的首条任务 |
| 收尾 | 逐个 `git worktree remove` | `end_team` |

### References

- [A Multi-Agent Parallel Coding Workflow in Cindy](https://zacharyzhang.com/blog/multi-agent-workflow)
- [poteto's pstack](https://github.com/cursor/plugins/tree/main/pstack)
