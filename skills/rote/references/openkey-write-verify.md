# Rote OpenKey write-and-verify pattern

Use this when a task must create a public Rote memo and prove it is visible.

## Pattern

### CLI approach (preferred in cron/scheduled contexts)

1. Create: `cd <HERMES_HOME> && npx rote-toolkit add "content" --title "标题" -t "tag1,tag2" --public`
2. On success the CLI prints `Created note: <id>`.
3. Verify: `cd <HERMES_HOME> && npx rote-toolkit explore --limit 5` — confirm the new note appears.
4. This is the safest path when `execute_code` is blocked (cron mode).

### Direct API approach (Node fetch)

1. Create the note through the OpenKey JSON endpoint:
   - `POST {base}/v2/api/openkey/notes`
   - JSON body: `openkey`, `content`, optional `title`, `tags`, `state: "public"`, `pin`
2. Prefer Node `fetch` for this endpoint when running from Hermes terminal workflows. It matched the toolkit path and returned `201` in this session.
3. Treat creation as incomplete until verification passes.
4. Verify public visibility with:
   - `GET {base}/v2/api/notes/public?limit=30&skip=0`
   - Search the returned JSON for a unique phrase from the memo.
5. Report the note id only after both create and public verification succeed.

## Minimal Node probe

```js
const openkey = process.env.ROTE_OPENKEY;
const base = process.env.ROTE_BASE_URL || 'https://rote-backend.aberrrrrrr.space';
const content = 'unique memo text';

const resp = await fetch(base + '/v2/api/openkey/notes', {
  method: 'POST',
  headers: {'Content-Type': 'application/json', 'User-Agent': 'rote-toolkit/0.5.1 node'},
  body: JSON.stringify({
    openkey,
    content,
    title: 'AI 日报',
    tags: ['AI日报', 'Hermes'],
    state: 'public',
    pin: false,
  }),
});
const text = await resp.text();
if (!resp.ok) throw new Error(text);
const created = JSON.parse(text).data;

const pub = await fetch(base + '/v2/api/notes/public?limit=30&skip=0', {
  headers: {'User-Agent': 'rote-toolkit/0.5.1 node'},
});
const publicText = await pub.text();
if (!publicText.includes(content.slice(0, 20))) {
  throw new Error('created note was not found in public explore list');
}
console.log(created.id);
```

## Pitfall

Scheduling a cron job is not a delivery result. `cronjob list` may show the next run is still pending and `last_run_at: null`; do not tell the user a memo was published until the Rote public list confirms it.
