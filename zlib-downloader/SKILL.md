---
name: zlib-downloader
description: Use this skill when the user asks to "download ebook", "download book from Z-Library", "搜索电子书", "下载电子书", "批量下载书籍", "从Z-Library下载", or mentions Z-Library, zlib, ebook download. Provides functionality to search and download ebooks via Z-Library Telegram Bot using Telethon.
version: 1.0.0
---

# Z-Library 电子书下载器

通过 Telethon 与 Z-Library 个人 Telegram Bot 交互，实现电子书搜索和下载。

## 前置条件

使用此 skill 前，确保以下条件已满足：

1. **Telethon 已安装**: `pip install telethon`
2. **Telegram API 凭证**: 从 https://my.telegram.org 获取 `api_id` 和 `api_hash`
3. **Z-Library 个人 Bot**: 在 Z-Library 网站创建（Edit Profile → OTHERS → Personal Telegram bot）
4. **首次认证已完成**: 需要手动运行一次脚本完成 Telegram 登录认证

## 配置文件

脚本位置: `~/.claude/skills/zlib-downloader/scripts/`

首次使用前，需要创建配置文件 `~/.claude/skills/zlib-downloader/scripts/config.py`:

```python
# Telegram API 凭证
API_ID = 12345678  # 替换为你的 api_id
API_HASH = "your_api_hash_here"  # 替换为你的 api_hash

# Z-Library Bot username（不带@）
ZLIB_BOT_USERNAME = "your_zlib_bot_username"

# 下载目录
DOWNLOAD_DIR = "~/Downloads/zlib-books"

# 超时设置
SEARCH_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 120
BATCH_INTERVAL = 5
```

## 使用方法

### 重要：搜索时不要带文件格式！

**正确做法**：只搜索书名/作者，通过 `--format` 参数指定格式筛选结果

```bash
# ✅ 正确：搜索书名，指定格式筛选
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto --format epub "三体"

# ❌ 错误：搜索时带格式会影响搜索结果
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto "三体 epub"
```

### 命令行用法

```bash
# 自动下载第一个 EPUB 格式的结果
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto --format epub "书名"

# 自动下载第一个 PDF 格式的结果
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto --format pdf "书名"

# 自动下载第一个结果（不限格式）
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto "书名"

# 交互式搜索（手动选择）
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py "书名"

# 指定格式的交互式搜索
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --format epub "书名"

# 批量下载
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --batch booklist.txt
```

### 交互模式

```bash
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py
```

交互模式命令：
- 直接输入书名 → 搜索并选择下载
- `/batch 文件路径` → 批量下载
- `/dir` → 查看下载目录
- `/quit` → 退出

### 批量下载

创建书单文件（每行一本书，只写书名/作者）：
```
Python Crash Course
Clean Code
三体
```

然后运行：
```bash
python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --batch booklist.txt
```

## 执行步骤

当用户请求下载电子书时，按以下步骤执行：

### 步骤 1: 检查配置和认证

```bash
# 检查配置文件和session是否存在
ls ~/.claude/skills/zlib-downloader/scripts/config.py
ls ~/.claude/skills/zlib-downloader/scripts/*.session
```

如果不存在，提示用户创建配置文件或完成认证。

### 步骤 2: 执行下载

**单本下载（推荐用法）：**
```bash
cd ~/.claude/skills/zlib-downloader/scripts && python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --auto --format epub "书名"
```

**批量下载：**
```bash
cd ~/.claude/skills/zlib-downloader/scripts && python3 ~/.claude/skills/zlib-downloader/scripts/zlib_downloader.py --batch /path/to/booklist.txt
```

## 支持的格式

- `epub` - 电子书格式（默认）
- `pdf` - PDF 格式
- `mobi` - Kindle 格式
- `azw3` - Kindle 格式
- `djvu` - DjVu 格式

## 常见问题

### Q: 首次运行报错 "Please enter your phone"
A: 首次需要手动在终端运行脚本完成 Telegram 认证，认证后会生成 session 文件。

### Q: 搜索没有结果
A: 尝试使用英文书名或更精确的关键词。**不要在搜索词中包含格式名称**。

### Q: 下载超时
A: 可以在 config.py 中增加 DOWNLOAD_TIMEOUT 的值。

### Q: 没有找到指定格式
A: 脚本会提示没有找到该格式，并显示所有可用格式供选择。

## 注意事项

⚠️ 请遵守当地法律法规，合理使用本工具。
