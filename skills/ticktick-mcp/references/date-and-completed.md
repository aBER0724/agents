# 相对日期 / 时段 / 已完成任务

## 相对日期（Asia/Tokyo）
- 先取东京当前日期，再换算：今天 / 明天 / 这周X / 下周三 / 这周末。
- “下周三”= 下一个周三；若今天就是周三，则是 +7 天。
- 写入 `startDate`/`dueDate` 用 `YYYY-MM-DDT00:00:00.000+0900` + `timeZone=Asia/Tokyo` + 全天时 `isAllDay=true`。

## 只有时段没有钟点
- “早上/中午/晚上” → `isAllDay=true`，时段写 `content`。
- 不要臆造 09:00 / 18:00，除非用户给了具体时间。

## 用户改口
- 同一事项连续纠正日期/时段：`update_task` 同一 `task_id`。
- 禁止再 `create_task` 造副本。

## 已完成任务
- 查已完成：`list_completed_tasks_by_date`
  ```json
  {
    "search": {
      "startDate": "2026-07-04T00:00:00.000+0900",
      "endDate": "2026-07-11T23:59:59.000+0900",
      "projectIds": ["optional"]
    }
  }
  ```
- 返回含 `status=2`、`completedTime`。
- `get_project_with_undone_tasks` / today undone **不含**已完成。

## 全天任务回读
- 东京全天任务常回读：`前一天T15:00:00+0000` + `timeZone=Asia/Tokyo` + `isAllDay=true`。
- 这是正常存储形态，不是“写到昨天了”。

## 项目路由（社交/缴费）
- 吃饭/社交/生活缴费/手机 → `🇯🇵JP Stay` (`686a3519e51ed10f43beb714`)
