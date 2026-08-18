# Markdown Output Reference

This document provides instructions for saving extracted Japanese university admission information as a local Markdown file.

## File Naming Convention

Use the following pattern:
`[大学名称缩写]-[研究科/学部缩写]-[年度].md`

Examples:
- `tokyo-u-engineering-2025.md`
- `waseda-law-2026.md`

If the university or program name is unclear, ask the user for a preferred filename before writing.

Save the file in the current working directory unless the user specifies a different path.

## File Content Structure

The Markdown file must follow this exact structure. Use Chinese for all summaries and analysis. Preserve original Japanese/English for official terms, dates, and requirements.

```markdown
# 🎓 [大学名称] - [研究科/学部名称] [年度] 募集要項

## 出愿状态

**状态**: 未开始
**最近截止日期**: [最近的一个关键截止日期及事项]

---

## 🔴 核心门槛与一票否决项 (Critical)

**出願区分**:
[填写适用的申请轨道，如：外国人留学生特別選抜・秋入学]

**出愿资格**:
[填写学历、年龄、在留资格要求]

**内诺 (事前联系导师)**:
[是否要求/建议，截止时间，所需材料，原文表述。若文件无明确要求，填写：文件未明确要求，建议主动联系以确认招生意愿]

**语言要求**:
- 日语: [EJU/JLPT 要求及有效期]
- 英语: [TOEFL/TOEIC/IELTS 要求、提交方式及有效期]

**事前审查**:
[是否需要，截止日期，所需材料]

---

## 🟡 考试内容与核心材料 (Important)

**选考方式**:
[书类审查、笔试、面试等详细说明]

**核心出愿材料清单**:
- 必须提供原件: [材料列表]
- 需要教授签字: [材料列表]
- 特殊要求: [翻译/公证等说明]

**研究计划书要求**:
[格式、页数限制、语言要求等，若无则写"无特殊格式要求"]

**报名费 (検定料)**:
[金额、支付方式、支付期限]

---

## 🟢 录取与入学信息 (General)

**募集人数**:
[具体招生名额]

**学费与奖学金**:
[初年度纳付金，学费减免制度]

**校区位置**:
[考试地点及入学后就读校区]

**担当窓口 (联系方式)**:
[院系联系邮箱及/或电话]

---

## 📅 申请时间线 (Timeline)

- `[YYYY-MM-DD] 至 [YYYY-MM-DD]` - `[事件名称]` - `[详细说明]`
- ⚠️ `[YYYY-MM-DD]` - `[容易遗漏的截止日期]` - `[详细说明]`

---

## 📝 备注

[补充说明、注意事项、文件中未明确但需要确认的事项]
```

## Output Instructions

Use the Write tool to save the file:

```
Write the full Markdown content to: [filename].md
```

After writing, confirm to the user:
- The file path where it was saved
- A brief reminder of the nearest upcoming deadline (if any)
