#!/usr/bin/env python3
"""
SNS Monitor — Incremental detection, album-style delivery to Telegram channel.
Only sends new posts. Tracks state per account.
Config: config.yaml (add accounts there)
"""
import json, re, subprocess, time, requests, yaml
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent.resolve()
CONFIG_PATH = SCRIPT_DIR / "config.yaml"
BOT_TOKEN_PATH = "<HERMES_HOME>/.env"
GALLERY_DL = "<HOME>/.local/bin/gallery-dl"

IG_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def get_bot_token():
    with open(BOT_TOKEN_PATH) as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("No token")

def load_state(state_file):
    if state_file.exists():
        with open(state_file) as f:
            data = json.load(f)
        # Safety: flatten any nested "sent" sub-dict that would cause dedup failure
        if "sent" in data and isinstance(data["sent"], dict):
            sent_sub = data.pop("sent")
            for k, v in sent_sub.items():
                if k not in data:
                    data[k] = v
            save_state(data, state_file)
            log(f"⚠ Flattened nested 'sent' dict ({len(sent_sub)} IDs merged) in {state_file}", state_file.parent / "monitor.log")
        # Warn if any non-numeric top-level keys exist (shouldn't happen)
        bad_keys = [k for k in data if not k.isdigit()]
        if bad_keys:
            log(f"⚠ Non-numeric keys in state file: {bad_keys[:5]}", state_file.parent / "monitor.log")
        return data
    return {}

def save_state(state, state_file):
    state_file.parent.mkdir(parents=True, exist_ok=True)
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def log(msg, log_file):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(log_file, "a") as f:
        f.write(line + "\n")

def insta_id_to_shortcode(media_id):
    mid = int(media_id)
    shortcode = ""
    while mid > 0:
        mid, remainder = divmod(mid, 64)
        shortcode = IG_ALPHABET[remainder] + shortcode
    return shortcode

def make_original_url(source, post_id, account):
    if source == "twitter" and account.get("twitter"):
        return f"https://x.com/{account['twitter']}/status/{post_id}"
    elif source == "instagram" and account.get("instagram"):
        shortcode = insta_id_to_shortcode(post_id)
        return f"https://www.instagram.com/p/{shortcode}/"
    elif source == "x" and account.get("twitter"):
        return f"https://x.com/{account['twitter']}/status/{post_id}"
    return ""

def get_post_ids(directory):
    posts = {}
    if not directory.exists():
        return posts
    for fp in directory.rglob("*"):
        if fp.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.mp4', '.webp'):
            continue
        if fp.name.endswith('.h264.mp4'):
            continue
        match = re.match(r'^(\d+)_', fp.stem)
        if match:
            pid = match.group(1)
        elif re.match(r'^\d+$', fp.stem):
            pid = fp.stem
        else:
            continue
        posts.setdefault(pid, []).append(fp)
    return posts

