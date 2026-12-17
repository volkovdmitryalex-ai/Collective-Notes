"""FSM-состояния (состояния диалога) бота."""

from aiogram.fsm.state import State, StatesGroup


class TaskForm(StatesGroup):
    """Состояния диалога добавления задачи."""

    # Бот ждёт от пользователя текст новой задачи
    waiting_for_text = State()
