# Image Dedup & Translation — SNS Monitor

## Image Dedup (2026-05-18, updated 2026-05-20)

### Problem
YEJI posts from different sources (fan accounts, hashtag, main) often share identical or near-identical images, causing duplicate images in the channel.

### Solution
Perceptual hash dedup across all 4 sources (twitter, instagram, hashtag, fan_accounts).

### Implementation Chain

```python
# In monitor_account():
img_hashes = _load_image_hashes()
# Passed to each monitor function as new parameter:
sent = monitor_twitter(account, config, token, log_fn, state, state_file, img_hashes)
# After each successful send:
img_hashes = _record_image_hashes(prepared, img_hashes)
```

### Functions

- `_compute_phash(filepath, hash_size=8)` → hex string. Uses `imagehash.average_hash()`. Fallback: MD5 prefix for non-image files.
- `_is_duplicate_image(filepath, known_hashes, threshold=10)` → bool. Hamming distance ≤10 = duplicate. Uses `imagehash.hex_to_hash()` for comparison.
- `_dedup_prepared(prepared, hashes_dict, log_fn)` → (kept_list, removed_list). Filters out duplicate images from a prepared list.
- `_record_image_hashes(prepared, hashes_dict)` → updated dict. Adds hashes of sent images. Caps at 500 entries, saves to `image_hashes.json`.
- `_load_image_hashes()` / `_save_image_hashes(hashes)` → load/save from `image_hashes.json`.

### Behavior
- Before sending each post, `_dedup_prepared()` removes duplicate images
- If ALL images in a post are duplicates, the entire post is skipped with status `"deduped"` in `sent_ids.json`
- Hash threshold 10 means ~15% pixel difference tolerance (8x8 average hash)
- Videos/non-images use MD5 content hash (exact match only)

### Dependencies
```
pip install imagehash Pillow
```

### Key Files
- `image_hashes.json` — stores perceptual hashes (capped at 500)
- `sent_ids.json` — posts with `status: "deduped"` are fully duplicated

---

## Translation (2026-05-16, format updated 2026-05-20)

### Problem
Korean, Thai, French and other non-CJK/EN posts need Chinese translation for the audience.

### Solution
Auto-detect language, translate non-zh/en/ja posts, append Chinese below original text.

### Implementation

```python
def _format_post_text(post_text, max_len=300):
    # 1. Extract and strip hashtags from text
    # 2. Truncate body to 300 chars
    # 3. Detect language with langdetect.detect_langs()
    # 4. If non-zh/en/ja: _protect_names() → _translate_to_chinese() → _restore_names()
    # 5. Append translation with blank line separator
    # 6. Re-append hashtags at end
```

### Format (aBER confirmed 2026-05-16)
```
ORIGINAL TEXT (truncated to 300 chars)

CHINESE TRANSLATION
原文 #HASHTAGS
```
- Blank line (`\n\n`) between original and translation
- NO emoji prefix (🈳 gets eaten by TG, ｜ gets eaten, » visible but rejected)
- Hashtags NOT translated — stripped before translation, re-appended after

### Name Protection
`_PROTECTED_NAMES` dict maps names to placeholders before translation:
- YEJI, RYUJIN, LIA, YUNA, CHAERYEONG, ITZY, MIDZY → `__NAME_0__` etc.
- 加藤小夏, 小夏, Konatsu, Spotify → same
- Post-translation: `_restore_names()` puts originals back

### Language Detection
- Uses `langdetect.detect_langs()` (more stable than `detect()`)
- Excludes: zh-cn, zh-tw, zh, en, ja (no translation needed for these)
- Text < 4 chars: skip detection entirely (too short, high misclassification rate)
- Known quirk: short Chinese text (e.g. "今天天气真好") can be misidentified as Korean by `detect()`; `detect_langs()` is more reliable but still unreliable on very short text — hence the <4 char skip

### Path vs str Pitfall (2026-05-21)
`send_album()` internally calls `filepath.suffix` (Path method), so prepared media tuples must contain **Path objects**, not plain strings. Passing `str` paths causes `AttributeError: 'str' object has no attribute 'suffix'`. Always construct prepared tuples with `Path` objects.

### Dependencies
```
pip install deep-translator langdetect imagehash Pillow
```