def transcode_if_needed(filepath, log_fn):
    if filepath.suffix.lower() != '.mp4':
        return filepath
    probe = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", str(filepath)],
        capture_output=True, text=True)
    try:
        info = json.loads(probe.stdout)
        codecs = {s["codec_type"]: s["codec_name"] for s in info.get("streams", [])}
    except:
        return filepath
    if codecs.get("video") == "h264" and "audio" in codecs:
        return filepath
    out = filepath.with_suffix(".h264.mp4")
    if out.exists():
        return out
    log_fn(f"Transcoding {filepath.name}")
    subprocess.run(["ffmpeg", "-y", "-i", str(filepath),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-movflags", "+faststart", str(out)],
        capture_output=True, timeout=120)
    return out

def tg_send(token, method, data, files=None, max_retries=3):
    url = f"https://api.telegram.org/bot{token}/{method}"
    for attempt in range(max_retries):
        resp = requests.post(url, data=data, files=files, timeout=120)
        r = resp.json()
        if r.get("ok"):
            return r
        if "Too Many Requests" in r.get("description", ""):
            nums = re.findall(r'\d+', r.get("description", ""))
            wait = int(nums[-1]) if nums else 30
            time.sleep(wait)
            continue
        if r.get("error_code") == 429:
            wait = r.get("parameters", {}).get("retry_after", 30)
            time.sleep(wait)
            continue
        return r
    return r

def send_album(token, channel_id, items, caption):
    media = []
    files = {}
    for i, (fp, is_video) in enumerate(items[:10]):
        ext = fp.suffix.lower()
        tag = f"video_{i}" if is_video else f"photo_{i}"
        mime = "video/mp4" if is_video else "image/jpeg"
        entry = {"type": "video" if is_video else "photo", "media": f"attach://{tag}"}
        if i == 0:
            entry["caption"] = caption
            entry["parse_mode"] = "HTML"
        media.append(entry)
        files[tag] = (f"f{i}{ext}", open(fp, "rb"), mime)
    try:
        return tg_send(token, "sendMediaGroup",
            {"chat_id": channel_id, "media": json.dumps(media)},
            files=files)
    finally:
        for f in files.values():
            f[1].close()

def send_single(token, channel_id, filepath, is_video, caption):
    ext = filepath.suffix.lower()
    if is_video:
        files = {"video": ("video.mp4", open(filepath, "rb"), "video/mp4")}
        r = tg_send(token, "sendVideo",
            {"chat_id": channel_id, "caption": caption, "parse_mode": "HTML"}, files=files)
    else:
        mime = "image/jpeg" if ext in ('.jpg', '.jpeg') else "image/png"
        files = {"photo": (f"photo{ext}", open(filepath, "rb"), mime)}
        r = tg_send(token, "sendPhoto",
            {"chat_id": channel_id, "caption": caption, "parse_mode": "HTML"}, files=files)
    for f in files.values():
        f[1].close()
    return r

def monitor_account(account, config, token, log_fn):
    name = account["name"]
    sources = []
    if account.get("twitter"):
        sources.append(("twitter", f"https://x.com/{account['twitter']}"))
    if account.get("instagram"):
        sources.append(("instagram", f"https://www.instagram.com/{account['instagram']}/"))

    if not sources:
        log_fn(f"[{name}] No sources configured, skipping")
        return 0

    dl_base = SCRIPT_DIR / config["download_dir"] / name
    dl_base.mkdir(parents=True, exist_ok=True)
    channel_id = config["channel_id"]
    state_file = SCRIPT_DIR / config["state_file"]
    state = load_state(state_file)
    total_sent = 0

    for source_name, url in sources:
        source_dir = dl_base / source_name
        source_dir.mkdir(parents=True, exist_ok=True)

        # Get all file-based post IDs before download
        before_file_ids = set(get_post_ids(source_dir).keys())
        # Combine with state to get full "already known" set
        before_ids = before_file_ids | set(state.keys())

        log_fn(f"[{name}:{source_name}] Downloading...")
        # ⚠️ IMPORTANT: Use -D (exact directory), NOT -d (destination with subdirs).
        # gallery-dl -d creates nested paths like twitter/{username}/ inside the target dir,
        # which causes rglob to find "new" files that are actually old posts.
        result = subprocess.run(
            [GALLERY_DL, "--cookies", str(SCRIPT_DIR / config["cookies_file"]),
             "-D", str(source_dir), url],
            capture_output=True, text=True, timeout=300)
        if result.returncode != 0:
            log_fn(f"[{name}:{source_name}] gallery-dl: {result.stderr[:150]}")

        after_posts = get_post_ids(source_dir)
        # Only consider IDs that are genuinely new:
        # - not in state (already sent)
        # - not in the file system before download
        new_ids = sorted(set(after_posts.keys()) - before_ids, reverse=True)

        if not new_ids:
            log_fn(f"[{name}:{source_name}] No new posts")
            continue

        log_fn(f"[{name}:{source_name}] {len(new_ids)} new post(s)")

        for post_id in new_ids:
            files = sorted(after_posts[post_id], key=lambda f: f.name)
            if not files:
                continue

            source_label = "X" if source_name == "twitter" else "IG"
            orig_url = make_original_url(source_name, post_id, account)
            n = len(files)

            prepared = []
            for fp in files:
                is_video = fp.suffix.lower() == '.mp4'
                if is_video:
                    fp = transcode_if_needed(fp, log_fn)
                prepared.append((fp, is_video))

            if len(prepared) == 1:
                emoji = "🎥" if prepared[0][1] else "📸"
                caption = f'{emoji} {name} ({source_label})\n<a href="{orig_url}">原文</a>'
                r = send_single(token, channel_id, prepared[0][0], prepared[0][1], caption)
            elif all(not iv for _, iv in prepared) and len(prepared) <= 10:
                caption = f'📸 {name} ({source_label}) ×{len(prepared)}\n<a href="{orig_url}">原文</a>'
                r = send_album(token, channel_id, prepared, caption)
            else:
                for i, (fp, iv) in enumerate(prepared):
                    cap = f"{'🎥' if iv else '📸'} {name} ({source_label})\n<a href=\"{orig_url}\">原文</a>" if i == 0 else ""
                    r = send_single(token, channel_id, fp, iv, cap)
                    time.sleep(2)

            if isinstance(r, dict) and r.get("ok"):
                log_fn(f"[{name}:{source_name}] ✅ {post_id} ({n} items)")

            state = load_state(state_file)  # Re-read in case of concurrent updates
            state[post_id] = {
                "source": source_name,
                "account": name,
                "sent_at": datetime.now().isoformat(),
                "count": len(prepared),
                "url": orig_url,
            }
            save_state(state, state_file)
            total_sent += 1
            time.sleep(3)

    return total_sent

def main():
    config = load_config()
    token = get_bot_token()
    total = 0

    log_fn = lambda msg: log(msg, SCRIPT_DIR / config["log_file"])
    log_fn("=== SNS Monitor start ===")

    for account in config["accounts"]:
        if not account.get("enabled", True):
            log_fn(f"[{account['name']}] Disabled, skipping")
            continue
        sent = monitor_account(account, config, token, log_fn)
        total += sent

    log_fn(f"=== Done. Total sent: {total} ===")

if __name__ == "__main__":
    main()