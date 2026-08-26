# Apple Health → LifeOS WebDAV ingestion

## Validated upload contract

Use a private scoped directory:

```text
/dav/hermes/health/apple/
```

From iOS Shortcuts:

- `PUT` a Text action as `text/plain` for a connectivity test;
- `PUT` a File action as `application/json` for Health Auto Export JSON;
- `Authorization` must be `Basic <base64(username:password)>` with no literal brackets, asterisks, quotes, or redaction markers;
- never add `Content-Length` manually in Shortcuts;
- verify server-side with `PROPFIND`, `GET`, and byte/hash comparison.

A typo such as `/ldav/` instead of `/dav/` produces a path/method failure even when the server is healthy.

## Daily two-file schedule

Run the Shortcut around 12:00 JST, after Apple Watch synchronization:

```text
apple-health-day-YYYY-MM-DD.json
apple-health-sleep-YYYY-MM-DD.json
```

The day file selects the previous calendar day. The sleep file selects the current day because the completed sleep session appears in the morning's “today” selection. The server assigns the sleep file to the previous sleep day and merges it with the activity file.

## Validated Health Auto Export fields

The actual HAE v2 envelope is:

```json
{"data":{"metrics":[{"name":"step_count","units":"count","data":[...]}]}}
```

Observed lowercase metric names:

| HAE name | LifeOS key | Aggregation |
|---|---|---|
| `step_count` | `steps` | sum |
| `active_energy` (`kJ`) | `active_energy_kcal` | sum, divide by 4.184 |
| `apple_exercise_time` | `exercise_minutes` | sum |
| `walking_running_distance` | `walking_distance_km` | sum |
| `heart_rate` (`Avg`) | `heart_rate_bpm` | average |
| `heart_rate_variability` | `hrv_ms` | average |
| `blood_oxygen_saturation` | `blood_oxygen_pct` | average |
| `sleep_analysis` with `value` Core/Deep/REM/Awake and `qty` hours | `sleep_*_h` | sum by stage |

Do not label interval heart-rate averages as resting heart rate unless the export contains a dedicated resting-heart-rate metric.

## Idempotent merge contract

- Use the filename date as the activity day override.
- For `apple-health-sleep-YYYY-MM-DD.json`, associate the file with the previous calendar day.
- Merge activity and sleep metrics into the same `HEALTH/DATA/apple/YYYY-MM-DD.json` file.
- Re-running the same export must not double-count metrics. Prefer replacement by stable file hash or rebuild the day from the latest raw pair rather than blindly adding to an existing normalized day file.
- Keep raw exports in WebDAV; do not copy raw health data into general memory.

## Verification

A successful run must show:

```text
PROPFIND: 207
GET: 200 for both files
JSON parse: successful
HealthSync apple: ok
```

The normalized output should contain both activity and sleep keys. A single day is a baseline only; update LifeOS health context conservatively and do not infer medical conclusions from one day.
