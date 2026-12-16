import os
from typing import List, Optional, Union
from dotenv import load_dotenv
from telegram import Bot

load_dotenv()

ChatID = Union[str, int]


class TelegramBot:
    """Wrapper dùng thư viện python-telegram-bot (async) để gửi thông báo."""

    def __init__(
        self,
        token: Optional[str] = None,
        default_chat_id: Optional[ChatID] = None,
    ) -> None:
        self.token = (token or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
        chat_id = default_chat_id if default_chat_id is not None else os.getenv("TELEGRAM_CHAT_ID")
        self.default_chat_id: Optional[ChatID] = (
            str(chat_id).strip() if chat_id is not None and str(chat_id).strip() else None
        )

        if not self.token:
            raise ValueError("Thiếu TELEGRAM_BOT_TOKEN. Hãy truyền vào hoặc đặt trong file .env.")

    def _resolve_chat_id(self, chat_id: Optional[ChatID] = None) -> ChatID:
        target = chat_id if chat_id is not None else self.default_chat_id
        if target is None or str(target).strip() == "":
            raise ValueError("Thiếu chat_id. Hãy truyền chat_id hoặc đặt TELEGRAM_CHAT_ID trong .env.")
        return target

    async def get_me(self):
        """Kiểm tra token và lấy thông tin bot."""
        async with Bot(token=self.token) as bot:
            return await bot.get_me()

    async def get_updates(self, offset: Optional[int] = None, limit: int = 20):
        """Lấy cập nhật gần nhất để tìm chat_id."""
        async with Bot(token=self.token) as bot:
            return await bot.get_updates(offset=offset, limit=limit)

    async def send_message(
        self,
        text: str,
        chat_id: Optional[ChatID] = None,
        parse_mode: Optional[str] = None,
        disable_notification: bool = False,
    ):
        """Gửi tin nhắn văn bản tới chat_id (mặc định là bản thân)."""
        target_chat_id = self._resolve_chat_id(chat_id)
        async with Bot(token=self.token) as bot:
            return await bot.send_message(
                chat_id=target_chat_id,
                text=text,
                parse_mode=parse_mode,
                disable_notification=disable_notification,
            )

    async def send_alert(
        self,
        title: str,
        detail: str = "",
        chat_id: Optional[ChatID] = None,
    ):
        """Gửi thông báo cảnh báo có tiêu đề và nội dung."""
        message = f"[ALERT] {title}" if not detail else f"[ALERT] {title}\n\n{detail}"
        return await self.send_message(text=message, chat_id=chat_id)

    async def send_error(
        self,
        error: Union[str, Exception],
        chat_id: Optional[ChatID] = None,
    ):
        """Gửi thông báo lỗi."""
        detail = f"{type(error).__name__}: {error}" if isinstance(error, Exception) else str(error)
        return await self.send_message(text=f"[ERROR]\n{detail}", chat_id=chat_id)

    async def send_document(
        self,
        file_path: str,
        caption: Optional[str] = None,
        chat_id: Optional[ChatID] = None,
    ):
        """Gửi file (log, báo cáo, csv...) qua Telegram."""
        target_chat_id = self._resolve_chat_id(chat_id)
        async with Bot(token=self.token) as bot:
            with open(file_path, "rb") as f:
                return await bot.send_document(chat_id=target_chat_id, document=f, caption=caption)