# Cron Config Bugs (2026-05-10, updated 2026-05-13)

## Bug 1: Wrong script path / symlinks blocked
- **Problem**: Cron looks for scripts in `<HERMES_SCRIPTS>/` but actual scripts live in `<HOME>/` or `<HERMES_HOME>/scripts/`. Original fix was symlinks, but Hermes cron security policy resolves symlinks via `readlink -f` and blocks paths outside `<HERMES_SCRIPTS>/`. Error: `Blocked: script path resolves outside the scripts directory`.
- **Fix**: Copied actual files to `<HERMES_SCRIPTS>/` (NOT symlinks). Both copies must be kept in sync when updating scripts.
- **Lesson**: Cron `script` field should be filename-only. **Never use symlinks in `<HERMES_SCRIPTS>/`** — always `cp` real files. Symlinks are blocked by security policy.

## Bug 2: Wrong skill names in cron config
- **Problem**: Morning report cron had `skills: ["native-mcp", "web"]` — neither exists. Skill context was silently skipped.
- **Fix**: Changed to `skills: ["daily-morning-report"]`. Daily task cron: `skills: ["dida365-daily-task"]`.
- **Lesson**: `skills` field determines what skill context the agent loads. Wrong values = silent failure + degraded output.

## Bug 3: Wrong provider in cron config
- **Problem**: News/song crons had `provider: "openrouter"` but Hermes main provider changed to `custom`. Caused "No LLM provider configured" error.
- **Fix**: Changed both cron jobs to `provider: "custom"`.
- **Lesson**: Always verify cron provider/model against `$HERMES_HOME/config.yaml`. Hardcoded stale providers break at runtime.

## Bug 4: sent_ids.json nested structure
- **Problem**: Nested `"sent"` sub-dict made 507 IDs invisible to dedup → mass re-send (200+ Twitter + 178 Instagram).
- **Fix**: Flattened all nested dicts to top level. Added auto-flatten guard.
- **Lesson**: State files must be flat `{id: metadata}` dicts. See `references/sent-ids-format-fix.md`.

## Bug 5: Dida365 dueDate timezone misread
- **Problem**: API returns `+0000` suffix but `timeZone=Asia/Tokyo` means the time IS JST. Was incorrectly adding +9h.
- **Fix**: Check `timeZone` field: `Asia/Tokyo` = time is JST, no conversion needed. Only +9h when `UTC` or absent.
- **Lesson**: See `daily-morning-report` skill pitfall section for correct `jst_date_from_task()`.

## Bug 6: `deliver: origin` 消息丢失
- **Problem**: 三个知识点 cron 和 SNS monitor 的 deliver 设为 `origin`，但 cron 无持久聊天上下文，origin 投递目标不确定。日志显示 send_message 成功，但实际消息未到达频道。
- **Fix**: 改为 `deliver: telegram:-1003939091309`（直接投递到频道），prompt 移除 send_message 指令。
- **Lesson**: 发频道的 cron 必须显式指定 deliver 目标（如 `telegram:-100xxxxxxxxxx`），不能用 `origin`。

## Bug 7: Cron script 字段不支持 CLI 参数
- **Problem**: `script: "orien_daily_fetch.py --raw"` 被整体当成文件路径，cron 解析为 `<HERMES_SCRIPTS>/orien_daily_fetch.py --raw`（含空格），导致 "Script not found"。
- **Fix**: 改为 `script: "orien_daily_fetch.py"`（`--raw` 是默认行为，无需传参）。需要传参时写 wrapper `.sh` 脚本。
- **Lesson**: Cron 的 `_run_job_script()` 只用 `argv = [python, path]`，不解析命令行参数。写 wrapper `.sh` 是标准方案。

## Bug 8: Cron wrap_response header 污染频道消息
- **Problem**: cron deliver 到频道时，系统默认加 "Cronjob Response: XXX (job_id: ...)" 前缀和 "To stop or manage..." 后缀，导致频道消息开头有冗余文字。
- **Fix**: `$HERMES_HOME/config.yaml` 设置 `cron.wrap_response: false`。
- **Lesson**: 发频道的 cron 必须关掉 wrap_response，否则消息不干净。

