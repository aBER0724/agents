---
name: obsidian-vault-architecture
description: Obsidian Vault 架构规则 — 管理 aBER 的笔记文件时必须遵守的编号目录、MOC 中枢、实体目录、模板流水线等规则
tags: [obsidian, vault, architecture, para, moc, templater]
---

# Obsidian Vault 架构规则

管理 aBER 的 Obsidian vault 时必须遵守以下架构规则。

## 1. 编号目录结构

```
0-Config/     ← 基础设施（模板、脚本、字体）
1-Project/    ← 有明确终点线的事（status + deadline）
2-Area/       ← 持续维护的兴趣/知识域（无终点）
3-Resource/   ← 引用型素材库（Book/Media/Article）
4-Archive/    ← 失活区（Review/Relationship/Kanban）
5-Index/      ← 收件箱（Floating/Clippings/Capture）待归类
YOLO/         ← AI 元层（skills/memory），不污染 PARA
```

## 2. MOC as Hub（地图即入口）

- 每个 Area/Project 都有 `MOC-x.md` 做导航中枢
- 用 Dataview 动态聚合子页，不依赖文件夹层级发现内容
- HomeBase.md 是总 MOC

## 3. 实体目录法

高频域按实体分目录聚合所有相关文件：
- 套磁：`套磁/{学校略称}-{教授名}/`
- 每个实体目录包含该实体的所有文件（套磁信、研究计划书、面试准备等）

## 4. Database View 化

需要表格操作的域用 `.base` 配置文件：
- 如 `套磁.base` — 定义 filters、properties、views
- 配合 Database View 插件实现 Notion-like 表格视图

## 5. Frontmatter + Tags 双驱动

- YAML frontmatter 做结构化数据（status、current、target 等）
- 层级标签做语义分类：`#Type/MOC` `#Area/AI` `#Review/Daily` `#GYM/Arm`
- 两者配合驱动 Dataview 查询

## 6. Templater 流水线

新建笔记走模板流程，消灭手工命名/归档决策：
- `tp.user.move_and_rename(tp, targetDir, newName)` — 自动归档
- `tp.user.prompt_aliases(tp)` — 标准化别名
- `tp.user.create_project_moc(tp)` — 一键建项目骨架

## 7. Project vs Area 边界

| 类型 | 特征 | 示例 |
|------|------|------|
| Project | 有 status + deadline | MasterExam（2026夏修士入学） |
| Area | 无终点，持续积累 | AI, System, GYM, Japanese |

## 8. Review 时序归档

```
4-Archive/Review/
├── Daily/     ← 链接上周的 Next Week
├── Weekly/    ← 汇聚本周所有 Daily
├── Monthly/   ← 汇聚本月所有 Weekly
└── Yearly/    ← 年度回顾
```

## 9. Resource 图书馆模式

```
3-Resource/
├── Book/
│   ├── Fiction/
│   ├── Textbook/
│   └── Light Novel/
├── Media/
│   ├── Movie/
│   └── TV-Show/
└── Article/
```

新建时模板弹窗选类型 → 自动放入对应子目录 → 标准化 frontmatter

**⚠️ 常见放错归类（必须避免）：**
- 募集要项 / 出愿指南 → `1-Project/MasterExam/募集要项/`（有 deadline 的项目资料；注意实际 vault 目录名是简体 `募集要项`，不是日文 `募集要項`），不是 `3-Resource/Article/`
- 大学招生信息 → `1-Project/MasterExam/募集要项/`，不是 Article
- Article 只放引用型素材（博客、评论、剪藏），不放项目交付物

**⚠️ 新建文件前必须做：**
1. 先 `client.list()` 检查是否已有目标目录/文件（如 `1-Project/MasterExam/募集要项/` 下是否已有该大学文件；套磁域则检查 `套磁/` 下是否已有该教授实体目录）
2. 有就更新既有文件；没有再考虑新建目录或文件
3. 大学“是否需要套磁/出愿判断/募集要项摘要”属于 `募集要项/`，不要放入 `套磁/{学校}-{教授}/`，除非正在写具体教授的套磁信、研究计划书或面试准备
4. 绝不往 `3-Resource/Article/` 里塞项目型资料

## 10. 原子笔记原则

每个独立概念一个 md 文件. 复合笔记拆为索引页 (MOC/Type/MOC) + 子笔记 (Type/Concept), 子笔记之间用 `[[wikilink]]` 互引.

**示例:** 「离散分布」索引页包含速查表 + wikilink:
```markdown
| 分布 | 笔记 | E[X] | Var(X) |
|------|------|------|--------|
| [[二项分布]] B(n,p) | [[二项分布]] | np | np(1-p) |
| [[泊松分布]] Pois(λ) | [[泊松分布]] | λ | λ |
```

