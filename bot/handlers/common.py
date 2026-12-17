"""Общие команды: /start, /help и кнопка "Помощь"."""

from html import escape

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.keyboards import BTN_HELP, get_main_keyboard

router = Router(name="common")

HELP_TEXT = (
    "<b>Доступные команды:</b>\n"
    "/start — приветствие и главное меню\n"
    "/add — добавить задачу (можно сразу текстом: <code>/add Купить хлеб</code>)\n"
    "/list — показать все задачи\n"
    "/list_csv — скачать все задачи файлом CSV\n"
    "/help — эта справка\n\n"
    "Также можно пользоваться кнопками внизу экрана."
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    """/start — приветствует и показывает клавиатуру."""
    # Сбрасываем состояние: вдруг пользователь до этого начал добавлять задачу
    await state.clear()

    # first_name — имя пользователя в Telegram; экранируем его для HTML
    user = message.from_user
    name = escape(user.first_name) if user and user.first_name else "друг"

    await message.answer(
        f"Привет, {name}!\n\n"
        "Я бот для командной работы: помогаю вести общий список задач.\n\n"
        f"{HELP_TEXT}",
        reply_markup=get_main_keyboard(),
    )


async def _send_help(message: Message, state: FSMContext) -> None:
    """Общая логика для команды /help и кнопки "Помощь"."""
    await state.clear()
    await message.answer(HELP_TEXT, reply_markup=get_main_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message, state: FSMContext) -> None:
    """/help — выводит справку по командам."""
    await _send_help(message, state)


@router.message(F.text == BTN_HELP)
async def button_help(message: Message, state: FSMContext) -> None:
    """Нажатие на кнопку "Помощь"."""
    await _send_help(message, state)
