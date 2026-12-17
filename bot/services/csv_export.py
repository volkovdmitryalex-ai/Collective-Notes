"""Формирование CSV-файла со списком задач."""

import csv
import io
from typing import Any


def tasks_to_csv(tasks: list[dict[str, Any]]) -> bytes:
    """Преобразует список задач в содержимое CSV-файла (набор байтов)."""
    # StringIO — это как файл, но хранится в памяти, а не на диске
    buffer = io.StringIO()
    writer = csv.writer(buffer)

    # Первая строка CSV — названия колонок
    writer.writerow(["id", "text", "user", "created_at"])

    for task in tasks:
        writer.writerow([task["id"], task["text"], task["user"], task["created_at"]])

    # Кодировка utf-8-sig добавляет специальную метку в начало файла,
    # чтобы Excel правильно открыл русский текст
    return buffer.getvalue().encode("utf-8-sig")
