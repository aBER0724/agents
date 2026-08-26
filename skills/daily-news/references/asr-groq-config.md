# Groq Whisper STT Configuration for Hermes

## Setup

1. Get a free API key from https://console.groq.com/keys
2. Set the key in `<HERMES_HOME>/.env`:
   ```
   GROQ_API_KEY="gsk_..."
   ```
3. Configure Hermes to use Groq:
   ```bash
   cd <HERMES_INSTALL> && .venv/bin/hermes config set stt.provider groq
   ```
4. Restart the gateway: `/restart` in Telegram or `hermes gateway restart`

## Available Models

- `whisper-large-v3` — more accurate, slower
- `whisper-large-v3-turbo` — faster, slightly less accurate (default in Hermes)

## Testing the API Key

**Important**: Groq's Cloudflare proxy returns `403` (error code 1010) for requests without a User-Agent header. Always include one:

```python
import os, json, urllib.request
from dotenv import load_dotenv
load_dotenv('<HERMES_HOME>/.env')
key = os.getenv('GROQ_API_KEY')

url = 'https://api.groq.com/openai/v1/models'
req = urllib.request.Request(url, headers={
    'Authorization': f'Bearer {key}',
    'User-Agent': 'Mozilla/5.0'  # REQUIRED — without this, Cloudflare blocks with 403
})
resp = urllib.request.urlopen(req, timeout=10)
data = json.loads(resp.read())
print([m['id'] for m in data.get('data', []) if 'whisper' in m.get('id', '').lower()])
# Should return: ['whisper-large-v3', 'whisper-large-v3-turbo']
```

## Transcribing Audio

```python
import os, json, urllib.request
from dotenv import load_dotenv
load_dotenv('<HERMES_HOME>/.env')
key = os.getenv('GROQ_API_KEY')

audio_path = '<HERMES_HOME>/cache/audio/audio_xxx.ogg'
url = 'https://api.groq.com/openai/v1/audio/transcriptions'

# Multipart form upload
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
body = []
body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="model"\r\n\r\nwhisper-large-v3-turbo')
body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="language"\r\n\r\nzh')  # ja for Japanese
body.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio.ogg"\r\nContent-Type: audio/ogg\r\n\r\n')

with open(audio_path, 'rb') as f:
    file_data = f.read()

body_bytes = b'\r\n'.join([l.encode() for l in body]) + file_data + f'\r\n--{boundary}--\r\n'.encode()

req = urllib.request.Request(url, data=body_bytes, headers={
    'Authorization': f'Bearer {key}',
    'Content-Type': f'multipart/form-data; boundary={boundary}',
    'User-Agent': 'Mozilla/5.0'  # REQUIRED
})
resp = urllib.request.urlopen(req, timeout=30)
result = json.loads(resp.read())
print(result.get('text', ''))
```

## Language Selection Tips

- `zh` — Chinese (Mandarin, also handles mixed Chinese reasonably)
- `ja` — Japanese
- `en` — English
- For mixed language content, use the dominant language. Whisper handles code-switching poorly.

## Rollback

If the key stops working, revert to local (faster-whisper):

```bash
# Comment out or remove GROQ_API_KEY in <HERMES_HOME>/.env
# Then:
cd <HERMES_INSTALL> && .venv/bin/hermes config set stt.provider local
# Restart gateway
```

Local whisper uses `faster-whisper` with the `base` model (configured in `config.yaml` → `stt.local.model`). Smaller models are faster but less accurate.