**拆分规则:**
- 一个概念可以独立出题/被引用 → 独立成文件
- 索引页只放速查表 + wikilink + 考试题型概览, 不放详细推导
- 子笔记结构: frontmatter (aliases + tag) → 定义/公式 → example callouts → 考试题型 → Links
- 原子笔记的 tag 用三级路径, 如 `#Area/Math/ProbabilityTheory/Binomial` (领域/学科/子主题/概念)

**为什么:** aBER 在其他笔记中引用时 `[[贝叶斯定理]]` 比链接到 `[[条件概率与贝叶斯定理#贝叶斯定理]]` 干净得多.

**参考:** `2-Area/Math/` 下的线性代数和微积分目录就是原子粒度的标杆 (每个概念一个文件, 如 `行列式.md`, `洛必达定理.md`).

## 11.4 Japanese JLPT Grammar note rules

For `2-Area/Japanese/JLPT/文法/`, do not invent a parallel folder structure. aBER's live vault uses:

- `2-Area/Japanese/JLPT/文法/MOC-文法.md`
- `2-Area/Japanese/JLPT/文法/N1/` ... `N5/`
- `2-Area/Japanese/JLPT/文法/文法.base`

When adding or fixing grammar notes:

1. Check the existing level folder first, especially `N2/`, before creating anything.
2. Preserve the existing frontmatter shape: `level`, `classification`, `frequency`, `source`, `class`.
3. Respect the existing `class` grouping used by `.base` views (for N2, examples include `N2-1` through `N2-7`). If a note exists but `class` is blank, fill it instead of creating a duplicate.
4. If a grammar note task is scoped by frontmatter `class` (for example `class: N2-*`), treat that metadata filter as authoritative and search the entire `2-Area/Japanese/JLPT/文法/` tree across `N1/` to `N5/`. Do **not** limit the scan to the same-named level folder such as `N2/`, because some notes intentionally live in another level directory while still belonging to the target lesson group.
5. For `接续` / `接続` normalization, **frontmatter and body do NOT use identical formatting** in this vault:
   - frontmatter `接续` / `接続`: **no backticks** around word-class tags
   - body `### Usage`: **keep backticks** around word-class tags, e.g. `` `名` `` `` `イ形` `` `` `ナ形` `` `` `動` ``
6. Normalize adjective class labels to `イ形` / `ナ形` — do not leave `い形` / `な形` in either frontmatter or `Usage`.
7. When `Usage` contains wikilinked conjugation labels such as `[[辞書形]]`, `[[ない形]]`, `[[ている形]]`, `[[ます形]]`, `[[た形]]`, or footnotes like `[^1]`, **do not run broad regex replacements across the whole string**. In particular, never replace raw `な形` / `い形` blindly, because it can corrupt `[[ない形]]` into `[[なイ形]]` and then into `[[な`イ形`]]`.
8. For `接续` cleanup, prefer a two-stage method:
   - first repair corruption and preserve structure
   - then do small, explicit compactions (for example compress repeated suffix patterns like `A + X / B + X / C + X` into `A・B・C + X`)
   Do **not** mix structural rescue and style compaction in one broad batch regex pass.
9. If a file's frontmatter `接续` suddenly contains section headings such as `### Description` / `### Examples` / `## Links`, treat it as a corruption event from an over-greedy rewrite. Stop batch edits and rebuild that file's `接续` and `Usage` manually from the surviving body content before touching other files.
10. After any batch `接续` cleanup, run a verification pass specifically for these corruption signatures:
   - backticks inside wikilinks, e.g. `[[な`イ形`]]`
   - malformed `[[なイ形]]`
   - frontmatter `接续` swallowing later sections
   - frontmatter/body mismatch between `接续` and `### Usage`
   If any appear, stop further batch writes and switch to targeted manual repair.
11. User-preferred formatting for compacted `Usage` lines:
   - repeated suffixes should be compressed, e.g. `A + X / B + X` → `A・B + X`
   - metadata `接续` uses the compact form **without** backticks
   - body `Usage` uses the same compact form **with** backticks on word-class tags
12. This pitfall has already occurred on real files such as `〜ばかりか`, where an over-broad rewrite swallowed `Description / Examples / Links` into `接续`. Treat similar symptoms as a manual-rebuild case, not a regex-cleanup case.
13. Existing filenames may be more explicit than the textbook shorthand, e.g. `〜際(は・に)`, `〜に際して・〜に際し`, `〜限り(は)(状態)`, `〜限りでは(範囲)`, `〜にわたって・〜にわたり`. Reuse the existing note and add aliases when needed; do not create a second near-duplicate file just because the source page uses a shorter label.
14. If a grammar point is truly missing, create it inside the correct level folder and follow the local body structure: `Usage` → `Description` → Chinese gloss → `Examples` → `Links`.
15. If a closely related N3 note already carries N2-relevant content (for example `〜最中(に・だ)` or `〜一方だ`), check whether the vault already encodes that by tags / metadata before duplicating it blindly.
   - frontmatter `接续` / `接続` mirrors the same structure but **without** backticks, e.g. `名・イ形・ナ形・動[[普通形]] + ...`
   - normalize `い形` / `な形` to `イ形` / `ナ形`
   - use `/` for alternatives, not `or`
