# OrienDaily Dev Manual Preview Jobs

Use this when aBER asks to preview 朝刊/晚刊 in the test/dev channel.

## Rule

Never run production OrienDaily news cron jobs for preview. The production morning/evening jobs contain internal Telegram Bot API calls in the prompt; their outer `deliver` is only the callback target and does not control where the real channel post goes.

## Current split

Production jobs:
- `89448861115d` — `orien-daily-morning`, scheduled, sends real 朝刊 to production channel.
- `7c8f832fc939` — `orien-daily-evening`, scheduled, sends real 晚刊 to production channel.

Manual dev preview jobs:
- `86e8e9b5fb41` — `orien-daily-morning-dev-manual`, schedule parked at `2099-01-01T00:00:00+00:00`.
- `a4f18ac6030b` — `orien-daily-evening-dev-manual`, schedule parked at `2099-01-01T00:00:00+00:00`.

These dev jobs are copied from the production prompt but hard-routed to dev channel `-1003993864069`; they must not contain production channel id `-1003939091309` in the prompt.

## Preview procedure

1. If production prompt changed, sync the matching dev job from production first.
2. Replace all production channel targets in the dev prompt with `-1003993864069`.
3. Verify the dev prompt contains no `-1003939091309`.
4. Trigger only the dev manual job with `cronjob run`.
5. Do not trigger `89448861115d` or `7c8f832fc939` for previews.

## Incident lesson

On 2026-07-12, running the production morning cron as a “preview” caused real posts to appear in `@OrienDaily` because the prompt internally called Bot API to production. The accidental posts had message IDs `2006–2009` and were deleted after aBER authorized deletion. This is the failure mode this procedure prevents.
