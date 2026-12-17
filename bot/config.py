"""Настройки проекта: токен бота и путь к базе данных."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Папка, в которой лежит весь проект (на уровень выше пакета bot)
BASE_DIR = Path(__file__).resolve().parent.parent

# Загружаем переменные из файла .env (если он есть) в переменные окружения
load_dotenv(BASE_DIR / ".env")

# Путь к файлу базы данных SQLite
DB_PATH = BASE_DIR / "tasks.db"


def get_bot_token() -> str:
    """Возвращает токен бота из переменной окружения BOT_TOKEN."""
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "не найден BOT_TOKEN. Скопируйте .env.example в .env "
            "и укажите токен, который выдаёт @BotFather."
        )
    return token