7. If you bulk-normalize `### Usage`, do **not** blindly copy that exact string into frontmatter. Strip markdown decoration for metadata while preserving the same structural grouping and order.
8. If a closely related N3 note already carries N2-relevant content (for example `〜最中(に・だ)` or `〜一方だ`), check whether the vault already encodes that by tags / metadata before duplicating it blindly.

### Metadata-cleanup pitfall: class filter beats directory name

When the user asks for a frontmatter cleanup such as removing formatting from `接续` / `接続` fields and explicitly says to filter by `class` (for example `class: N2-*`), do **not** assume the target files are all under `N2/`. The safe sequence is:

1. Search the whole `文法/` tree across all levels.
2. Select files by frontmatter `class` value, not by folder name.
3. Only then batch-edit the target metadata field.
4. Verification must use the same whole-tree `class` filter, so cross-level notes are not missed.

This is a high-priority pitfall for JLPT grammar maintenance: directory-scoped edits can silently miss cross-level notes or give a false sense of completion.



当用户要在 `2-Area/GYM/MOC-GYM.md` 里加训练统计时，不要默认堆 Dataview 表格。aBER 对这种展示的偏好是：**MOC 以图表为主，表格只留少量必要明细**。

推荐结构：
- 顶部 2~3 句 `dataviewjs` 文字摘要（最近重点部位、最近常做动作、累计训练天数/总组数/总训练量）
- 图表优先：最近 30 天部位分布、最近 30 天动作热度、重点动作重量趋势、最近进步榜
- 仅保留 1 个必要明细表，如「最近 10 次训练明细」

## 11.2 ChartsView 插件接入规则（重要）

如果 vault 已安装 `obsidian-chartsview-plugin`，优先用 `chartsview` 代码块做 GYM MOC 面板，而不是大段 Dataview 表格。

**正确写法必须贴近插件 wiki 示例：**

```chartsview
#-----------------#
#- chart type    -#
#-----------------#
type: Pie

#-----------------#
#- chart data    -#
#-----------------#
data: |
  dataviewjs:
  return dv.pages()
           .groupBy(...)
           .map(...)
           .array();
```

关键点：
1. `data` 段用 `|` 多行字符串，不要写成嵌套 YAML 对象
2. `dataviewjs:` 后直接写返回语句，格式贴近插件文档示例
3. **最终必须返回数组**；常见做法是链尾加 `.array()`，或直接返回标准 JS 数组
4. 若喂给插件的不是数组，ChartsView 组件会报错：`r.filter is not a function`

## 11.3 GYM 统计数据源规范

GYM 面板的数据源默认来自 `4-Archive/Review/Daily/` 的 `## Workout 🏋️` 列表项。

解析时只统计：
- section 为 `Workout 🏋️`
- 含动作 wikilink（如 `[[卧推]]`）

重量/训练量统计依赖结构化字段：
- `sets::`
- `reps::`
- `weight::`
- `unit::`

如果日记里出现半结构化或缺失值（如 `sets:: )`、`weight:: )`），要先修记录，再指望 MOC 面板正确渲染。


## 11.4 多图来源处理规则（重要）

当用户说“我发了两张图 / 多张图”并要求整理目录、语法点、题目或表格进 Obsidian 时，不能只处理当前一张后就汇报完成。必须先确认本轮附件/缓存中的全部图片，并按顺序逐张处理，再汇总结果。

最低要求：
1. 先枚举当前会话能拿到的全部相关图片缓存或附件。
2. 对每张图分别抽取结构化内容（课次 / 条目 / 语法点 / 页码等）。
3. 汇总时明确区分：
   - "改了多少个文件/条目"（change count）
   - "整理到第几课"（coverage by lesson）
4. 如果只完成了部分图片，必须显式说“目前只处理了第 X 张/第 X 页”，不能说成“整理完了”。
5. 若视觉/OCR工具拿不到第二张图内容，先说明“当前只拿到文件路径，没有拿到有效内容”，并要求用户重发，而不是默认任务结束。

这是 Obsidian 图片入库类任务的高优先级 pitfall：**多图任务默认未完成，直到所有图片都处理完或明确声明缺失。**

每个 Area 可有独立的子结构方式，不强求统一：
- AI/ — 按实体分（Prompts/Model/Company）
- System/ — 按系统分（Windows/MacOS/Linux）
- GYM/ — 按肌肉部位分（Movements/）

### GYM/Movements 维护规则

GYM 动作笔记是固定结构的数据页，不是随手记的普通笔记。维护时按这个顺序做：

