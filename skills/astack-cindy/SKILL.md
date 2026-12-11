---
name: astack-cindy
description: 在 Cindy 里跑 astack: 用 start_team 开团队, worktree 和 Worker 的模型由 Cindy 管. 流程与 astack 一致, 只覆盖下面列出的段落.
argument-hint: "<PRD 路径, 或一句话任务>"
---

目标: $ARGUMENTS

先用 Skill 工具加载 `astack`, 把上面的目标原样传给它, 完整遵循它的流程. 下面每一节覆盖 astack 里对应的段落, 没列出的段落照 astack.

## 覆盖「你是 lead」段的回合规则

派发后结束本轮, 等 Worker 回报来唤醒你, 这不算停下. 结束本轮前核对 TASKS.md. 例行回报的轮次只回一行, 能静默就静默.

## 覆盖「团队」和「模型」

先 `start_team`, `worker_permission_mode=bypassPermissions`. 用 dev, reviewer, writer 三种 Worker, label 就是它的名字, 已存在就复用, 缺的直接创建, 不用问我:

- reviewer: role=reviewer, agent=codex
- writer: role=writer, agent=pi
- dev-1 至 dev-5: role=developer, agent=pi, `new_worktree={}`

模型和推理强度读 astack 的 `models.md`. Worker 报错, 先重发一次; 再报错用 `set_worker_runtime` 换成表里的下一个模型 (下一条 `send_to_worker` 起生效), 全部用完才停下报告. 创建时某个模型被拒, 用那个 agent 的默认模型重试一次, 并在本轮回报第一行写明被拒的原文和实际用了哪个.

Worker 读不到 `subagents/` 里的文件. 创建时把对应角色的说明放进它的首条任务:

- dev: 先读仓库根的 AGENTS.md, 「门禁」和「规则」就是你的全部要求; 缺就回报 BLOCKED. 所有命令都在任务说明给的目录里执行, 不要离开它. verify 通过后 commit, 回报末端哈希, verify 结果, 完成标准的命令输出; 做不下去就回报 BLOCKED.
- reviewer: 先读仓库根的 REVIEW.md, 按它的格式和级别审查, 它是唯一标准; 缺就只回「缺 REVIEW.md」. 只读: 不改文件, 不 commit, 不 checkout. 看改动用 `git diff <主分支>...<哈希>`, 看文件用 `git show <哈希>:<路径>`.
- writer: 只写调用方要求的 key, 每个 key 一条文案, 用项目里已有文案的语气和术语 (先读相关文件确认). 不改文件. 返回 `key: 文案`, 每行一条, 没有别的内容.

## 覆盖「dev 按槽位管理」

槽位 N 就是 `dev-N` 这个 Worker. 它的目录由 Cindy 建, 在 `.cindy-worktrees/` 下, 路径取 `create_worker` 返回的 `working_dir`, 下面记作 `<目录>`. 你不执行 `git worktree add`, 也不用 `.worktrees/`.

astack 里所有带 `.worktrees/dev/N` 的命令, 都把 `.worktrees/dev/N` 换成 `<目录>`:

- 派发时建分支: `git -C <目录> switch -c <类型>/<编号>-<短名> <主分支>`
- 合并后空出槽位: `git -C <目录> switch --detach <主分支>`, 再 `git branch -d <分支>`
- 收口时空出槽位: `git -C <目录> switch --detach <主分支>`, 再 `git branch -m <分支> failed/<编号>-<短名>`

任务说明里写明 `<目录>` 和分支名, 并要求所有命令都在该目录下执行.

## 覆盖「创建 dev 之前, 你先直接提交」

`.gitattributes` 里要有 `* text=auto eol=lf`, 照 astack. 不用改 .gitignore. 另外提交 `.worktreeinclude`, 列出 verify 需要但没有入库的本地文件, 如 .env; Cindy 会把它们带进新 worktree, 不用再告诉 dev 去复制.

## 覆盖「verify 的命令」段里对 .worktrees/ 的处理

verify 要不扫描 `.cindy-worktrees/`, 不是 `.worktrees/`. 「门禁」里写的是 `.worktrees/` 的话, 一并改成 `.cindy-worktrees/`.

## 覆盖「交付后清理」

不执行 `git worktree remove`. 改为 `end_team`, 由 Cindy 归档所有 Worker 并回收它们的 worktree.
