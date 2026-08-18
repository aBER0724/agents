#!/usr/bin/env python3
"""
Z-Library Telegram Bot 下载器
老王出品，必属精品（虽然代码注释有点暴躁）

功能：
1. 搜索书籍
2. 下载单本书籍
3. 批量下载（从书单文件）
"""

import asyncio
import os
import re
import sys
from pathlib import Path
from typing import Optional, List

from telethon import TelegramClient, events
from telethon.tl.types import Message, MessageMediaDocument

try:
    from config import (
        API_ID, API_HASH, ZLIB_BOT_USERNAME,
        DOWNLOAD_DIR, SEARCH_TIMEOUT, DOWNLOAD_TIMEOUT, BATCH_INTERVAL
    )
    # 可选配置：手机号（首次认证用）
    try:
        from config import PHONE_NUMBER
    except ImportError:
        PHONE_NUMBER = None
except ImportError:
    print("艹！config.py 不存在！")
    print("请复制 config.example.py 为 config.py 并填入你的凭证")
    sys.exit(1)


class ZLibBot:
    """
    Z-Library Bot 交互类
    这个类负责和你的个人Z-Library Bot通信，别乱改
    """

    def __init__(self):
        self.client: Optional[TelegramClient] = None
        self.bot_entity = None
        self.download_dir = Path(DOWNLOAD_DIR)
        self.download_dir.mkdir(parents=True, exist_ok=True)

        # 用于存储搜索结果
        self.search_results: List[Message] = []
        self.waiting_for_response = False
        self.response_event = asyncio.Event()

    async def connect(self):
        """连接到Telegram，这个SB流程必须走一遍"""
        self.client = TelegramClient('zlib_session', API_ID, API_HASH)
        if PHONE_NUMBER:
            await self.client.start(phone=PHONE_NUMBER)
        else:
            await self.client.start()

        # 获取bot实体
        self.bot_entity = await self.client.get_entity(ZLIB_BOT_USERNAME)
        print(f"✓ 已连接到 @{ZLIB_BOT_USERNAME}")

        # 注册消息处理器
        @self.client.on(events.NewMessage(from_users=self.bot_entity))
        async def handler(event):
            await self._handle_bot_message(event.message)

    async def _handle_bot_message(self, message: Message):
        """处理Bot返回的消息"""
        self.search_results.append(message)
        if self.waiting_for_response:
            self.response_event.set()

    async def _send_and_wait(self, text: str, timeout: int = SEARCH_TIMEOUT) -> List[Message]:
        """发送消息并等待回复"""
        self.search_results = []
        self.waiting_for_response = True
        self.response_event.clear()

        await self.client.send_message(self.bot_entity, text)

        try:
            # 等待第一条回复
            await asyncio.wait_for(self.response_event.wait(), timeout=timeout)
            # 再等一小会儿，可能有多条消息
            await asyncio.sleep(2)
        except asyncio.TimeoutError:
            print(f"⚠ 等待超时({timeout}秒)，可能没有搜索结果")
        finally:
            self.waiting_for_response = False

        return self.search_results

    async def search(self, query: str) -> List[dict]:
        """
        搜索书籍
        返回解析后的搜索结果列表
        """
        print(f"\n🔍 搜索: {query}")
        messages = await self._send_and_wait(query)

        results = []
        for msg in messages:
            if msg.text:
                # 解析搜索结果文本
                parsed = self._parse_search_result(msg)
                if parsed:
                    results.extend(parsed)
            elif msg.media:
                # 这是文件消息，可能是直接返回的书籍
                results.append({
                    'type': 'file',
                    'message': msg,
                    'filename': self._get_filename(msg)
                })

        return results

    def _parse_search_result(self, msg: Message) -> List[dict]:
        """解析搜索结果消息，提取书籍信息"""
        results = []
        text = msg.text or ""

        # Z-Library bot 通常返回带有按钮的消息
        # 我们需要解析文本和按钮
        if msg.buttons:
            for row in msg.buttons:
                for button in row:
                    if button.text and button.data:
                        results.append({
                            'type': 'button',
                            'title': button.text,
                            'data': button.data,
                            'message': msg
                        })

        # 解析文本中的 /book 命令
        if text:
            # 匹配 /bookXXXXX_XXXXX 格式的命令
            book_pattern = r'(/book\d+_[a-f0-9]+)'
            # 匹配书名（在 ** 之间）
            title_pattern = r'\*\*(.+?)\*\*'
            # 匹配格式信息 (epub, pdf 等)
            format_pattern = r'\((\w+),\s*[\d.]+\s*[KMG]?B\)'

            book_commands = re.findall(book_pattern, text)
            titles = re.findall(title_pattern, text)
            formats = re.findall(format_pattern, text)

            for i, cmd in enumerate(book_commands):
                title = titles[i] if i < len(titles) else f"Book {i+1}"
                fmt = formats[i] if i < len(formats) else "unknown"
                results.append({
                    'type': 'book_command',
                    'command': cmd,
                    'title': title,
                    'format': fmt,
                    'message': msg
                })

            # 如果没有找到book命令，保存原始文本
            if not book_commands:
                results.append({
                    'type': 'text',
                    'content': text,
                    'message': msg
                })

        return results

    def _get_filename(self, msg: Message) -> str:
        """从消息中提取文件名"""
        if msg.media and hasattr(msg.media, 'document'):
            doc = msg.media.document
            for attr in doc.attributes:
                if hasattr(attr, 'file_name'):
                    return attr.file_name
        return "unknown_file"

    async def download_from_message(self, msg: Message, custom_name: str = None) -> Optional[str]:
        """从消息下载文件"""
        if not msg.media:
            print("⚠ 这条消息没有文件")
            return None

        filename = custom_name or self._get_filename(msg)
        filepath = self.download_dir / filename

        print(f"📥 下载中: {filename}")

        try:
            await self.client.download_media(
                msg,
                file=str(filepath),
                progress_callback=self._download_progress
            )
            print(f"\n✓ 下载完成: {filepath}")
            return str(filepath)
        except Exception as e:
            print(f"\n✗ 下载失败: {e}")
            return None

    def _download_progress(self, received, total):
        """下载进度回调"""
        if total:
            percent = received * 100 / total
            bar_len = 30
            filled = int(bar_len * received / total)
            bar = '█' * filled + '░' * (bar_len - filled)
            print(f"\r  [{bar}] {percent:.1f}%", end='', flush=True)

    async def click_button(self, msg: Message, button_data: bytes) -> List[Message]:
        """点击消息中的按钮"""
        self.search_results = []
        self.waiting_for_response = True
        self.response_event.clear()

        # 找到并点击按钮
        if msg.buttons:
            for row in msg.buttons:
                for button in row:
                    if button.data == button_data:
                        await button.click()
                        break

        try:
            await asyncio.wait_for(self.response_event.wait(), timeout=DOWNLOAD_TIMEOUT)
            await asyncio.sleep(2)
        except asyncio.TimeoutError:
            print("⚠ 等待按钮响应超时")
        finally:
            self.waiting_for_response = False

        return self.search_results

    async def search_and_download(self, query: str, auto_first: bool = False, preferred_format: str = None) -> Optional[str]:
        """
        搜索并下载书籍
        query: 搜索关键词（只搜书名/作者，不要带格式）
        auto_first: 是否自动下载第一个符合条件的结果
        preferred_format: 优先选择的格式（epub, pdf, mobi等），不区分大小写
        """
        results = await self.search(query)

        if not results:
            print("😢 没有找到任何结果")
            return None

        # 显示搜索结果
        file_results = [r for r in results if r['type'] == 'file']
        button_results = [r for r in results if r['type'] == 'button']
        book_cmd_results = [r for r in results if r['type'] == 'book_command']
        text_results = [r for r in results if r['type'] == 'text']

        # 如果直接返回了文件
        if file_results:
            print(f"📚 找到 {len(file_results)} 个文件")
            if auto_first:
                return await self.download_from_message(file_results[0]['message'])
            else:
                for i, r in enumerate(file_results):
                    print(f"  [{i+1}] {r['filename']}")
                choice = input("\n选择要下载的文件编号 (回车下载第一个, q退出): ").strip()
                if choice.lower() == 'q':
                    return None
                idx = int(choice) - 1 if choice else 0
                if 0 <= idx < len(file_results):
                    return await self.download_from_message(file_results[idx]['message'])

        # 如果找到了 /book 命令（Z-Library Bot 的标准格式）
        if book_cmd_results:
            # 如果指定了格式，先筛选
            if preferred_format:
                fmt_lower = preferred_format.lower()
                filtered = [r for r in book_cmd_results if r['format'].lower() == fmt_lower]
                if filtered:
                    print(f"📚 找到 {len(filtered)} 本 {preferred_format.upper()} 格式的书（共 {len(book_cmd_results)} 本）")
                    book_cmd_results = filtered
                else:
                    print(f"⚠ 没有找到 {preferred_format.upper()} 格式，显示所有 {len(book_cmd_results)} 本书")

            print(f"📚 搜索结果:")
            for i, r in enumerate(book_cmd_results):
                print(f"  [{i+1}] {r['title']} ({r['format']})")

            if auto_first:
                choice_idx = 0
            else:
                choice = input("\n选择编号 (回车选第一个, q退出): ").strip()
                if choice.lower() == 'q':
                    return None
                choice_idx = int(choice) - 1 if choice else 0

            if 0 <= choice_idx < len(book_cmd_results):
                selected = book_cmd_results[choice_idx]
                print(f"\n选择: {selected['title']}")
                print(f"📥 发送命令: {selected['command']}")

                # 发送 /book 命令
                await self.client.send_message(self.bot_entity, selected['command'])

                # 等待文件（Bot需要时间准备文件）
                print("⏳ 等待Bot发送文件...")
                for i in range(30):  # 最多等60秒
                    await asyncio.sleep(2)
                    # 获取最新消息检查是否有文件
                    async for msg in self.client.iter_messages(self.bot_entity, limit=3):
                        if msg.media:
                            return await self.download_from_message(msg)

                print("⚠ 等待超时，没有收到文件")
                return None

        # 如果返回了按钮选项
        if button_results:
            print(f"📚 找到 {len(button_results)} 个选项")
            for i, r in enumerate(button_results):
                print(f"  [{i+1}] {r['title']}")

            if auto_first:
                choice_idx = 0
            else:
                choice = input("\n选择编号 (回车选第一个, q退出): ").strip()
                if choice.lower() == 'q':
                    return None
                choice_idx = int(choice) - 1 if choice else 0

            if 0 <= choice_idx < len(button_results):
                selected = button_results[choice_idx]
                print(f"\n选择: {selected['title']}")

                # 点击按钮获取详情/下载
                responses = await self.click_button(selected['message'], selected['data'])

                # 检查响应中是否有文件
                for resp in responses:
                    if resp.media:
                        return await self.download_from_message(resp)
                    elif resp.buttons:
                        # 可能需要再点一次下载按钮
                        for row in resp.buttons:
                            for btn in row:
                                btn_text = btn.text.lower() if btn.text else ""
                                if 'download' in btn_text or '下载' in btn_text or 'epub' in btn_text or 'pdf' in btn_text:
                                    print(f"📥 点击下载按钮: {btn.text}")
                                    dl_responses = await self.click_button(resp, btn.data)
                                    for dl_resp in dl_responses:
                                        if dl_resp.media:
                                            return await self.download_from_message(dl_resp)

        # 显示文本结果
        if text_results:
            print("\n📝 Bot 返回的信息:")
            for r in text_results:
                print(r['content'][:500])  # 只显示前500字符

        return None

    async def batch_download(self, book_list_file: str, auto_first: bool = True):
        """
        批量下载
        book_list_file: 书单文件路径，每行一本书名
        """
        book_list_path = Path(book_list_file)
        if not book_list_path.exists():
            print(f"艹！书单文件不存在: {book_list_file}")
            return

        books = [line.strip() for line in book_list_path.read_text(encoding='utf-8').splitlines() if line.strip()]

        print(f"\n📚 批量下载模式")
        print(f"📋 书单: {book_list_file}")
        print(f"📖 共 {len(books)} 本书")
        print("-" * 50)

        success = 0
        failed = []

        for i, book in enumerate(books, 1):
            print(f"\n[{i}/{len(books)}] 处理: {book}")
            try:
                result = await self.search_and_download(book, auto_first=auto_first)
                if result:
                    success += 1
                else:
                    failed.append(book)
            except Exception as e:
                print(f"✗ 出错: {e}")
                failed.append(book)

            # 间隔一下，别太快
            if i < len(books):
                print(f"⏳ 等待 {BATCH_INTERVAL} 秒...")
                await asyncio.sleep(BATCH_INTERVAL)

        print("\n" + "=" * 50)
        print(f"📊 批量下载完成")
        print(f"✓ 成功: {success}")
        print(f"✗ 失败: {len(failed)}")
        if failed:
            print(f"\n失败列表:")
            for book in failed:
                print(f"  - {book}")

    async def disconnect(self):
        """断开连接"""
        if self.client:
            await self.client.disconnect()