1. 先扫描 `4-Archive/Review/Daily/` 和相关 Weekly/Review 中 `## Workout` 段的 wikilink。
2. 任何出现在训练记录里的动作，如果 `2-Area/GYM/Movements/` 里没有对应笔记，先补建动作笔记，再谈整理历史记录。
3. 动作笔记至少要有可用 frontmatter：`aliases`、`max_weight`、`demo_img`；正文至少要有一个肌群 tag（如 `#GYM/Chest` / `#GYM/Back` / `#GYM/Leg` / `#GYM/Arm` / `#GYM/Core`）和 Dataview 记录表。
4. `#GYM/null` 不是合法归类。看到它就说明这个动作页还是半成品，必须改成真实肌群标签。
5. `demo_img: "![]()"` 只是占位符，不算完成。能找到可靠示意图就补齐；找不到时宁可显式留空，也不要乱塞不相关图片。
6. 处理疑似重复动作名时，先检查历史日记是否两边都在被真实使用。只要历史链接还在用，就先保持兼容，不要急着删除或强行合并；先把两个页面都修到可用，再决定是否统一名称。
7. 日记里的 Workout 行如果出现 `(sets:: )`、`(weight:: )` 这类空值，Dataview 会变脏。整理时要补成最保守的可解析值（如 `sets:: 1`、`weight:: 0`），但不要发明用户没有记录过的训练细节。

详见 `references/gym-movement-maintenance.md`。


## Example callout 格式

Obsidian 的 example 必须使用 callout 语法:

```markdown
> [!example] 例题标题
> 题目内容
> 解答内容
> 更多解答
```

❌ 不要用粗体: `**[例题] xxx**`
✅ 用 callout: `> [!example] xxx`

## Frontmatter 规范 (学科笔记)

学科/知识笔记的 frontmatter 格式:
```yaml
---
aliases: [English Name, 日文名, 常见别称]
---
#Area/{学科}/{子主题}/{概念} #Type/Concept
```

- aliases 包含中/英/日三种语言的常见名
- tag 用四级路径: `#Area/Math/ProbabilityTheory/Binomial`
- 索引页用 `#Type/MOC`, 概念页用 `#Type/Concept`

## 11.4 JLPT 文法区维护规则（重要）

当用户根据教材目录页要求整理 `2-Area/Japanese/JLPT/文法/` 时，先区分两个层次：

1. **笔记是否存在**
2. **`.base` 视图是否把它正确分到课次 group**

很多时候“看起来缺失”不是因为没有笔记，而是因为 frontmatter 里的 `class` 为空，导致 `.base` 视图里对应课次（如 `N2-12` / `N2-13` / `N2-14` / `N2-15`）只显示了两三条，像是没整理完。

### 处理流程

1. 先读 `文法.base`，确认当前视图的 `groupBy` 字段。当前这套 JLPT 文法库是按 `class` 分组，不是只按 `level`。
2. 用户发教材目录截图时，不要只处理当前肉眼看到的“少数缺项”。要把截图中的整页目录语法点做成 expected list，然后和对应等级目录（如 `N2/`）做完整差分。
3. 差分时允许“课本目录写法”和“现有站点笔记写法”不完全一致，例如：
   - `〜際(に)` ↔ `〜際(は・に)`
   - `〜にこたえて` ↔ `〜に応えて・〜に応え`
   - `〜ものの・〜とはいうものの` ↔ `〜ものの`
4. 如果笔记存在但 `class` 为空，优先补 `class`，不要误判成“缺笔记”。
5. 如果课本按课次编排，而现有库存在 N3/N2 交叉条目，允许保留 `level: N3` 但把 `class` 归到 N2 课次组，只要用户要的是“按教材课次看起来完整”。
6. 只有在对应语法点确实不存在时，才新建笔记。

### JLPT 文法教材课次映射补充规则

当用户直接给出《新完全マスター / 新完全掌握》之类教材的课次目录时，**用户提供的课次表就是当前任务的权威来源**。处理 `2-Area/Japanese/JLPT/文法/N2/` 时按下面顺序做：

1. 先把用户给出的课次目录整理成 lesson → grammar items 的明确映射，再和现有 `N2/` 文件做差分。
2. 对**唯一明确对应**的条目：直接补 `class: N2-xx`。
3. 对**真缺失**的条目：新建笔记，并补齐最小 frontmatter（`level / classification / frequency / source / class`）。
4. 对**重复出现在多课中的语法**（例如同一语法点在不同课以不同功能再次出现）：默认**先不操作**，除非用户明确要求你为重复项也建立课次策略。
5. 如果一个**现有文件同时覆盖多个教材条目**（例如合并笔记名里含多个语法，可能同时命中两课），不要先挂一个再被后续覆盖；应立刻停下，把它列为 ambiguous，等用户决定：
   - 保留在哪一课
   - 清空 `class`
   - 或者未来拆笔记
6. 如果执行中发现自己已经把同一个文件的 `class` 从一课改写成另一课，必须立刻停止后续批量写入，先向用户报告冲突，而不是继续批量覆盖。

