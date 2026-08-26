# Cron prompt 清空 + 频道串台（2026-07-12）

## 症状
- 早/晚报「完全失效」：长文或脚本 JSON、无头图、无 `#News`/朝刊标题
- 消息不在 @OrienDaily，或个人晨报误进 Daily

## 根因
1. `orien-daily-morning` / `orien-daily-evening` 的 `prompt` 被空更新清空
2. `deliver` 被改到测试频道 `-1003993864069`
3. 个人晨报 `400f7a9eb23c` 使用裸 `deliver: telegram`，与频道路由混淆

## 配置路径
- 真源：`<HERMES_HOME>/cron/jobs.json`
- 备份样例：`<HERMES_HOME>/cron/jobs.json.bak-*`、`jobs.json.bak-manual-*`
- 运行日志：`<HERMES_HOME>/cron/output/<job_id>/`
- 不要找 `<HERMES_HOME>/.hermes/cron/jobs.json`（该路径在此环境不存在）

## 修复要点
1. 从 bak 恢复含 `sendPhoto` + `orien_daily_card` + `{{SCRIPT_OUTPUT}}` 的 prompt
2. 早/晚报 `deliver=telegram:-1003939091309`
3. 个人晨报 `deliver=telegram:5143065116` + skill `daily-morning-report`
4. 修完用 `cronjob list` 看 `prompt_preview` 非空
5. 不向正式频道 `run` 验证

## 相关 job
- 朝刊 `89448861115d`
- 晚刊 `7c8f832fc939`
- 个人晨报 `400f7a9eb23c`

## SKILL.md 入口（补丁若被拒，以本文件为准）
- 早/晚报失效：先查 prompt 是否为空，再查 deliver
- 个人晨报串台：只允许 DM `5143065116`
- 禁止 `cronjob update` 传空 `prompt`
