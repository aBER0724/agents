# 日期和完成记录

- 默认用 `Asia/Tokyo` 的当前时间。先把“今天、明天、本周、下周”换成具体日期。凌晨 04:00 前说的“明天”通常是睡醒后的当天；明确日期优先，影响截止时间且有歧义时先确认。
- 只说早上、中午或晚上：保留全天，时段写进说明，不能擅自补一个钟点。有具体时刻才按定时任务处理。
- 全天任务使用 `isAllDay=true`、`timeZone=Asia/Tokyo` 和当地零点的 `startDate`、`dueDate`。回读可能是 UTC 前一天 15:00，先转换到当地时间再判断。
- 已完成用 `list_completed_tasks_by_date`，给出查询范围 `search.startDate`、`search.endDate`，可按 `projectIds` 限定。核对 `status=2` 和 `completedTime`。从未完成列表消失本身不能证明完成。
- 用户临时改口，更新原任务后再读回，不为日期变化新建副本。
