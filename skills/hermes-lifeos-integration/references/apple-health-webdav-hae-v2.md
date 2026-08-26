# Apple Health via CloudPaste WebDAV — verified workflow

## Shortcuts output contract

Use two Health Auto Export JSON files under the authenticated WebDAV scope:

- `apple-health-day-YYYY-MM-DD.json`: select the previous calendar day for daily metrics;
- `apple-health-sleep-YYYY-MM-DD.json`: select the current day after waking, because the sleep record ends in the morning; the server associates it with the previous sleep day.

Run the Shortcut around 12:00 JST so Apple Watch synchronization has time to finish. Pull after the upload window, not simultaneously.

## WebDAV verification

Use raw HTTP or a dependency-free client. Probe only the scoped directory `/dav/hermes/health/apple/` with `PROPFIND Depth: 1`; do not infer availability from an unscoped `/dav/` listing. For each expected JSON, perform `GET` and check HTTP status, byte count, SHA-256, JSON parsing, top-level `data.metrics`, metric names, row counts, and date ranges. Never print credentials or Authorization headers.

## Actual HAE v2 schema seen in practice

Envelope:

```json
{"data":{"metrics":[{"name":"step_count","units":"count","data":[{"date":"...","qty":123}]}]}}
```

Observed lower-snake-case metrics include:

- `step_count`: sum `qty`;
- `active_energy`: sum `qty`, convert kJ to kcal by dividing by 4.184;
- `apple_exercise_time`: sum minutes;
- `walking_running_distance`: sum km;
- `heart_rate`: use `Avg` when present, report an average of interval averages; do not call it resting HR;
- `heart_rate_variability`: average samples;
- `blood_oxygen_saturation`: average samples;
- `sleep_analysis`: stage rows where `value` is `Core`, `Deep`, `REM`, or `Awake` and `qty` is hours; sum by stage and sum Core+Deep+REM as sleep hours.

## Ingestion rules

- Attach an explicit `day_override` to the activity export and `sleep_for_day = previous_date` to the morning sleep export.
- Merge activity and sleep metrics into one day file rather than replacing the earlier file.
- Make repeated pulls idempotent; do not sum the same remote file twice.
- Keep raw exports in the private WebDAV scope and write only necessary aggregates to LifeOS `USER/HEALTH`.
- Verify the resulting day file and current snapshot. A single day is a baseline, never a trend.

## Known implementation pitfall

LifeOS's original Apple adapter expected a different local/iCloud JSON shape and old title-case metric names. On a non-Mac Hermes host, parameterize `LIFEOS_DIR`, `LIFEOS_USER_DIR`, `LIFEOS_ENV_PATH`, and `LIFEOS_TIMEZONE`; do not write to the default `~/.claude/LIFEOS` tree. Verify with a real build and a real pull, not only a typecheck.
