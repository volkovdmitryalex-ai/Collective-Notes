"""Команды для работы с задачами: /add, /list, /list_csv и кнопки меню."""

import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, Message

from bot.database import add_task, get_all_tasks
from bot.keyboards import BTN_ADD, BTN_CSV, BTN_LIST
from bot.services.csv_export import tasks_to_csv
from bot.services.formatting import format_tasks, split_text
from bot.states import TaskForm

logger = logging.getLogger(__name__)

router = Router(name="tasks")


def _get_user_name(message: Message) -> str:
    """Возвращает имя автора задачи: @username или обычное имя."""
    user = message.from_user
    if user is None:
        return "Неизвестный пользователь"
    if user.username:
        return f"@{user.username}"
    return user.full_name


async def _save_task(message: Message, state: FSMContext, text: str) -> None:
    """Сохраняет задачу в БД, выходит из состояния и отвечает пользователю."""
    user_name = _get_user_name(message)
    task_id = add_task(text=text, user=user_name)
    logger.info("Добавлена задача №%s от %s", task_id, user_name)

    # Выходим из состояния ожидания текста
    await state.clear()
    await message.answer(
        f"Задача №{task_id} добавлена в общий список.\n"
        "Посмотреть все задачи: /list"
    )


async def _start_adding(message: Message, state: FSMContext) -> None:
    """Включает режим ожидания текста новой задачи."""
    await state.set_state(TaskForm.waiting_for_text)
    await message.answer("Напишите текст задачи одним сообщением.")


# ---------------------------------------------------------------------------
# Добавление задачи
# ---------------------------------------------------------------------------


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    """/add — добавляет задачу.

    Можно указать текст сразу: /add Купить хлеб.
    Если текста нет, бот попросит прислать его следующим сообщением.
    """
    # Сбрасываем возможное старое состояние
    await state.clear()

    # message.text — это, например, "/add Купить хлеб".
    # split(maxsplit=1) делит строку максимум на две части:
    # ["/add", "Купить хлеб"]
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) == 2 and parts[1].strip():
        await _save_task(message, state, parts[1].strip())
        return

    await _start_adding(message, state)


@router.message(F.text == BTN_ADD)
async def button_add(message: Message, state: FSMContext) -> None:
    """Нажатие на кнопку "Добавить задачу"."""
    await state.clear()
    await _start_adding(message, state)


@router.message(TaskForm.waiting_for_text)
async def process_task_text(message: Message, state: FSMContext) -> None:
    """Получает текст задачи, когда пользователь в режиме добавления."""
    text = (message.text or "").strip()

    # Пользователь прислал не текст (фото, стикер и т.п.)
    if not text:
        await message.answer("Пожалуйста, отправьте задачу обычным текстом.")
        return

    # Неизвестная команда в режиме добавления — отменяем добавление.
    # Известные команды (/list и др.) перехватываются обработчиками выше.
    if text.startswith("/"):
        await state.clear()
        await message.answer(
            "Добавление задачи отменено. Список команд: /help"
        )
        return

    await _save_task(message, state, text)


# ---------------------------------------------------------------------------
# Список задач
# ---------------------------------------------------------------------------


async def _send_tasks_list(message: Message) -> None:
    """Отправляет список всех задач (при необходимости — несколькими сообщениями)."""
    tasks = get_all_tasks()
    text = format_tasks(tasks)

    # Если задач много, сообщение может не поместиться в лимит Telegram,
    # поэтому отправляем его частями
    for part in split_text(text):
        await message.answer(part)


@router.message(Command("list"))
async def cmd_list(message: Message, state: FSMContext) -> None:
    """/list — выводит все задачи."""
    await state.clear()
    await _send_tasks_list(message)


@router.message(F.text == BTN_LIST)
async def button_list(message: Message, state: FSMContext) -> None:
    """Нажатие на кнопку "Список задач"."""
    await state.clear()
    await _send_tasks_list(message)


# ---------------------------------------------------------------------------
# Экспорт в CSV
# ---------------------------------------------------------------------------


async def _send_tasks_csv(message: Message) -> None:
    """Формирует CSV-файл со всеми задачами и отправляет его пользователю."""
    tasks = get_all_tasks()
    if not tasks:
        await message.answer(
            "Список задач пока пуст — скачивать нечего. "
            "Добавьте задачу командой /add."
        )
        return

    # Содержимое файла в памяти — на диск сохранять не нужно
    file_bytes = tasks_to_csv(tasks)
    document = BufferedInputFile(file=file_bytes, filename="tasks.csv")

    await message.answer_document(
        document=document,
        caption=f"Список задач в формате CSV (задач: {len(tasks)}).",
    )


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message, state: FSMContext) -> None:
    """/list_csv — отправляет CSV-файл со всеми задачами."""
    await state.clear()
    await _send_tasks_csv(message)


@router.message(F.text == BTN_CSV)
async def button_csv(message: Message, state: FSMContext) -> None:
    """Нажатие на кнопку "Скачать CSV"."""
    await state.clear()
    await _send_tasks_csv(message)


# ---------------------------------------------------------------------------
# Всё остальное
# ---------------------------------------------------------------------------


@router.message()
async def unknown_message(message: Message, state: FSMContext) -> None:
    """Отвечает на сообщения, которые не подошли ни под один обработчик."""
    await state.clear()
    await message.answer(
        "Не понял сообщение. Воспользуйтесь командами:\n"
        "/add — добавить задачу\n"
        "/list — показать задачи\n"
        "/list_csv — скачать задачи файлом CSV\n"
        "/help — справка"
    )
