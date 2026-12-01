"""Точка входа для Telegram-бота «Полевой журнал менеджера».

Запуск:
1. Создайте .env с BOT_TOKEN.
2. Установите зависимости из requirements.txt.
3. Запустите файл: python main.py
"""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import get_bot_token
from database import init_db
from handlers import router, set_bot_commands


async def main() -> None:
    """Инициализирует базу, бота и запускает polling."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Проверяем токен до создания бота, чтобы ошибка была понятной.
    token = get_bot_token()

    # Создаём таблицу tasks при первом запуске.
    init_db()

    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    logging.info("Бот запущен. Ожидаю сообщения...")
    try:
        # Регистрируем команды в меню Telegram внутри try,
        # чтобы сессия гарантированно закрылась и при сетевой ошибке.
        await set_bot_commands(bot)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