### JLPT 文法后半本整理的稳妥策略

当任务目标是“把后半本一次整理完”，但目录来源不稳定（OCR/视觉结果不可信、公开搜索漂移）时：

1. 不要根据不可靠 OCR / 搜索结果脑补课次。
2. 优先等待或索取用户给出的教材课次清单，把它当作唯一权威。
3. 一旦拿到清单，先批量处理**非重复项**，把重复项单独列出给用户拍板。
4. 汇报时分开写：
   - 已成功挂课的唯一项
   - 明确缺失待新建的项
   - 重复/冲突暂缓处理的项

### 处理流程

1. 先读 `文法.base`，确认当前视图的 `groupBy` 字段。当前这套 JLPT 文法库是按 `class` 分组，不是只按 `level`。
2. 用户发教材目录截图时，不要只处理当前肉眼看到的“少数缺项”。要把截图中的整页目录语法点做成 expected list，然后和对应等级目录（如 `N2/`）做完整差分。
3. 差分时允许“课本目录写法”和“现有站点笔记写法”不完全一致，例如：
   - `〜際(に)` ↔ `〜際(は・に)`
   - `〜にこたえて` ↔ `〜に応えて・〜に応え`
   - `〜ものの・〜とはいうものの` ↔ `〜ものの`
4. 如果笔记存在但 `class` 为空，优先补 `class`，不要误判成“缺笔记”。
5. 如果课本按课次编排，而现有库存在 N3/N2 交叉条目，允许保留 `level: N3` 但把 `class` 归到 N2 课次组，只要用户要的是“按教材课次看起来完整”。
6. 只有在对应语法点确实不存在时，才新建笔记。

### JLPT 文法区常见坑

- **坑 1：把“缺 group”误当成“缺笔记”**  
  `.base` 里某课只显示 2 条，常见原因是其余笔记没有 `class`，不是没建。

- **坑 2：只跟着单张截图修**  
  用户连续发多张目录页时，必须做全量差分，不然会出现“这一页好了，下一页还缺”的假完成。

- **坑 3：强行按 `level` 隔离，破坏教材课次视图**  
  某些 N3 条目会被教材编进 N2 某课的话题组里；如果用户看的是课本目录，`class` 应优先服务课次展示。

### 完成标准

- 目录截图中列出的语法点，在对应等级目录里都能找到真实笔记或规范映射对象。
- `.base` 里相关课次 group 的条目数与目录截图相符，不再出现“12课只剩两条”这种假缺失。
- 新建条目至少带 `level` / `classification` / `frequency` / `source` / `class` 五项 frontmatter，避免“建了但没接电”。

### 目录优先拆分规则（aBER 已明确确认）

当同一个语法形式在教材目录中被拆到不同课次时，**必须按目录拆成独立笔记**，不要为了省事合并在一个文件里。

规则：
1. 只要教材目录是分开的，就拆开，保证 `.base` 视图能和课次一一对应。
2. 即使两个条目表面形式相同（如 `〜ものだ`、`〜ことだ`、`〜ものか`、`〜まい`、`〜どころではない`），只要课次不同，就应按语义或课次补充区分文件名。
3. 命名优先用**语义区分**，如：
   - `〜ものだ(回忆・感叹)`
   - `〜ものか(否定意志)`
   - `〜どころではない(余裕がない)`
4. 如果暂时拿不到足够语义信息，又必须避免覆盖已有条目，可先用课次或功能性括注占位，后续再精修命名。
5. 不要把“目录重复出现”简单理解为“同一条挂错课号”。先判断是不是教材把**同形异义**拆到不同课次；如果是，就保留原课条目并新增另一课条目，不能覆盖原有 `class`。

本轮已经验证过需要按目录拆分的典型组：
- `〜ものだ` → `N2-23 / N2-26`
- `〜ことだ` → `N2-24 / N2-26`
- `〜ものか` → `N2-12 / N2-24`
- `〜まい` → `N2-22 / N2-24`
- `〜どころではない` → `N2-12 / N2-18`
- `〜だけに` vs `〜だけあって・〜だけ（のことは）ある` → `N2-17 / N2-19`

### 图像识别取证规则（JLPT 目录图）

当用户连续发教材目录页、语法页截图来校正课次时：
1. 先把图片当作**课次判定证据**，不要让旧 frontmatter 或文件名优先于新图。
2. 默认 OCR/vision 工具不可靠时，可以改走 `gemini-2.5-flash` 这类更强视觉模型做二次取证。
3. 提问必须严格限制为：**只识别图片里实际可见的标题、说明、例句、接续，不要脑补**。
4. 先根据识别结果判断该条的语义方向（如“真理/一般论”“忠告”“回忆・感叹”“否定意志”“余裕がない”），再决定文件该归哪一课。
5. 对于同形异义条目，图片一旦能证明两课含义不同，就立即拆文件，不再尝试共用一个笔记。

