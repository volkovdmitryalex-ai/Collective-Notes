"""Кнопки, которые показываются под полем ввода сообщения."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

# Тексты кнопок вынесены в константы, чтобы не ошибиться в написании
BTN_ADD = "Добавить задачу"
BTN_LIST = "Список задач"
BTN_CSV = "Скачать CSV"
BTN_HELP = "Помощь"


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Создаёт главную клавиатуру бота."""
    # Клавиатура — это список рядов, каждый ряд — список кнопок
    keyboard = [
        [KeyboardButton(text=BTN_ADD), KeyboardButton(text=BTN_LIST)],
        [KeyboardButton(text=BTN_CSV), KeyboardButton(text=BTN_HELP)],
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,  # кнопки занимают меньше места
        input_field_placeholder="Выберите действие или введите команду",
    )
