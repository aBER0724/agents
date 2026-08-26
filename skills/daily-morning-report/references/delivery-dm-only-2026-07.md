# 个人晨报投递规则（2026-07-12）

## Job
- ID: `400f7a9eb23c`
- 名称: 每日晨报
- Skill: `daily-morning-report`

## 正确投递
- `deliver: telegram:5143065116`（aBER 个人 DM）

## 禁止
- `deliver: telegram`（裸平台名，会串台）
- `telegram:-1003939091309`（@OrienDaily）
- `telegram:-1003993864069`（@orien_dev）

## 与朝刊区分
- 朝刊是 `orien-daily-morning` / `89448861115d` → Daily 频道
- 个人晨报是备考/待办/打卡 → 只发 DM

## 排查
若用户说「个人晨报进了 Daily」：
1. 查 `<HERMES_HOME>/cron/jobs.json` 里 `400f7a9eb23c.deliver`
2. 改回 `telegram:5143065116`
3. 不要用 `cronjob update` 传空 `prompt`

详见 `daily-news` → `references/cron-prompt-wipe-and-channel-mixup-2026-07.md`