### 11.5 同形异义语法的分课规则（JLPT 文法区，高优先级）

当教材目录把**同一个表层形式**放进不同课、但每课标题方向不同（如 `〜ものだ`、`〜ことだ`、`〜どころではない`、`〜だけに`）时，**绝对不能**通过“把已有文件的 `class` 从旧课改成新课”来处理。这样会把前面已经整理好的课次覆盖掉，造成另一课凭空消失。

正确顺序：
1. 先看教材**课标题方向**（理由 / 评价 / 提案 / 感动 / 不能 等），不要只看语法表面写法。
2. 再看图片里的**说明、接续、例句**，确认这一次出现的语义属于哪一课。
3. 如果只是同名复现但语义不同，必须**拆文件**，不要共用一个文件硬挂两个 `class`。
4. 文件名优先按**语义后缀**区分，而不是简单用课号后缀；例如：
   - `〜ものだ`（一般论）→ `N2-23`
   - `〜ものではない`（忠告）→ `N2-24`
   - `〜ものだ(回忆・感叹)` → `N2-26`
   - `〜どころではない・〜どころか`（程度差）→ `N2-12`
   - `〜どころではない(余裕がない)` → `N2-18`
   - `〜だけに`（理由）→ `N2-17`
   - `〜だけあって・〜だけ（のことは）ある`（评价）→ `N2-19`
5. 如果用户明确说“重复的先不操作”，就先跳过所有跨课同形条目，等拿到教材截图后再按语义拆分。
6. 一旦误把旧条目覆盖成新课，第一步不是继续改，而是**先恢复原课**，再新建新语义条目。

### 同形异义条目处理模板

- **23课 `〜ものだ`**：一般论 / 常识 / 真理判断  
- **24课 `〜ものではない`**：忠告 / 规范 / 不应该  
- **26课 `〜ものだ(回忆・感叹)`**：过去习惯回忆 / 感叹 / 惊讶  
- **24课 `〜ことだ`**：忠告 / 建议  
- **26课 `〜ことだ(感叹)`**：惊讶 / 感动 / 讽刺  

这类条目整理时，优先把“教材图里的说明原句”写进 `Description`，并在 `source` 中标明课次来源（如 `《新完全マスターN2文法》第24課`），避免以后再次混回一个文件。

## 11.5 JLPT 文法重名条目拆分规则（重要）

当《新完全マスター》目录把**同一个表层语法名**分配到不同课次、而且课标题语义不同的时候，必须按**课次语义**拆成多个笔记，不能继续共用一个文件。

适用信号：
- 用户发来的目录或正文页显示同一语法在不同课重复出现
- 课标题语义明显不同，例如：
  - `〜ものだ`：一般论 / 常识判断 vs 回忆 / 感叹
  - `〜ことだ`：忠告 / 建议 vs 感叹
  - `〜ものか`：强否定判断 vs 否定意志
  - `〜どころではない`：程度落差 vs 没有余裕去做某事
  - `〜まい`：推量 / 委婉意见 vs 否定意志 / 犹豫

处理规则：
1. **目录优先**。只要教材目录把它们分成不同课，就拆开，目标是让 `.base` 的 `class` 分组能与课次一一对应。
2. **按语义命名**，不要为了省事共用旧文件。推荐：
   - `〜ものだ(回忆・感叹)`
   - `〜ことだ(感叹)`
   - `〜ものか(否定意志)`
   - `〜どころではない(余裕がない)`
3. **不要覆盖旧课号**。如果原笔记已经属于前面课次，后面课次应新建语义版，而不是直接改原文件的 `class`。
4. **不需要拆的情况**：如果目录本身把多个近义形式放在同一条（例如 `〜わけにはいかない・〜わけにもいかない`），就保持合并，只挂一个课次。
5. 处理顺序必须是：
   - 先看目录课标题方向
   - 再看正文页的说明 / 例句 / 接续
   - 最后决定是“保持合并”还是“按语义拆分”
6. 只要用户明确说“拆都要拆开，这样才能和目录对应”，后续同类条目默认按拆分处理，不再试图维持一个大合并文件。

参考：`references/jlpt-grammar-pdf-ocr-and-lesson-splitting.md`

## 12. 文件命名规范

套磁域标准命名：
- `套磁信_{学校}_{教授名}研.md`
- `研究計画書_{学校}_{教授名}研.md`
- `面接準備_{学校}_{教授名}研.md`

学校略称：
- 東科 = 東京科学大学
- 都立大 = 東京都立大学
- 芝浦工 = 芝浦工業大学
- 阪大 = 大阪大学
- 立命館 = 立命館大学
- 理科大 = 東京理科大学

## 13. MasterExam 复习科目结构

`1-Project/MasterExam/复习科目/` 下每个科目文件结构（按 aBER 偏好的打开顺序排列）:

