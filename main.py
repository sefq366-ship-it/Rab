"""
main.py — точка входа.
Токен берётся из переменной окружения BOT_TOKEN.
Запускает Telegram-бота, планировщик и HTTP API для Mini App.
"""

import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from bot import (
    router,
    init_db,
    setup_scheduler,
    scheduler,
    start_api_server,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise SystemExit(
        "BOT_TOKEN не найден.\n"
        "Bothost: добавь переменную BOT_TOKEN в панели.\n"
        "Локально: задай переменную окружения BOT_TOKEN."
    )


async def main():
    await init_db()
    api_runner = await start_api_server()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(router)

    setup_scheduler(bot)

    print("Бот и API запущены")
    try:
        await dp.start_polling(bot)
    finally:
        await api_runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        if scheduler.running:
            scheduler.shutdown()
        print("Бот остановлен")
