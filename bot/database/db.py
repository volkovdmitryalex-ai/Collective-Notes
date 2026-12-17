"""Работа с базой данных SQLite.

Здесь нет ничего от Telegram: только функции для таблицы tasks.
sqlite3 — синхронная библиотека, но запросы у нас короткие и быстрые,
поэтому для учебного бота этого достаточно.
"""

import sqlite3
from datetime import datetime
from typing import Any

from bot.config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """Открывает новое соединение с базой данных."""
    connection = sqlite3.connect(DB_PATH)
    # row_factory позволяет обращаться к колонкам по имени: row["text"]
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Создаёт таблицу tasks, если её ещё нет."""
    connection = get_connection()
    try:
        # with connection автоматически сохраняет изменения (commit)
        # или откатывает их при ошибке
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
    finally:
        connection.close()


def add_task(text: str, user: str) -> int:
    """Добавляет задачу в таблицу и возвращает её id."""
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    connection = get_connection()
    try:
        with connection:
            # Знаки ? — это подстановка параметров. Так безопаснее, чем
            # склеивать SQL-строку вручную (защита от SQL-инъекций).
            cursor = connection.execute(
                "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
                (text, user, created_at),
            )
            return int(cursor.lastrowid)
    finally:
        connection.close()


def get_all_tasks() -> list[dict[str, Any]]:
    """Возвращает все задачи в виде списка словарей (от старых к новым)."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT id, text, user, created_at FROM tasks ORDER BY id"
        ).fetchall()
        # sqlite3.Row превращаем в обычный словарь: {"id": ..., "text": ...}
        return [dict(row) for row in rows]
    finally:
        connection.close()
