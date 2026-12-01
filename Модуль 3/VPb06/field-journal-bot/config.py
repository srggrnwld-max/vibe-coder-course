"""Загрузка настроек бота из переменных окружения.

Токен Telegram берётся из файла .env, чтобы не хранить секреты в коде.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv


# Загружаем переменные из файла .env, если он есть в папке проекта.
load_dotenv()


def get_bot_token() -> str:
    """Возвращает токен бота из переменной окружения BOT_TOKEN.

    Если токен не задан или пустой, выбрасываем понятную ошибку,
    чтобы пользователь сразу понял, что нужно создать .env.
    """
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise ValueError(
            "Не найден BOT_TOKEN. Создайте файл .env на основе .env.example "
            "и укажите токен, полученный у @BotFather."
        )
    return token
