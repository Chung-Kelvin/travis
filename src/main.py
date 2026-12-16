import asyncio
from src.monitoring.telegram_bot import TelegramBot

async def main():
    bot = TelegramBot()
    me = await bot.get_me()
    print("Bot username:", me.username)

    await bot.send_message("Xin chào! Gửi bằng python-telegram-bot.")
    await bot.send_alert("Xong tác vụ", "Đã hoàn tất bước xử lý dữ liệu.")


if __name__ == "__main__":
    asyncio.run(main())