1. frontmatter (aliases) + `#Area/` tag
2. **复习优先级**: P0~P3 等级 + 一句说明
3. **知识点 checklist** (`- [ ]` items) — 打开笔记即可看到复习进度
4. **复习路线** (numbered steps) — 按优先级排序的具体复习步骤
5. 参考书 / 参考教程
6. **各校具体考点** — per-school exam points (`###` per school, with 过去问信号), 放在后面需要时再翻
7. 笔记 (dataview query)

**⚠️ Section 顺序很重要**: aBER 要求一打开笔记就能看到复习路线和知识点清单, 各校具体内容放后面, 需要时再看。不要把各校考点或参考书放在知识点前面。

考点信息来源: `1-Project/MasterExam/募集要项/{大学名}.md` 中的「具体考点」sections.
科目矩阵: `1-Project/MasterExam/MOC-MasterExam.md` 中的 cross-school subject table（含优先级标注列，不再单独设 P0~P3 分表）。
MOC 只做导航中枢：倒计时 + 套磁入口 + 备考科目矩阵（含优先级） + 一行路线箭头（P0→P1→P2→P3） + TODO + 相关文件。各科目详细知识点与复习步骤的唯一权威在各科目文件中，MOC 不重复抄写。更新科目文件时 MOC 的矩阵和路线箭头随动即可。

### ⚠️ 知识点必须从实际考题反推, 不能用通用模板

aBER 会拿实际过去问截图来验证知识点覆盖. 知识点清单必须:

1. **从募集要项的「具体考点」+ 过去问反推** — 只列三校实际出过的考点, 砍掉通用教科书有但不考的内容
2. **用过去问截图交叉验证** — aBER 发来过去问图片时, 用 OCR (`easyocr`, `Reader(['ja','en'], gpu=False)`) 提取文字, 逐条对照知识点清单, 补漏
3. **科目名严格按募集要项原文** — 不臆造合并名. 例: 東科B群是「数理論理学, オートマトンと形式言語」, 不是「離散数学・情報理論」. 数理論理学 ≠ 符号理論 ≠ 離散数学, 三个不同的东西
4. **不知道就不写** — 没确认过的考点不要塞进知识点清单凑数

### 优先级标注规则

在 MOC-MasterExam.md 和每个科目文件顶部统一标注:
- **P0**: 三校共通, ROI 最高, 先打底座（微积分/线代/概率统计）
- **P1**: 两到三校共通, 高优先, 先共通后分语言（算法/数据结构/编程）
- **P2**: 单校特化, 必须准备（東科自动机/形式语言 B群必答）
- **P3**: 单校特化, 可选分野, 可回避（東理創域符号理论/位相測度代数）

**⚠️ aBER 只考東理創域, 不考工学。** 募集要项和复习科目中不保留工学情報工学専攻信息。

**⚠️ aBER 只考東科情報工学系 (A群/B群/C群), 不考数理・計算科学系。** 数理・計算科学系有独立的出題構成 (問A~問C + 問1~問9, 含代数学/位相/線形計画法等), 这些分野不要混入 aBER 的复习科目文件。详见 `references/exam-experience-research.md` 中的区分标注。

### 跨科目原子笔记模式

当同一个知识点在多个复习科目文件中重复出现时，不要在三个文件里各抄一份——抽出来做成跨科目原子笔记，放在 `2-Area/{学科}/` 下。

**触发条件**: 一个知识点同时出现在两个或更多科目文件的 checklist 或复习路线中。典型场景: 算法 / 数据结构 / 编程三个科目大量重叠（Union-Find、連結成分ラベリング、网格遍历等）。

**原子笔记结构** (纯知识内容，不是考点信息):
```
---
aliases: [English Name, 日文名, 中文别称]
---
#Area/{学科}/{子主题}/{概念} #Type/Concept

## 定义           ← 一句话/一段话定义

## 实现           ← 代码、公式、图示

## 复杂度          ← 时间/空间复杂度分析

## 应用           ← 该知识点的典型应用场景

## Links          ← 互引其他原子 + 回指已有教材笔记
```

**⚠️ 原子笔记只放知识内容（定义、代码、公式、复杂度、应用），不放考点信息。** 各校具体考点、各维度考法属于「复习科目」文件，不是原子笔记的职责。

**⚠️ 创建前先检查已有笔记是否已覆盖该概念。** 如果已有笔记（如 `栈和队列.md` 已有完整栈与队列内容），不要创建同名或近名原子笔记（如 `栈与队列.md`）。只有真正缺少独立知识文件的概念才需要新建。不要为了"原子化"而制造冗余文件。典型错误：已有 `栈和队列.md`（1195行完整教材笔记）却另建 `栈与队列.md`（只放考法摘要）——内容重复，维护两份，aBER 不知道看哪个。