## Bug 9: Telegram 遮罩格式错误
- **Problem**: 知识点 cron prompt 里用 `<tg-spoiler>text</tg-spoiler>`，但 Hermes send_message 和 cron delivery 默认用 Markdown parse_mode，`<tg-spoiler>` 被当成纯文本显示。
- **Fix**: Markdown 模式下用 `||text||`，HTML 模式下用 `<tg-spoiler>`。所有知识点 cron prompt 改为 `||text||`。
- **Lesson**: Telegram 遮罩格式取决于 parse_mode。Hermes 默认 Markdown，用 `||text||`。

## Bug 10: daily-song-dj 同样的 script 参数问题
- **Problem**: 推歌 cron 的 prompt 里写 `python3 <HERMES_SCRIPTS>/daily_song_dj.py --prod --raw`，但 cron 的 script 字段不支持 CLI 参数。
- **Fix**: 写了 wrapper 脚本 `<HERMES_SCRIPTS>/daily_song_dj_raw_prod.sh`，内部调用 `python3 daily_song_dj.py --prod --raw`。cron 的 script 字段设为 `daily_song_dj_raw_prod.sh`。
- **Lesson**: 任何需要 CLI 参数的脚本都不能在 script 字段写参数。要么改脚本默认行为，要么写 .sh wrapper。

## Bug 11: run_monitor.sh 不在 <HERMES_SCRIPTS>/ 目录
- **Problem**: SNS monitor 的 script 是 `run_monitor.sh`，但文件只存在于 `<HOME>/konatsu-monitor/`，不在 cron 的 `HERMES_HOME/scripts/` 目录下。
- **Fix**: `cp <HOME>/konatsu-monitor/run_monitor.sh <HERMES_SCRIPTS>/run_monitor.sh`
- **Lesson**: cron 使用的所有脚本必须存在于 `<HERMES_SCRIPTS>/` 目录下，无论 workdir 如何设置。

## Bug 12: SNS monitor hashtag 过滤阈值过高
- **Problem**: `hashtag_min_likes: 50` 和 `hashtag_min_retweets: 5` 导致所有 hashtag 帖子被标记为 `low_engagement`，写入 `sent_ids.json` 后不再重新检查。结果：频道长期没有 SNS 内容。
- **Fix**: `hashtag_min_likes` 从 50 降为 10（2026-05-13 aBER 确认），`hashtag_min_retweets` 保持 5 不变。同时将 sns-monitor cron deliver 从 `origin` 改为 `telegram:-1003939091309`。
- **Note**: 主账号（twitter timeline）和 fan 账号（fan_accounts）帖子不受 hashtag_min_likes 限制，代码只对 hashtag 搜索结果过滤。hashtag 帖子按 likes/retweets 阈值筛选，低互动的标 `low_engagement` 写入 sent_ids 后不再重新检查。
- **Lesson**: 对小众话题/账号，互动量阈值需要根据实际数据设定。主账号和 fan 账号全量推送，不受阈值限制。

## Bug 13: 手动测试 SNS monitor 直接发到生产频道
- **Problem**: 运行 `python3 monitor.py` 测试时，config 里 `channel_id` 指向正式频道 `@OrienDaily`，脚本直接往频道发了内容。
- **Fix**: 测试前必须先改 config 到测试频道 `@orien_dev`（ID: `-1003993864069`），验证完成后改回。monitor.py 没有 `--channel` 参数，channel_id 从 config.yaml 读取。
- **Lesson**: 任何会发消息的脚本，测试前必须确认目标频道。不能在生产频道上直接测试。

## Bug 14: SNS monitor deliver 设为 origin 导致消息丢失
- **Problem**: sns-monitor cron 的 deliver 设为 `origin`，与 Bug 6 同理——cron 无持久聊天上下文，origin 投递目标不确定。
- **Fix**: 改为 `deliver: telegram:-1003939091309`（2026-05-13 修复）。
- **Lesson**: 这是 Bug 6 的延伸——所有发频道的 cron 都必须显式指定 deliver 目标。