async def interactive_mode(bot: ZLibBot):
    """交互模式"""
    print("\n" + "=" * 50)
    print("📚 Z-Library 下载器 - 交互模式")
    print("=" * 50)
    print("命令:")
    print("  直接输入书名 - 搜索并下载")
    print("  /batch <文件路径> - 批量下载")
    print("  /dir - 查看下载目录")
    print("  /quit 或 /q - 退出")
    print("=" * 50)

    while True:
        try:
            query = input("\n🔍 输入书名或命令: ").strip()

            if not query:
                continue

            if query.lower() in ['/quit', '/q', 'quit', 'exit']:
                print("👋 再见！")
                break

            if query.lower() == '/dir':
                print(f"📁 下载目录: {bot.download_dir.absolute()}")
                files = list(bot.download_dir.glob('*'))
                if files:
                    print(f"   已下载 {len(files)} 个文件")
                continue

            if query.lower().startswith('/batch '):
                book_list = query[7:].strip()
                await bot.batch_download(book_list)
                continue

            # 普通搜索
            await bot.search_and_download(query)

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"✗ 出错了: {e}")


async def main():
    """主函数"""
    bot = ZLibBot()

    try:
        await bot.connect()

        # 检查命令行参数
        if len(sys.argv) > 1:
            if sys.argv[1] == '--batch' and len(sys.argv) > 2:
                # 批量模式
                await bot.batch_download(sys.argv[2])
            elif sys.argv[1] == '--auto':
                # 自动模式：自动选择第一个符合格式的结果
                # 用法: --auto [--format epub/pdf/mobi] "书名"
                args = sys.argv[2:]
                preferred_format = None
                if args and args[0] == '--format' and len(args) > 1:
                    preferred_format = args[1]
                    args = args[2:]
                query = ' '.join(args)
                if query:
                    await bot.search_and_download(query, auto_first=True, preferred_format=preferred_format)
                else:
                    print("用法: python3 zlib_downloader.py --auto [--format epub] \"书名\"")
            elif sys.argv[1] == '--format' and len(sys.argv) > 3:
                # 指定格式模式
                preferred_format = sys.argv[2]
                query = ' '.join(sys.argv[3:])
                await bot.search_and_download(query, preferred_format=preferred_format)
            else:
                # 单本搜索模式
                query = ' '.join(sys.argv[1:])
                await bot.search_and_download(query)
        else:
            # 交互模式
            await interactive_mode(bot)

    finally:
        await bot.disconnect()


if __name__ == '__main__':
    asyncio.run(main())
