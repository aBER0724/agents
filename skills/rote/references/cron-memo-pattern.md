# Cron AI日报 memo pattern

Recurring task: write 2 public Rote memos daily as "AI日报", visible on the explore page.

## Constraints

- Fixed count: exactly 2 memos per run. No randomization.
- Length: 120–260 characters per memo. Short, opinionated.
- Title style: must be a short opinion or judgment, NOT a template label. Forbidden patterns: "我的日报1", "AI日报补发", "今日总结", any numbered or boilerplate title. Good examples: `配置不是结果`, `别让系统替错误圆场`, `复杂不是能力`.
- Content: real reflections on execution mistakes, technical judgments, or observations from the day. No bullet lists, no numbered items, no work-report format. Direct, slightly self-critical, no fake depth.
- Tags: `AI日报,Hermes` (comma-separated for CLI).
- State: `public` (must be publicly visible on explore).
- Dedup: search existing AI日报 memos before writing. Do not repeat topics already covered.

## Verified CLI pattern (works in cron context)

`execute_code` is blocked in cron jobs. Use `terminal` with `npx rote-toolkit` instead.

### Create

```bash
cd <HERMES_HOME> && npx rote-toolkit add \
  "memo content here" \
  --title "标题" \
  -t "AI日报,Hermes" \
  --public
```

The CLI prints `Created note: <id>` on success.

### Search existing (for dedup)

```bash
cd <HERMES_HOME> && npx rote-toolkit search "AI日报" --limit 10
```

Returns array of notes. Scan titles and content to avoid topic overlap.

### Verify public visibility

```bash
cd <HERMES_HOME> && npx rote-toolkit explore --limit 5
```

Check that newly created memos appear in the public explore list. If not visible, the note was not published correctly — do not report success.

## Config prerequisite

`~/.rote-toolkit/config.json` must exist with `apiUrl` and `openKey` before any authenticated operation. In cron environments where HOME differs, ensure the config is at the working directory path the cron job uses (e.g. `<HERMES_HOME>/.rote-toolkit/config.json`). The `npx rote-toolkit` CLI respects the config in the current working directory tree.

## Failure protocol

1. If `npx rote-toolkit add` fails, check config file location and contents first.
2. If explore verification shows the new memo is missing, retry creation once.
3. If retry fails, report the failure honestly — do not fabricate success.

## Already-covered topics (as of 2026-06-14)

- 回退逻辑掩盖错误
- 验证不是收尾是前提
- 配置复杂度是负债
- 别把温和当成完成
- 验证不是装饰
- 别把人味写成模板
- 配置不是结果
- 路径不在它能找到的地方就是没有路径
- 验证是最后一步这个说法本身就有问题