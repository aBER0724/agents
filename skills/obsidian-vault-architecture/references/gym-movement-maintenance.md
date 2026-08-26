# GYM movement maintenance

用于维护 `2-Area/GYM/Movements/` 与 `4-Archive/Review/Daily/` 中训练记录的一致性。

## 本次会话验证出的高价值检查项

### 1. 先查“有没有被日记引用但没建动作页”

优先扫描所有 Daily/Weekly 中 `## Workout` 段落的 wikilink，列出：
- 已引用且已有动作页
- 已引用但缺少动作页
- 引用了两个疑似重复名称的动作

这一步优先级高于补 metadata，因为“引用存在但目标页不存在”会直接让数据结构断掉。

### 2. 动作页的最低可用结构

每个动作页至少应包含：

```md
---
aliases:
max_weight:
demo_img: "![](URL)"
---
#GYM/Chest   # 或 Back / Leg / Arm / Core / Shoulder

`=this.demo_img`

## Records
```dataview
TABLE without ID
  file.link AS Date,
  L.sets AS Sets,
  L.reps AS Reps,
  (L.weight + " " + L.unit) AS Weight
FROM "4-Archive/Review/Daily"
FLATTEN file.lists AS L
WHERE contains(L.outlinks, this.file.link)
SORT file.day DESC
```
```

### 3. 两类坏数据要优先修

#### A. `#GYM/null`
这表示动作页只有壳，没有真实肌群归类。必须改成真实 tag。

#### B. `demo_img: "![]()"`
这是占位符，不算完整。能找到可靠图源时补齐；找不到时可以暂时留空，但要明确这是未完成项，不要假装它已经整理好了。

### 4. 历史记录中的空值处理

Workout 行里常见这类脏值：
- `(sets:: )`
- `(weight:: )`
- `(reps:: )`

这会让 Dataview 解析结果变脏。修复时：
- 缺失组数可先补成 `1`
- 缺失重量可先补成 `0`
- 不要臆造用户没有记录过的更具体数字

目标是“可解析且最小改动”，不是伪造训练历史。

### 5. 疑似重复动作名不要立刻删

本次会话实际发现的模式：
- `仰卧哑铃夹胸` vs `平躺哑铃夹胸`
- `宽握高位下拉` vs `宽距高位下拉`

处理原则：
- 如果历史日记两边都在真实使用，先不要删任何一个
- 先把两个页面都修到可用（tag、demo_img、Dataview）
- 真要统一名称，应该先批量改历史链接，再删旧页

### 6. 图源选择原则

本次有效做法：优先使用 `weighttraining.guide` 的动作示意图，写入 `demo_img` markdown 字段。

但要注意：搜索结果页和具体动作页不一样。程序化抓取时更稳的做法是：
1. 先通过站内搜索页找到候选动作页
2. 再用带 `User-Agent` / `Referer` 的请求抓具体动作页
3. 从页面里抽取真正的动作图链接

如果直接裸请求具体页，可能拿到 403。不是站点坏了，是请求姿势不对。
