# Agents

我常用的 Agent 技能和配置。

- [工作方式](#工作方式)
- [多智能体协作](#多智能体协作)
- [开发](#开发)
- [浏览器](#浏览器)
- [表达](#表达)
- [个人管理](#个人管理)

## 工作方式

### [pstack](skills/pstack/)

- `/reframe <问题描述>`：用专业术语重新描述问题。
- `/sharpen <任务>`：不扩大范围，补充执行方法和验收标准。
- `/poteto-mode <任务>`：拆解任务，逐步实现并验证结果。

## 多智能体协作

在 Git 项目中任选一个入口。默认流程包含提交和推送。

### [astack](skills/astack/SKILL.md)

`/astack <PRD 路径或一句话任务>`：主会话拆分任务，子代理并行开发、撰写文案和审查代码。中断后用同一目标继续。

[工作流](skills/astack/SKILL.md) · [模型配置](skills/astack/models.md) · [角色分工](subagents/)

### [astack-cindy](skills/astack-cindy/SKILL.md)

`/astack-cindy <PRD 路径或一句话任务>`：在 Cindy 中运行 astack，由 Cindy 管理团队和独立工作目录。[Cindy 版配置](skills/astack-cindy/SKILL.md)

## 开发

### [software-development-workflows](skills/software-development-workflows/SKILL.md)

给出开发目标，指定要做计划、排查故障、先写测试或审查改动。

### [ai-slop-taste](skills/ai-slop-taste/SKILL.md)

提供页面或代码，找出多余的设计、重复提示和不一致的状态。[参考仓库](https://github.com/zerob13/skills)

### [reverse-engineer-anything](skills/reverse-engineer-anything/SKILL.md)

提供软件发行包，用 [REA](https://github.com/morluto/rea) 分析运行行为或比较版本差异。

### [github-operations](skills/github-operations/SKILL.md)

提供 GitHub 仓库、Issue 或 PR 链接，指定要查看的状态或执行的操作。

## 浏览器

### [agent-browser](skills/agent-browser/)

提供网址和操作目标，用 [agent-browser](https://github.com/vercel-labs/agent-browser) 填表、提取内容或测试网页。

### [yab-browser](skills/yab-browser/SKILL.md)

指定 [Yab](https://github.com/yetanotherbrowser/yab-mcp) 标签页，或让助手从浏览历史中找回网页。

## 表达

### [humanizer-zh](skills/humanizer-zh/SKILL.md)

把原稿交给 [humanizer-zh](https://github.com/op7418/humanizer-zh)，删去套话和重复表达，保留原意。

### [ste](skills/ste/SKILL.md)

输入 `/ste` 启用[简化技术中文](https://github.com/dualface/ste-zh)。输入「停止 ste」恢复默认写法。

### [i-have-adhd](skills/i-have-adhd/SKILL.md)

优先说明下一步，长清单按主题分组。[上游仓库](https://github.com/ayghri/i-have-adhd) · [自定义修改](skills/i-have-adhd/CHANGES.md)

## 个人管理

### [ticktick-mcp](skills/ticktick-mcp/SKILL.md)

用自然语言管理滴答清单，例如「把周三交材料的提醒改到周四晚上」。[自定义修改](skills/ticktick-mcp/CHANGES.md)

## References

- [A Multi-Agent Parallel Coding Workflow in Cindy](https://zacharyzhang.com/blog/multi-agent-workflow)
- [poteto's pstack](https://github.com/cursor/plugins)
