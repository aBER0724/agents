# SNS monitor video-transcode timeout handling (2026-07)

## Incident

A SNS monitor run failed while processing a 黄礼志 hashtag post (`2081602919431086119`). The post contained a large portrait MP4 (`2158x3840`). `transcode_if_needed()` tried to rescale it to `1080x1920` with ffmpeg. The ffmpeg subprocess hit the 45s timeout, raised `subprocess.TimeoutExpired`, and the exception propagated through:

`monitor_twitter_hashtag()` → `transcode_if_needed()` → `ffmpeg`

The whole monitor round exited, even though earlier sources had completed and another 黄礼志 hashtag post had already passed screening.

## Durable lesson

A single heavy/bad media item is **bad input**, not a fatal monitor failure. Video conversion failure must degrade to "skip this media/post and continue", never abort the whole account/source/run.

## Required implementation pattern

1. In `transcode_if_needed()` catch:
   - `subprocess.TimeoutExpired` from `ffprobe`
   - `subprocess.TimeoutExpired` from ffmpeg rescale/transcode
   - ffmpeg non-zero exit or missing output file
   - unexpected subprocess errors

2. On failure, log a concise message and return:

```python
return None, None, None
```

Example log:

```text
Skip video 2081602919431086119_1.mp4: ffmpeg rescale timeout (2158x3840->1080x1920)
```

3. In media loops, keep the existing degradation:

```python
fp, vw, vh = transcode_if_needed(fp, log_fn)
if fp is None:
    continue
```

4. In `monitor_twitter_hashtag()` and other single-post handlers, wrap media processing in `try/except Exception`; on failure:
   - log `Media processing failed for <post_id>, skipping post`
   - write state with `status: media_processing_failed`
   - continue to the next post

5. In `monitor_account()`, wrap each source call separately:
   - twitter
   - instagram
   - hashtag
   - fan accounts

A source failure should log and continue to the next source. Do not let one source kill the account or the whole run.

## Verification pattern

Use a monkeypatch test rather than running the real production monitor:

```python
import importlib.util, subprocess, json, tempfile
from pathlib import Path

p = '<HOME>/konatsu-monitor/monitor.py'
spec = importlib.util.spec_from_file_location('monitor_test', p)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

logs = []
f = Path(tempfile.gettempdir()) / '2081602919431086119_1.mp4'
f.write_bytes(b'fake')

class R:
    stdout = json.dumps({'streams': [
        {'codec_type': 'video', 'codec_name': 'h264', 'width': 2158, 'height': 3840},
        {'codec_type': 'audio', 'codec_name': 'aac'},
    ]})
    returncode = 0
    stderr = ''

def fake_run(cmd, *args, **kwargs):
    if cmd[0] == 'ffprobe':
        return R()
    if cmd[0] == 'ffmpeg':
        raise subprocess.TimeoutExpired(cmd, kwargs.get('timeout', 45))
    raise AssertionError(cmd)

old = m.subprocess.run
m.subprocess.run = fake_run
try:
    out = m.transcode_if_needed(f, logs.append)
finally:
    m.subprocess.run = old

assert out == (None, None, None)
assert any('ffmpeg rescale timeout' in x for x in logs)
print('timeout handled')
```

Also compile both copies:

```bash
python3 -m py_compile <HOME>/konatsu-monitor/monitor.py
cp <HOME>/konatsu-monitor/monitor.py <HERMES_SCRIPTS>/monitor.py
python3 -m py_compile <HERMES_SCRIPTS>/monitor.py
```

## Safety rule

Do **not** manually run production `monitor.py` for verification unless the channel target is first changed to the dev channel. The script can post directly to @OrienDaily.