**⚠️ 原子笔记内容风格对齐已有教材笔记。** 参考 `2-Area/Computer Science/Data Structure/` 下的 `树.md`、`图.md`、`排序.md`、`查找.md`：定义 → 代码实现 → 性质/复杂度分析 → 应用。不要自创"三维度考法"结构。

**科目索引页瘦身为 wikilink 索引**:
- 知识点 checklist 直接用 wikilink 指向原子笔记或已有教材笔记
- 复习路线用 wikilink 指向原子，不重复抄内容
- 各校具体考点段留在科目文件中（不放原子笔记里）

**⚠️ aBER 的核心需求**: "准备一个知识点时，能在一个文件里看到完整知识" — 原子笔记必须在一页内展示该概念的完整知识（定义、实现、复杂度、应用），不要让 aBER 翻三个文件才能拼出一个概念的全貌。考点信息（哪所学校怎么考、什么题型）留在复习科目文件中。

**⚠️ 不要合并成一个科目文件**: 三个科目文件本身要保留为索引页，因为 aBER 复习时有时按科目维度打开（只看算法、只看编程）。原子笔记解决的是跨科目知识复用问题，不是消灭科目分类。

**⚠️ 复习路线必须按知识依赖排序，不按科目排队**: 不能"先学完数据结构再学算法最后编程"——三个科目在同一个知识点上是咬合的。正确做法：按知识点学，一个知识点打通三个角度。但要注意前置依赖（如先学数组再学网格遍历，先学栈队列再学 DFS/BFS）。复习科目文件中的路线已按考试 ROI + 知识依赖排序，照走即可。

**实例**: 算法 / 数据结构 / 编程 三个文件中 Union-Find 各有一份 → 抽到 `2-Area/Computer Science/Algorithm/Union-Find.md`。原子笔记放定义 + `parent[]` 基本实现 + 路径压缩 + 按秩合并 + 复杂度表 + 应用。三个科目文件的 checklist 改为 `- [ ] [[Union-Find]] — 代表元 / 経路圧縮 / 名大 Python 手追`。哪些学校怎么考留在科目文件的「各校具体考点」段。

详见 `references/cross-subject-atom-pattern.md`。

## 13.1 Markdown/LaTeX 书写规范

笔记中所有数学符号和代码引用必须用正确的 Markdown 语法，不得用纯文本字符替代：

- **复杂度记号**: `$O(1)$`、`$O(n)$`、`$O(\alpha(n))$`、`$O(H \times W)$` — 不写 `O(1)`、`O(α(n))`、`O(H×W)`
- **数学符号**: `$\approx$`、`$\geq$`、`$\leq$` — 不写 `≈`、`≥`、`≤`
- **代码引用**: `` `parent[]` ``、`` `find(x)` ``、`` `push` ``、`` `visited[][]` `` — 不写裸的 `parent[]`、`find(x)`、`push`
- **条件判断**: `` `if(0<=nx && nx<H)` `` — 不写裸的 `if(0<=nx && nx<H ...)`

**规则**: 看到笔记内容里有任何字母+括号/方括号的组合、渐近记号、比较运算符，默认用 `$...$` 或反引号包裹。Obsidian 渲染靠语法标记，纯文本字符不触发渲染。

## 14. 同步规则

本地文件更新后必须主动同步到 Obsidian vault（WebDAV），包括套磁报告、研究计划等。不要等用户提醒。

## 15. OCR 工作流（过去问截图验证）

aBER 发来过去问截图时，用 OCR 提取文字逐条对照知识点清单:

```python
# 安装（只需一次）
# uv pip install --python <HERMES_INSTALL>/.venv/bin/python3 easyocr

import easyocr
reader = easyocr.Reader(['ja', 'en'], gpu=False)
result = reader.readtext('<HERMES_HOME>/image_cache/img_xxx.jpg', detail=0)
print('\n'.join(result))
```

- `vision_analyze` 工具不一定能提取日文文本，easyocr 更可靠
- 图片缓存在 `<HERMES_HOME>/image_cache/`
- 提取后逐条对照科目文件的知识点 checklist，补漏

## 16. 网络搜索备考经验

搜索三校院试合格体験記的推荐流程:

1. **用 Yahoo Japan 搜索** (`search.yahoo.co.jp`) — 比 Google 更容易找到日本博客和 note.com 文章
2. **搜索词**: `{大学名} 大学院 入試 経験 過去問` 或 `{大学名} 院試 合格体験記`
3. **点击 note.com 结果** — 合格体験記最多
4. **用 `browser_console` 提取全文**:
   ```javascript
   document.querySelector('article').innerText.substring(0, 8000)
   // 如有更多内容:
   document.querySelector('article').innerText.substring(8000, 14000)
   ```
5. **提取关键信息**: 频出考点, 参考书, 勉強時間配分, 出題傾向, 倍率
6. **交叉验证**: 将经验贴提到的考点和科目文件知识点清单比对，补漏

详见 `references/exam-experience-research.md`。
