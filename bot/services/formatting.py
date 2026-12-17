"""Форматирование текста для ответов бота."""

from html import escape
from typing import Any

# Telegram не принимает сообщения длиннее 4096 символов.
# Берём лимит с запасом, чтобы точно уложиться.
MAX_MESSAGE_LENGTH = 4000


def format_tasks(tasks: list[dict[str, Any]]) -> str:
    """Собирает текст сообщения со списком задач.

    Текст задач экранируется через html.escape, потому что бот отправляет
    сообщения в режиме HTML: иначе символы вроде < или & сломают разметку.
    """
    if not tasks:
        return "Список задач пока пуст. Добавьте первую задачу командой /add."

    lines = [f"<b>Задачи команды (всего: {len(tasks)}):</b>"]
    for number, task in enumerate(tasks, start=1):
        lines.append("")
        lines.append(f"{number}. {escape(task['text'])}")
        lines.append(
            f"   Автор: {escape(task['user'])}, создано: {task['created_at']}"
        )

    return "\n".join(lines)


def split_text(text: str, limit: int = MAX_MESSAGE_LENGTH) -> list[str]:
    """Делит длинный текст на части не длиннее limit символов.

    Старается резать по переносу строки, чтобы не разрывать задачу посередине.
    """
    parts: list[str] = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut == -1:
            # Переноса строки в пределах лимита нет — режем жёстко
            cut = limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")

    if text:
        parts.append(text)
    return parts
